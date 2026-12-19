"""
Range dans la hiérarchie les leçons importées sans catégorie ni domaine.

Culture générale : chaque question va dans la leçon de son pays ou de son thème.
Autres matières : la leçon garde son nom et ses questions, elle est seulement placée sous sa thématique.
Les leçons de quiz et celles d'évaluation restent séparées ; les deux suivent la même hiérarchie.
"""
from collections import defaultdict

from django.db import transaction

from .generateur.base import cle
from .generateur.hierarchie import MATIERE, ranger
from .generateur.thematiques import THEMATIQUES, regrouper
from .models import Lecon, Question, SessionQuiz
from .recherche_import import trouver_matiere_ena, trouver_ou_creer_domaine, trouver_ou_creer_lecon


@transaction.atomic
def ranger_culture_generale(type_lecon='quiz'):
    """Déplace les questions et supprime les leçons ainsi vidées. Renvoie le nombre de questions déplacées."""
    matiere = trouver_matiere_ena(MATIERE)
    if not matiere:
        return 0
    destinations, anciennes = defaultdict(list), []
    for lecon in Lecon.objects.filter(matiere=matiere, type_lecon=type_lecon, domaine__isnull=True):
        if not ranger('', '', lecon.nom):
            continue  # leçon créée à la main : elle reste où elle est
        anciennes.append(lecon.id)
        for identifiant, texte, explication in lecon.questions.filter(
                type_source=type_lecon).values_list('id', 'texte', 'explication'):
            destinations[ranger(texte, explication, lecon.nom)].append((identifiant, cle(texte)))

    deplacees = 0
    for (*branche, nom), questions in destinations.items():
        lecon = trouver_ou_creer_lecon(nom, matiere, type_lecon, trouver_ou_creer_domaine(matiere, *branche))
        presentes = {cle(t) for t in lecon.questions.exclude(id__in=[i for i, _ in questions]).values_list('texte', flat=True)}
        deplacees += Question.objects.filter(id__in=[i for i, c in questions if c not in presentes]).update(lecon=lecon)

    vides = Lecon.objects.filter(id__in=anciennes, domaine__isnull=True, questions__isnull=True, questions_examen__isnull=True)
    vides = list(vides.values_list('id', flat=True))
    # Les quiz déjà passés restent dans l'historique des candidats
    SessionQuiz.objects.filter(lecon__in=vides).update(lecon=None)
    Lecon.objects.filter(id__in=vides).delete()
    return deplacees


@transaction.atomic
def regrouper_par_thematique(type_lecon='quiz'):
    """Place les leçons des autres matières sous leur thématique. Renvoie le nombre de leçons placées."""
    placees = 0
    for nom in THEMATIQUES:
        matiere = trouver_matiere_ena(nom)
        for lecon in Lecon.objects.filter(matiere=matiere, type_lecon=type_lecon, domaine__isnull=True) if matiere else []:
            branche = regrouper(nom, lecon.nom)
            if not branche:
                continue  # leçon créée à la main : elle reste où elle est
            domaine = trouver_ou_creer_domaine(matiere, *branche)
            if not domaine.lecons.filter(nom__iexact=lecon.nom, type_lecon=type_lecon).exists():
                lecon.domaine = domaine
                lecon.save(update_fields=['domaine'])
                placees += 1
    return placees


def ranger_les_lecons(type_lecon):
    """(questions de culture générale déplacées, leçons des autres matières placées). type_lecon : 'quiz' ou 'evaluation'"""
    return ranger_culture_generale(type_lecon), regrouper_par_thematique(type_lecon)
