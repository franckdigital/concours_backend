"""
Import des questions de quiz, d'évaluation et d'examen.

Quiz et évaluation : Matière > Catégorie > Sous-catégorie > Domaine > Leçon > Questions.

Utilisé par les boutons « Importer Excel » de l'administration et par la commande seed_questions.
Une question déjà présente dans la même leçon n'est pas recréée.
"""
import pandas as pd
from django.db import transaction

from .correction import TYPES_TEXTE, lettres, vrai_faux
from .import_complet import MODES_CORRECTION, TYPES_QUESTION, _choix, _entier, _obligatoire, _parmi
from .models import MATIERES_EXAMEN_NATIONAL, Categorie, Choix, Domaine, Matiere, Question, QuestionExamen, SousCategorie
from .recherche_import import trouver_matiere_ena, trouver_ou_creer_lecon

MATIERES_EXAMEN = [code for code, _ in MATIERES_EXAMEN_NATIONAL]


def _domaine(ligne, matiere):
    noms = [ligne.get(colonne) for colonne in ('categorie_nom', 'sous_categorie_nom', 'domaine_nom')]
    if not all(noms):
        return None
    parent = {'matiere': matiere}
    for modele, nom, cle in zip((Categorie, SousCategorie, Domaine), noms, ('categorie', 'sous_categorie', None)):
        element = modele.objects.filter(nom__iexact=nom, **parent).first() or modele.objects.create(nom=nom, **parent)
        parent = {cle: element}
    return element


def _importer_ligne(ligne, type_source, creer_matieres):
    texte = _obligatoire(ligne, 'texte')
    type_question = _parmi((ligne.get('type_question') or 'choix_unique').lower(), TYPES_QUESTION, 'type_question')
    nom_matiere = _obligatoire(ligne, 'matiere_nom')
    matiere = trouver_matiere_ena(nom_matiere)
    if not matiere:
        if not creer_matieres:
            raise ValueError(f"matière « {nom_matiere} » introuvable au premier tour ENA")
        matiere = Matiere.objects.create(nom=nom_matiere, choix_concours='ENA', tour_ena='premier_tour')

    if type_question in TYPES_TEXTE:
        choix = []
    else:
        bonne = ligne.get('bonne_reponse', '')
        if type_question != 'vrai_faux':
            bonne = ','.join(lettres(bonne)) or bonne
        choix = _choix({**ligne, 'bonne_reponse': bonne}, type_question)

    mode = (ligne.get('correction_mode') or 'exacte').lower()
    nom_lecon = ligne.get('lecon_nom') or f'Questions {matiere.nom}'
    lecon = trouver_ou_creer_lecon(nom_lecon, matiere, type_source, _domaine(ligne, matiere))
    if Question.objects.filter(texte=texte, lecon=lecon, type_source=type_source).exists():
        return False

    question = Question.objects.create(
        texte=texte, type_question=type_question, type_source=type_source,
        matiere=matiere, lecon=lecon, choix_concours='ENA',
        correction_mode=mode if mode in MODES_CORRECTION else 'exacte',
        explication=ligne.get('explication') or None,
        reponse_attendue=ligne.get('reponse_attendue') or None,
        image_base64=ligne.get('image_base64') or None,
        temps_limite=_entier(ligne, 'temps_limite') or None,
    )
    # Un par un : les lettres A, B, C... suivent l'ordre des identifiants
    for texte_choix, est_correct in choix:
        Choix.objects.create(question=question, texte=texte_choix, est_correct=est_correct)
    return True


def _oui(ligne, colonne, defaut):
    valeur = ligne.get(colonne, '').lower()
    if not valeur:
        return defaut
    return _parmi(valeur, ('oui', 'non', 'true', 'false', 'vrai', 'faux', '1', '0'), colonne) in ('oui', 'true', 'vrai', '1')


