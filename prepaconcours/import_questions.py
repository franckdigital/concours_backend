"""
Import des questions de quiz, d'évaluation et d'examen.

Quiz et évaluation : Matière > Catégorie > Sous-catégorie > Domaine > Leçon > Questions.

Utilisé par les boutons « Importer Excel » de l'administration et par la commande seed_questions.
Une question déjà présente dans la même leçon n'est pas recréée. Les matières, leçons et textes existants
sont lus une seule fois : un fichier de 1 400 questions s'importe en quelques secondes.
"""
from datetime import date

import pandas as pd
from django.db import transaction

from .correction import TYPES_TEXTE, lettres, vrai_faux
from .generateur.base import cle
from .generateur.production import placer
from .import_complet import MODES_CORRECTION, TYPES_QUESTION, _choix, _entier, _obligatoire, _parmi
from .models import MATIERES_EXAMEN_NATIONAL, Choix, Matiere, Question, QuestionExamen
from .recherche_import import trouver_matiere_ena, trouver_ou_creer_domaine, trouver_ou_creer_lecon
from .rangement import ranger_les_lecons

MATIERES_EXAMEN = [code for code, _ in MATIERES_EXAMEN_NATIONAL]


def _date(ligne, colonne):
    valeur = ligne.get(colonne)
    if not valeur:
        return None
    try:
        return date.fromisoformat(valeur[:10])  # Excel ajoute l'heure
    except ValueError:
        raise ValueError(f"{colonne} « {valeur} » doit être une date AAAA-MM-JJ")


class _ImportQuiz:
    """Importe les lignes d'un fichier de quiz ou d'évaluation, en gardant en mémoire ce qui a été lu dans la base"""

    def __init__(self, type_source, creer_matieres):
        self.type_source = type_source
        self.creer_matieres = creer_matieres
        self.oublier()

    def oublier(self):
        self.matieres, self.domaines, self.lecons, self.textes = {}, {}, {}, {}

    def _matiere(self, nom):
        if nom not in self.matieres:
            matiere = trouver_matiere_ena(nom)
            if not matiere:
                if not self.creer_matieres:
                    raise ValueError(f"matière « {nom} » introuvable au premier tour ENA")
                matiere = Matiere.objects.create(nom=nom, choix_concours='ENA', tour_ena='premier_tour')
            self.matieres[nom] = matiere
        return self.matieres[nom]

    def _domaine(self, ligne, matiere):
        noms = tuple(ligne.get(colonne) for colonne in ('categorie_nom', 'sous_categorie_nom', 'domaine_nom'))
        if (matiere.id, noms) not in self.domaines:
            self.domaines[matiere.id, noms] = trouver_ou_creer_domaine(matiere, *noms)
        return self.domaines[matiere.id, noms]

    def _lecon(self, nom, matiere, domaine):
        identite = (nom, matiere.id, domaine and domaine.id)
        if identite not in self.lecons:
            lecon = trouver_ou_creer_lecon(nom, matiere, self.type_source, domaine)
            self.lecons[identite] = lecon
            if lecon.id not in self.textes:
                self.textes[lecon.id] = {cle(t) for t in Question.objects.filter(
                    lecon=lecon, type_source=self.type_source).values_list('texte', flat=True)}
        return self.lecons[identite]

    def __call__(self, ligne):
        texte = _obligatoire(ligne, 'texte')
        if not ligne.get('categorie_nom') and ligne.get('matiere_nom') and ligne.get('lecon_nom'):
            ligne = placer(dict(ligne))  # classeur produit avant que les évaluations n'aient leur thématique
        type_question = _parmi((ligne.get('type_question') or 'choix_unique').lower(), TYPES_QUESTION, 'type_question')
        nom_matiere = _obligatoire(ligne, 'matiere_nom')
        if type_question in TYPES_TEXTE:
            choix = []
        else:
            bonne = ligne.get('bonne_reponse', '')
            if type_question != 'vrai_faux':
                bonne = ','.join(lettres(bonne)) or bonne
            choix = _choix({**ligne, 'bonne_reponse': bonne}, type_question)
        mode = (ligne.get('correction_mode') or 'exacte').lower()
        valeurs = {
            'explication': ligne.get('explication') or None,
            'reponse_attendue': ligne.get('reponse_attendue') or None,
            'image_base64': ligne.get('image_base64') or None,
            'temps_limite': _entier(ligne, 'temps_limite') or None,
            'date_generation': _date(ligne, 'date_generation'),
        }

        # Tout est vérifié : à partir d'ici, la base peut être modifiée
        matiere = self._matiere(nom_matiere)
        lecon = self._lecon(ligne.get('lecon_nom') or f'Questions {matiere.nom}', matiere, self._domaine(ligne, matiere))
        if cle(texte) in self.textes[lecon.id]:
            return False
        question = Question.objects.create(
            texte=texte, type_question=type_question, type_source=self.type_source,
            matiere=matiere, lecon=lecon, choix_concours='ENA',
            correction_mode=mode if mode in MODES_CORRECTION else 'exacte', **valeurs)
        # Dans l'ordre : les lettres A, B, C... suivent celui des identifiants
        Choix.objects.bulk_create([Choix(question=question, texte=t, est_correct=juste) for t, juste in choix])
        self.textes[lecon.id].add(cle(texte))
        return True


