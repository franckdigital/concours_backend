"""Évaluations ENA par matière : questions nouvelles d'abord, 50 par tentative et 200 par jour au plus."""
import logging
from datetime import timedelta

from django.db import models, transaction
from django.utils import timezone

from prepaconcours import tirage
from prepaconcours.models import Lecon, Matiere, Question, SessionQuiz

logger = logging.getLogger(__name__)


class EvaluationManager:
    QUESTIONS_PER_EVALUATION = 30  # si l'application n'en demande pas un nombre précis
    MAX_QUESTIONS = tirage.MAX_PAR_TENTATIVE
    LIMITE_PAR_JOUR = tirage.LIMITE_PAR_JOUR

    def __init__(self, user):
        self.user = user

    @staticmethod
    def questions(matiere_id):
        return Question.objects.filter(
            matiere_id=matiere_id, matiere__choix_concours='ENA', type_source='evaluation', lecon__isnull=False)

    def get_weekly_evaluation_stats(self):
        """Évaluations de la semaine courante. La limite porte sur les questions par jour, pas sur leur nombre."""
        from prepaconcours.views import sessions_evaluation

        debut = timezone.localdate() - timedelta(days=timezone.localdate().weekday())
        fin = debut + timedelta(days=6)
        return {
            'evaluations_this_week': sessions_evaluation(self.user).filter(date_debut__date__range=[debut, fin]).count(),
            'max_evaluations_per_week': None,
            'used_questions': [],
            'can_start_evaluation': True,
            'limite_par_jour': self.LIMITE_PAR_JOUR,
            'max_questions': self.MAX_QUESTIONS,
            'week_start': debut,
            'week_end': fin,
        }

    def create_matiere_evaluation_session(self, matiere_id, nb_questions=None, lecon_id=None):
        """Évaluation sur une leçon, ou sur toute la matière sans lecon_id.
        Lève ValueError si la matière n'a pas de question, LimiteAtteinte si la journée est épuisée
        """
        matiere = Matiere.objects.filter(id=matiere_id, choix_concours='ENA').first()
        if not matiere:
            raise ValueError('Matière ENA introuvable')
        try:
            souhaite = max(int(nb_questions or self.QUESTIONS_PER_EVALUATION), 1)
        except (TypeError, ValueError):
            raise ValueError('Nombre de questions invalide')
        questions, lecon = self.questions(matiere.id), None
        if lecon_id:
            if not str(lecon_id).isdecimal():
                raise ValueError('Leçon invalide')
            lecon = Lecon.objects.filter(id=lecon_id, matiere=matiere, type_lecon='evaluation', active=True).first()
            if not lecon:
                raise ValueError('Leçon d\'évaluation introuvable')
            questions = questions.filter(lecon=lecon)
        nombre = tirage.nombre_autorise(self.user, matiere, 'evaluation', souhaite)
        tirees = tirage.tirer_questions(self.user, questions, nombre)
        if not tirees:
            raise ValueError(f'Aucune question d\'évaluation disponible en {matiere.nom}')
        # La session doit porter une leçon : la plus représentée dans le tirage
        lecon = lecon or Lecon.objects.filter(questions__in=tirees).annotate(n=models.Count('questions')).order_by('-n', 'id').first()
        with transaction.atomic():
            session = SessionQuiz.objects.create(
                utilisateur=self.user, matiere=matiere, lecon=lecon, nb_questions=len(tirees), choix_concours='ENA')
            session.questions.set(tirees)
        return session

    def get_matiere_evaluation_stats(self, matiere_id):
        disponibles = self.questions(matiere_id).count()
        restantes = tirage.questions_restantes(self.user, matiere_id, 'evaluation')
        return {
            **self.get_weekly_evaluation_stats(),
            'available_questions_count': disponibles,
            'matiere_evaluations_total': SessionQuiz.objects.filter(
                utilisateur=self.user, matiere_id=matiere_id, choix_concours='ENA').count(),
            'restantes_aujourdhui': restantes,
            'can_start_matiere_evaluation': disponibles > 0 and restantes > 0,
        }


def get_evaluation_manager(user):
    return EvaluationManager(user)
