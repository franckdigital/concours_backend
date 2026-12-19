"""
Statistiques d'un candidat, calculées sur tous ses quiz et évaluations ENA
(SessionQuiz) et tous ses quiz Fonction publique (SessionQuizFP).
"""
from collections import Counter
from datetime import timedelta
from typing import NamedTuple, Optional

from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from .models import ReponseFP, SessionQuizFP, Tentative

NB_SEMAINES = 6
NB_RECENTS = 20


class Passage(NamedTuple):
    """Un quiz commencé. `score` (en %) vaut None tant qu'il n'est pas terminé."""
    date: object
    matiere: str
    score: Optional[float]
    secondes: int
    concours: str


def _passages_ena(user):
    # La tentative est créée à la première réponse : un quiz ouvert puis quitté aussitôt ne compte pas
    for t in Tentative.objects.filter(
            utilisateur=user, session__utilisateur=user, session__choix_concours='ENA').select_related('matiere'):
        yield Passage(t.date_test, t.matiere.nom, float(t.score or 0) if t.terminee else None,
                      t.temps_total_en_secondes, 'ENA')


def _passages_fp(user):
    repondu = ReponseFP.objects.filter(session=OuterRef('pk'))
    for s in SessionQuizFP.objects.filter(utilisateur=user).filter(
            Q(statut='terminee') | Exists(repondu)
    ).select_related('lecon__domaine__sous_categorie__categorie__matiere'):
        yield Passage(s.date_debut, s.lecon.domaine.sous_categorie.categorie.matiere.nom,
                      float(s.score or 0) if s.statut == 'terminee' else None,
                      s.temps_total_secondes, 'fonction_publique')


def _moyenne(scores):
    return round(sum(scores) / len(scores), 1) if scores else 0


def _series(jours, aujourdhui):
    """(série en cours, meilleure série) en jours consécutifs. La série d'hier tient encore aujourd'hui."""
    en_cours = meilleure = longueur = 0
    precedent = None
    for jour in sorted(jours):
        longueur = longueur + 1 if precedent and jour - precedent == timedelta(days=1) else 1
        meilleure = max(meilleure, longueur)
        precedent = jour
    if precedent and aujourdhui - precedent <= timedelta(days=1):
        en_cours = longueur
    return en_cours, meilleure


def _par_matiere(termines):
    groupes = {}
    for p in termines:
        groupes.setdefault(p.matiere, []).append(p.score)
    return sorted(({
        'nom': nom,
        'quiz': len(scores),
        'moyenne': _moyenne(scores),
        'meilleur': round(max(scores), 1),
        # Écart entre le premier et le dernier quiz, en points
        'progression': round(scores[-1] - scores[0], 1) if len(scores) > 1 else None,
    } for nom, scores in groupes.items()), key=lambda m: (-m['moyenne'], m['nom']))


def _par_semaine(termines, aujourdhui):
    """Les dernières semaines, du lundi au dimanche, y compris celles sans quiz"""
    lundi = aujourdhui - timedelta(days=aujourdhui.weekday())
    semaines = []
    for recul in range(NB_SEMAINES - 1, -1, -1):
        debut = lundi - timedelta(weeks=recul)
        scores = [p.score for p in termines if debut <= timezone.localdate(p.date) < debut + timedelta(weeks=1)]
        semaines.append({'debut': debut.isoformat(), 'quiz': len(scores), 'moyenne': _moyenne(scores)})
    return semaines


def statistiques_utilisateur(user, concours=None):
    """`concours` : 'ENA', 'fonction_publique', ou None pour les deux"""
    passages = []
    if concours != 'fonction_publique':
        passages += _passages_ena(user)
    if concours != 'ENA':
        passages += _passages_fp(user)
    passages.sort(key=lambda p: p.date)
    termines = [p for p in passages if p.score is not None]
    scores = [p.score for p in termines]
    aujourdhui = timezone.localdate()
    serie, meilleure_serie = _series({timezone.localdate(p.date) for p in passages}, aujourdhui)

    return {
        'totalQuizzes': len(passages),
        'completedQuizzes': len(termines),
        'averageScore': _moyenne(scores),
        'totalTimeSpent': sum(p.secondes for p in termines),
        'favoriteSubject': Counter(p.matiere for p in passages).most_common(1)[0][0] if passages else 'Aucune',
        'bestScore': round(max(scores), 1) if scores else 0,
        'streak': serie,
        'bestStreak': meilleure_serie,
        'recentActivity': [{
            'date': timezone.localdate(p.date).isoformat(),
            'score': round(p.score, 1),
            'subject': p.matiere,
            'concours': p.concours,
        } for p in reversed(termines[-NB_RECENTS:])],
        'matieres': _par_matiere(termines),
        'semaines': _par_semaine(termines, aujourdhui),
        'concoursFilter': concours or 'all',
    }
