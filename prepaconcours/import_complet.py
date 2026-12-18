"""
Import d'un classeur Excel complet : cycles, matières, leçons, quiz et évaluations ENA.

Une feuille par type, lues dans cet ordre : Cycles, Matieres, Lecons, Quiz, Evaluations.
Les feuilles absentes sont ignorées. Ce qui existe déjà est conservé tel quel, le même
fichier peut donc être importé plusieurs fois. À la moindre erreur, rien n'est enregistré.
"""
import pandas as pd
from django.db import transaction

from .correction import TYPES_TEXTE, vrai_faux
from .generateur.base import cle
from .models import CHOIX_CONCOURS, TOURS_ENA, Choix, Cycle, Lecon, Matiere, Question
from .recherche_import import trouver_matiere_ena, trouver_ou_creer_domaine

FEUILLES = {
    'Cycles': ['nom'],
    'Matieres': ['nom', 'choix_concours', 'tour_ena', 'cycle_nom'],
    'Lecons': ['nom', 'matiere_nom', 'type_lecon'],
    'Quiz': ['texte', 'type_question', 'matiere_nom', 'lecon_nom', 'bonne_reponse'],
    'Evaluations': ['texte', 'type_question', 'matiere_nom', 'lecon_nom', 'bonne_reponse'],
}
TYPES_QUESTION = [code for code, _ in Question.TYPE_CHOICES]
MODES_CORRECTION = [code for code, _ in Question.CORRECTION_MODE_CHOICES]


class ErreurImport(Exception):
    """Le classeur contient des erreurs ; `erreurs` les liste, une par ligne fautive"""

    def __init__(self, erreurs):
        self.erreurs = erreurs
        super().__init__(' | '.join(erreurs))


def _parmi(valeur, autorisees, colonne):
    if valeur not in autorisees:
        raise ValueError(f"{colonne} « {valeur} » invalide (valeurs acceptées : {', '.join(autorisees)})")
    return valeur


def _obligatoire(ligne, colonne):
    if not ligne.get(colonne):
        raise ValueError(f"{colonne} est vide")
    return ligne[colonne]


def _entier(ligne, colonne):
    valeur = ligne.get(colonne)
    if not valeur:
        return None
    try:
        nombre = int(float(valeur))
    except (ValueError, OverflowError):
        nombre = -1
    if nombre < 0:
        raise ValueError(f"{colonne} « {valeur} » n'est pas un nombre entier positif")
    return nombre


def _matiere_premier_tour(ligne):
    nom = _obligatoire(ligne, 'matiere_nom')
    matiere = trouver_matiere_ena(nom)
    if not matiere:
        raise ValueError(f"matière « {nom} » introuvable au premier tour ENA")
    return matiere


def _importer_cycle(ligne):
    nom = _obligatoire(ligne, 'nom')
    if Cycle.objects.filter(nom__iexact=nom).exists():
        return False
    Cycle.objects.create(nom=nom)
    return True


def _importer_matiere(ligne):
    nom = _obligatoire(ligne, 'nom')
    concours = _parmi(ligne['choix_concours'] or 'ENA', [c for c, _ in CHOIX_CONCOURS], 'choix_concours')
    tour = ligne['tour_ena'] or None
    if concours == 'ENA':
        _parmi(tour or '', [c for c, _ in TOURS_ENA], 'tour_ena')
    cycle = None
    if ligne['cycle_nom']:
        cycle = Cycle.objects.filter(nom__iexact=ligne['cycle_nom']).first()
        if not cycle:
            raise ValueError(f"cycle « {ligne['cycle_nom']} » introuvable")
    if Matiere.objects.filter(nom__iexact=nom, choix_concours=concours, tour_ena=tour, cycle=cycle).exists():
        return False
    matiere = Matiere(
        nom=nom, choix_concours=concours, tour_ena=tour, cycle=cycle,
        matiere_examen_national=ligne.get('matiere_examen_national') or None,
    )
    matiere.full_clean()
    matiere.save()
    return True


def _importer_lecon(ligne):
    nom = _obligatoire(ligne, 'nom')
    matiere = _matiere_premier_tour(ligne)
    type_lecon = _parmi(ligne['type_lecon'], ['quiz', 'evaluation'], 'type_lecon')
    domaine = trouver_ou_creer_domaine(matiere, *(ligne.get(f'{niveau}_nom') for niveau in ('categorie', 'sous_categorie', 'domaine')))
    lecons = Lecon.objects.filter(nom__iexact=nom, matiere=matiere, type_lecon=type_lecon)
    if (lecons.filter(domaine=domaine) if domaine else lecons).exists():
        return False
    Lecon.objects.create(
        nom=nom, matiere=matiere, type_lecon=type_lecon, domaine=domaine,
        description=ligne.get('description') or None, ordre=_entier(ligne, 'ordre') or 0,
    )
    return True