def _importer_ligne_examen(ligne):
    type_question = _parmi((ligne.get('type_question') or 'choix_unique').lower(), TYPES_QUESTION, 'type_question')
    matiere = _parmi(_obligatoire(ligne, 'matiere_combinee').lower(), MATIERES_EXAMEN, 'matiere_combinee')
    a_des_choix = type_question in ('choix_unique', 'choix_multiple')
    # Les choix font partie de la comparaison : « Quel est l'intrus ? » peut servir plusieurs fois
    identite = {
        'texte': _obligatoire(ligne, 'texte'),
        'matiere_combinee': matiere,
        **{f'choix_{x}': (ligne.get(f'choix_{x}') or None) if a_des_choix else None for x in 'abcde'},
    }
    if QuestionExamen.objects.filter(**identite).exists():
        return False

    bonne = ligne.get('bonne_reponse', '')
    if a_des_choix:
        bonne = lettres(bonne)
        if not bonne or any(not identite.get(f'choix_{lettre.lower()}') for lettre in bonne):
            raise ValueError(f"bonne_reponse « {ligne.get('bonne_reponse', '')} » ne correspond à aucun choix rempli")
        if type_question == 'choix_unique' and len(bonne) > 1:
            raise ValueError('une question à choix unique ne peut avoir qu\'une bonne réponse')
    elif type_question == 'vrai_faux':
        bonne = vrai_faux(bonne)
    else:
        bonne = None

    mode = (ligne.get('correction_mode') or 'exacte').lower()
    QuestionExamen.objects.create(
        **identite,
        type_question=type_question,
        bonne_reponse=bonne,
        reponse_attendue=ligne.get('reponse_attendue') or None,
        correction_mode=mode if mode in MODES_CORRECTION else 'exacte',
        explication=ligne.get('explication') or None,
        difficulte=_parmi((ligne.get('difficulte') or 'moyen').lower(), ('facile', 'moyen', 'difficile'), 'difficulte'),
        temps_limite_secondes=_entier(ligne, 'temps_limite_secondes') or 120,
        active=_oui(ligne, 'active', True),
        validee=_oui(ligne, 'validee', False),
        image_base64=ligne.get('image_base64') or None,
    )
    return True


def importer_questions_examen(fichier):
    """Importe les questions de la composition nationale ENA. Même rapport que importer_questions."""
    donnees = pd.read_excel(fichier, dtype=str, keep_default_na=False, engine='openpyxl')
    if 'texte' not in donnees.columns:
        donnees = donnees.rename(columns={'texte_question': 'texte'})
    return _importer_lignes(donnees, ('texte', 'type_question', 'matiere_combinee'), _importer_ligne_examen)


def importer_questions(fichier, type_source, creer_matieres=False):
    """
    Importe la première feuille du classeur. type_source : 'quiz' ou 'evaluation'.
    Une ligne en erreur est signalée sans bloquer les autres.
    """
    donnees = pd.read_excel(fichier, dtype=str, keep_default_na=False, engine='openpyxl')
    if type_source == 'quiz' and 'texte' not in donnees.columns:
        # Le modèle de « Import Excel » nomme cette colonne autrement
        donnees = donnees.rename(columns={'texte_question': 'texte'})
    return _importer_lignes(donnees, ('texte', 'type_question', 'matiere_nom'),
                            lambda ligne: _importer_ligne(ligne, type_source, creer_matieres))


def _importer_lignes(donnees, colonnes, importer_ligne):
    manquantes = [c for c in colonnes if c not in donnees.columns]
    if manquantes:
        raise ValueError(f"Colonnes manquantes : {', '.join(manquantes)}")

    importees, existantes, erreurs = 0, 0, []
    for numero, ligne in enumerate(donnees.to_dict('records'), start=2):
        ligne = {colonne: str(valeur).strip() for colonne, valeur in ligne.items()}
        if not any(ligne.values()):
            continue
        try:
            with transaction.atomic():
                if importer_ligne(ligne):
                    importees += 1
                else:
                    existantes += 1
        except Exception as erreur:
            erreurs.append(f'Ligne {numero} : {erreur}')
    return {
        'questions_importees': importees,
        'questions_existantes': existantes,
        'questions_echouees': len(erreurs),
        'erreurs': erreurs,
    }