def _oui(ligne, colonne, defaut):
    valeur = ligne.get(colonne, '').lower()
    if not valeur:
        return defaut
    return _parmi(valeur, ('oui', 'non', 'true', 'false', 'vrai', 'faux', '1', '0'), colonne) in ('oui', 'true', 'vrai', '1')


class _ImportExamen:
    def __init__(self):
        self.oublier()

    def oublier(self):
        self.connues = None
        self.numeros = {}

    @staticmethod
    def _identite(valeurs):
        """Les choix font partie de la comparaison : « Quel est l'intrus ? » peut servir plusieurs fois"""
        return tuple(cle(v or '') for v in valeurs)

    def _existe(self, identite):
        if self.connues is None:
            self.connues = {(matiere, *self._identite(valeurs)) for matiere, *valeurs in QuestionExamen.objects.values_list(
                'matiere_combinee', 'texte', *(f'choix_{x}' for x in 'abcde'))}
        return identite in self.connues

    def _code(self, matiere):
        """Numéros à la suite, sans relire la base à chaque question"""
        if matiere not in self.numeros:
            debut = QuestionExamen.debut_du_code(matiere)
            pris = set(QuestionExamen.objects.filter(code_question__startswith=debut).values_list('code_question', flat=True))
            self.numeros[matiere] = [debut, len(pris), pris]
        debut, numero, pris = self.numeros[matiere]
        numero += 1
        while f'{debut}{numero:03d}' in pris:
            numero += 1
        self.numeros[matiere][1] = numero
        return f'{debut}{numero:03d}'

    def __call__(self, ligne):
        type_question = _parmi((ligne.get('type_question') or 'choix_unique').lower(), TYPES_QUESTION, 'type_question')
        matiere = _parmi(_obligatoire(ligne, 'matiere_combinee').lower(), MATIERES_EXAMEN, 'matiere_combinee')
        a_des_choix = type_question in ('choix_unique', 'choix_multiple')
        champs = {
            'texte': _obligatoire(ligne, 'texte'),
            **{f'choix_{x}': (ligne.get(f'choix_{x}') or None) if a_des_choix else None for x in 'abcde'},
        }
        identite = (matiere, *self._identite(champs.values()))
        if self._existe(identite):
            return False

        bonne = ligne.get('bonne_reponse', '')
        if a_des_choix:
            bonne = lettres(bonne)
            if not bonne or any(not champs.get(f'choix_{lettre.lower()}') for lettre in bonne):
                raise ValueError(f"bonne_reponse « {ligne.get('bonne_reponse', '')} » ne correspond à aucun choix rempli")
            if type_question == 'choix_unique' and len(bonne) > 1:
                raise ValueError('une question à choix unique ne peut avoir qu\'une bonne réponse')
        elif type_question == 'vrai_faux':
            bonne = vrai_faux(bonne)
        else:
            bonne = None

        mode = (ligne.get('correction_mode') or 'exacte').lower()
        QuestionExamen.objects.create(
            **champs,
            matiere_combinee=matiere,
            code_question=self._code(matiere),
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
            date_generation=_date(ligne, 'date_generation'),
        )
        self.connues.add(identite)
        return True


def importer_questions_examen(fichier):
    """Importe les questions de la composition nationale ENA. Même rapport que importer_questions."""
    donnees = pd.read_excel(fichier, dtype=str, keep_default_na=False, engine='openpyxl')
    if 'texte' not in donnees.columns:
        donnees = donnees.rename(columns={'texte_question': 'texte'})
    return _importer_lignes(donnees, ('texte', 'type_question', 'matiere_combinee'), _ImportExamen())


def importer_questions(fichier, type_source, creer_matieres=False):
    """
    Importe la première feuille du classeur. type_source : 'quiz' ou 'evaluation'.
    Une ligne en erreur est signalée sans bloquer les autres.
    """
    donnees = pd.read_excel(fichier, dtype=str, keep_default_na=False, engine='openpyxl')
    if type_source == 'quiz' and 'texte' not in donnees.columns:
        # Le modèle de « Import Excel » nomme cette colonne autrement
        donnees = donnees.rename(columns={'texte_question': 'texte'})
    ranger_les_lecons(type_source)  # avant l'import, sinon les questions déjà là seraient ajoutées une seconde fois
    return _importer_lignes(donnees, ('texte', 'type_question', 'matiere_nom'),
                            _ImportQuiz(type_source, creer_matieres))


def _importer_lignes(donnees, colonnes, importer_ligne):
    manquantes = [c for c in colonnes if c not in donnees.columns]
    if manquantes:
        raise ValueError(f"Colonnes manquantes : {', '.join(manquantes)}")

    erreurs = []
    with transaction.atomic():  # un seul enregistrement sur le disque pour tout le fichier
        importees, existantes = _importer_une_a_une(donnees, importer_ligne, erreurs)
    return {
        'questions_importees': importees,
        'questions_existantes': existantes,
        'questions_echouees': len(erreurs),
        'erreurs': erreurs,
    }


def _importer_une_a_une(donnees, importer_ligne, erreurs):
    importees, existantes = 0, 0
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
            importer_ligne.oublier()  # ce qui a été créé pour cette ligne vient d'être annulé
    return importees, existantes