def _choix(ligne, type_question):
    """Liste de (texte, est_correct), ou liste vide pour une question à réponse libre"""
    if type_question in TYPES_TEXTE:
        _obligatoire(ligne, 'reponse_attendue')
        return []

    bonne_reponse = _obligatoire(ligne, 'bonne_reponse').upper()
    if type_question == 'vrai_faux':
        # Excel transforme VRAI et FAUX saisis au clavier en booléens, lus « TRUE » et « FALSE »
        bonne_reponse = _parmi(vrai_faux(bonne_reponse) or bonne_reponse, ['VRAI', 'FAUX'], 'bonne_reponse')
        return [('Vrai', bonne_reponse == 'VRAI'), ('Faux', bonne_reponse == 'FAUX')]

    textes = {lettre: ligne.get(f'choix_{lettre.lower()}') for lettre in 'ABCDE'}
    textes = {lettre: texte for lettre, texte in textes.items() if texte}
    if len(textes) < 2:
        raise ValueError("au moins deux choix sont nécessaires")
    if len({cle(texte) for texte in textes.values()}) < len(textes):
        raise ValueError("deux choix sont identiques (les accents et les majuscules ne comptent pas)")
    bonnes = {lettre.strip() for lettre in bonne_reponse.replace(';', ',').split(',') if lettre.strip()}
    if not bonnes or bonnes - set(textes):
        raise ValueError(f"bonne_reponse « {bonne_reponse} » ne correspond pas aux choix remplis")
    if type_question == 'choix_unique' and len(bonnes) > 1:
        raise ValueError("une seule bonne réponse est possible pour choix_unique")
    return [(texte, lettre in bonnes) for lettre, texte in textes.items()]


def _importer_question(type_source):
    def importer(ligne):
        texte = _obligatoire(ligne, 'texte')
        type_question = _parmi(ligne['type_question'], TYPES_QUESTION, 'type_question')
        matiere = _matiere_premier_tour(ligne)
        nom_lecon = _obligatoire(ligne, 'lecon_nom')
        lecon = Lecon.objects.filter(nom__iexact=nom_lecon, matiere=matiere, type_lecon=type_source).first()
        if not lecon:
            raise ValueError(f"leçon « {nom_lecon} » ({type_source}) introuvable dans « {matiere.nom} »")
        choix = _choix(ligne, type_question)
        mode = _parmi(ligne.get('correction_mode') or 'exacte', MODES_CORRECTION, 'correction_mode')
        temps_limite = _entier(ligne, 'temps_limite') or None

        if Question.objects.filter(texte=texte, lecon=lecon, type_source=type_source).exists():
            return False
        question = Question.objects.create(
            texte=texte, type_question=type_question, type_source=type_source,
            matiere=matiere, lecon=lecon, choix_concours='ENA', correction_mode=mode,
            explication=ligne.get('explication') or None,
            reponse_attendue=ligne.get('reponse_attendue') or None,
            temps_limite=temps_limite,
        )
        # Un par un : les lettres A, B, C... suivent l'ordre des identifiants
        for texte_choix, est_correct in choix:
            Choix.objects.create(question=question, texte=texte_choix, est_correct=est_correct)
        return True
    return importer


IMPORTEURS = {
    'Cycles': _importer_cycle,
    'Matieres': _importer_matiere,
    'Lecons': _importer_lecon,
    'Quiz': _importer_question('quiz'),
    'Evaluations': _importer_question('evaluation'),
}


def est_classeur_complet(fichier):
    """Vrai si le fichier contient une des feuilles du classeur complet"""
    try:
        with pd.ExcelFile(fichier, engine='openpyxl') as classeur:
            return bool(set(FEUILLES) & set(classeur.sheet_names))
    except Exception:
        return False  # fichier illisible : l'import demandé signalera l'erreur
    finally:
        fichier.seek(0)


def importer_classeur(fichier):
    """Importe le classeur et renvoie {feuille: {'crees': n, 'existants': n}}"""
    classeur = pd.read_excel(fichier, sheet_name=None, dtype=str, keep_default_na=False, engine='openpyxl')
    if not set(FEUILLES) & set(classeur):
        raise ErreurImport([f"Aucune feuille reconnue. Feuilles attendues : {', '.join(FEUILLES)}"])

    bilan, erreurs = {}, []
    with transaction.atomic():
        for feuille, colonnes in FEUILLES.items():
            if feuille not in classeur:
                continue
            donnees = classeur[feuille]
            manquantes = [colonne for colonne in colonnes if colonne not in donnees.columns]
            if manquantes:
                erreurs.append(f"{feuille} : colonnes manquantes : {', '.join(manquantes)}")
                continue
            bilan[feuille] = {'crees': 0, 'existants': 0}
            for numero, ligne in enumerate(donnees.to_dict('records'), start=2):
                ligne = {colonne: str(valeur).strip() for colonne, valeur in ligne.items()}
                if not any(ligne.values()):
                    continue
                try:
                    with transaction.atomic():
                        cree = IMPORTEURS[feuille](ligne)
                    bilan[feuille]['crees' if cree else 'existants'] += 1
                except Exception as erreur:
                    message = ' '.join(getattr(erreur, 'messages', None) or [str(erreur)])
                    erreurs.append(f"{feuille}, ligne {numero} : {message}")
        if erreurs:
            raise ErreurImport(erreurs)
    return bilan
