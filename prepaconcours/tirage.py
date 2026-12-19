"""
Choix des questions d'un quiz ou d'une évaluation ENA, et limite quotidienne.

Un candidat reçoit d'abord les questions qu'il n'a jamais traitées. S'il n'en reste pas assez, le quiz est complété
par d'anciennes questions : celles qu'il a ratées, puis celles qu'il a réussies.
"""
import random

from django.db.models import Count, Q
from django.utils import timezone
from rest_framework.exceptions import APIException

from .models import Lecon, Question, ReponseTentative

LIMITE_PAR_JOUR = 200  # questions par matière et par type (quiz, évaluation)
MAX_PAR_TENTATIVE = 50
LIBELLES = {'quiz': 'quiz', 'evaluation': 'évaluation'}


class LimiteAtteinte(APIException):
    status_code = 429
    default_code = 'limite_atteinte'

    def __init__(self, matiere, type_source):
        super().__init__({
            'code': self.default_code,
            'detail': message_limite(matiere, type_source),
            'matiere': matiere.id,
            'type_source': type_source,
            'limite': LIMITE_PAR_JOUR,
        })


def message_limite(matiere, type_source):
    return (f"Vous avez atteint votre limite de {LIMITE_PAR_JOUR} questions de {LIBELLES[type_source]} aujourd'hui en "
            f"{matiere.nom}. Revenez demain, ou choisissez une autre matière.")


def _debut_du_jour():
    return timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)


def _reponses_du_jour(user, type_source):
    return ReponseTentative.objects.filter(
        tentative__utilisateur=user, tentative__session__date_debut__gte=_debut_du_jour(),
        tentative__session__choix_concours='ENA', question__type_source=type_source)


def questions_du_jour(user, matiere_id, type_source):
    """Nombre de questions traitées aujourd'hui dans cette matière"""
    return _reponses_du_jour(user, type_source).filter(question__matiere_id=matiere_id).count()


def questions_restantes(user, matiere_id, type_source):
    return max(LIMITE_PAR_JOUR - questions_du_jour(user, matiere_id, type_source), 0)


def limites_du_jour(user, type_source):
    """{matière: nombre de questions traitées aujourd'hui}"""
    return dict(_reponses_du_jour(user, type_source).values_list('question__matiere_id').annotate(n=Count('id')))


def _deja_traitees(user, questions):
    """{question: réussie ou non à la dernière réponse} pour les questions déjà traitées par le candidat"""
    reponses = ReponseTentative.objects.filter(tentative__utilisateur=user, question__in=questions)
    return dict(reponses.order_by('id').values_list('question_id', 'est_correct'))


def tirer_questions(user, questions, nombre):
    """Identifiants de `nombre` questions au plus, nouvelles d'abord, dans un ordre mélangé"""
    traitees = _deja_traitees(user, questions)
    groupes = [[], [], []]  # nouvelles, ratées, réussies
    for identifiant in questions.order_by().values_list('id', flat=True):
        groupes[0 if identifiant not in traitees else 2 if traitees[identifiant] else 1].append(identifiant)
    tirees = []
    for groupe in groupes:
        random.shuffle(groupe)
        tirees += groupe[:max(nombre - len(tirees), 0)]
    random.shuffle(tirees)
    return tirees


def nombre_autorise(user, matiere, type_source, souhaite):
    """Nombre de questions ramené au maximum par tentative et à ce qui reste pour la journée"""
    restantes = questions_restantes(user, matiere.id, type_source)
    if restantes == 0:
        raise LimiteAtteinte(matiere, type_source)
    return min(souhaite, MAX_PAR_TENTATIVE, restantes)


def questions_ordonnees(session, questions):
    """Ordre propre à la session, toujours le même : un quiz repris ou corrigé garde ses numéros"""
    questions = sorted(questions, key=lambda q: q.id)
    random.Random(session.id).shuffle(questions)
    return questions


def type_de_session(session):
    """'quiz' ou 'evaluation', d'après les questions de la session"""
    premiere = session.questions.values_list('type_source', flat=True).first()
    return premiere or (session.lecon.type_lecon if session.lecon else 'quiz')


def _lecons_avec_nouveautes(user, matiere, type_source):
    """Leçons actives de ce type : (leçon, total, jamais traitées)"""
    traitees = dict(ReponseTentative.objects.filter(
        tentative__utilisateur=user, question__matiere=matiere, question__type_source=type_source,
    ).values_list('question__lecon_id').annotate(n=Count('question_id', distinct=True)))
    lecons = Lecon.objects.filter(matiere=matiere, type_lecon=type_source, active=True).select_related('domaine__sous_categorie').annotate(
        total=Count('questions', filter=Q(questions__type_source=type_source))).filter(total__gt=0)
    return [(lecon, lecon.total, lecon.total - traitees.get(lecon.id, 0)) for lecon in lecons]


def _nom_complet(lecon):
    """« Histoire (Mali) » : le même nom de leçon sert pour plusieurs pays"""
    groupe = lecon.domaine.sous_categorie.nom if lecon.domaine and lecon.domaine.sous_categorie else ''
    return lecon.nom if lecon.nom.startswith(groupe) else f'{lecon.nom} ({groupe})'  # pas « Synonymes 1 (Synonymes) »


def suite(user, session):
    """Ce que le candidat peut faire après un quiz ou une évaluation : recommencer, continuer, changer de quiz"""
    matiere, type_source = session.matiere, type_de_session(session)
    faites = questions_du_jour(user, matiere.id, type_source)
    restantes = max(LIMITE_PAR_JOUR - faites, 0)
    maximum = min(MAX_PAR_TENTATIVE, restantes)
    retour = {
        'type_source': type_source,
        'matiere': matiere.id,
        'matiere_nom': matiere.nom,
        'limite': LIMITE_PAR_JOUR,
        'faites_aujourdhui': faites,
        'restantes_aujourdhui': restantes,
        'limite_atteinte': restantes == 0,
        'meme_lecon': None,
        'proposition': None,
        'message': '',
    }
    if restantes == 0:
        retour['message'] = message_limite(matiere, type_source)
        return retour

    # Une évaluation porte sur une leçon, ou mélange celles de toute la matière
    if type_source == 'evaluation' and session.questions.values('lecon').distinct().count() > 1:
        questions = Question.objects.filter(matiere=matiere, type_source='evaluation', lecon__isnull=False)
        total = questions.count()
        nouvelles = total - len(_deja_traitees(user, questions))
        retour['proposition'] = {
            'mode': 'evaluation', 'lecon': None, 'lecon_nom': None, 'disponibles': total, 'nouvelles': nouvelles,
            'nb_questions': min(maximum, total)}
        retour['message'] = (f'Il reste {nouvelles} questions que vous n\'avez jamais traitées dans cette matière.' if nouvelles
                             else 'Vous avez traité toutes les questions : la prochaine évaluation reprendra d\'abord celles que vous avez ratées.')
        return retour

    lecons = _lecons_avec_nouveautes(user, matiere, type_source)
    ordre = session.lecon.ordre if session.lecon else -1
    autres = []
    for lecon, total, nouvelles in lecons:
        if lecon.id == session.lecon_id:
            retour['meme_lecon'] = {'lecon': lecon.id, 'lecon_nom': _nom_complet(lecon), 'disponibles': total, 'nouvelles': nouvelles,
                                    'nb_questions': min(maximum, nouvelles)}
        elif nouvelles:
            # La leçon qui a le plus de nouveautés ; à égalité, la suivante dans la matière
            autres.append((-nouvelles, lecon.ordre <= ordre, lecon.ordre, lecon.id, lecon, total, nouvelles))
    if autres:
        *_, lecon, total, nouvelles = min(autres, key=lambda a: a[:4])
        retour['proposition'] = {'mode': 'lecon', 'lecon': lecon.id, 'lecon_nom': _nom_complet(lecon), 'disponibles': total, 'nouvelles': nouvelles,
                                 'nb_questions': min(maximum, nouvelles)}
        retour['message'] = f'Nous vous proposons « {_nom_complet(lecon)} » : {nouvelles} questions que vous n\'avez jamais traitées.'
    else:
        total = sum(total for _, total, _ in lecons)
        nouvelles = sum(nouvelles for *_, nouvelles in lecons)
        retour['proposition'] = {'mode': 'mixte', 'lecon': None, 'lecon_nom': None, 'disponibles': total, 'nouvelles': nouvelles,
                                 'nb_questions': min(maximum, total)}
        retour['message'] = (f'Les autres {"quiz" if type_source == "quiz" else "évaluations"} n\'ont plus de question nouvelle. Nous vous proposons un mélange de toute la matière : '
                             'd\'abord les questions restantes et celles que vous avez ratées.')
    return retour
