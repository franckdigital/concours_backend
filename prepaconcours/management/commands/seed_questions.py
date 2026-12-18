"""
Remplit la base : Matière > Catégorie > Sous-catégorie > Domaine > Leçon > Questions,
et les questions d'examen (composition nationale).

    python manage.py seed_questions                 # quiz, évaluations et examen
    python manage.py seed_questions --type quiz
    python manage.py seed_questions --type evaluation
    python manage.py seed_questions --type examen

Peut être relancé : ce qui existe déjà n'est pas recréé.
"""
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from prepaconcours.import_questions import importer_questions, importer_questions_examen
from prepaconcours.models import Categorie, Domaine, Lecon, Matiere, Question, QuestionExamen, SousCategorie

FICHIERS = {
    'quiz': 'seed_questions_quiz.xlsx',
    'evaluation': 'seed_questions_evaluation.xlsx',
    'examen': 'seed_questions_examen.xlsx',
}


class Command(BaseCommand):
    help = "Crée les matières, catégories, sous-catégories, domaines, leçons et questions du premier tour ENA"

    def add_arguments(self, parser):
        parser.add_argument('--type', choices=list(FICHIERS), help='Seulement les quiz, les évaluations ou l\'examen')

    def handle(self, *args, **options):
        with transaction.atomic():
            for type_source in [options['type']] if options['type'] else FICHIERS:
                chemin = Path(settings.BASE_DIR) / 'seeds' / FICHIERS[type_source]
                if not chemin.exists():
                    raise CommandError(f'Fichier introuvable : {chemin}')
                rapport = (importer_questions_examen(chemin) if type_source == 'examen'
                           else importer_questions(chemin, type_source, creer_matieres=True))
                if rapport['erreurs']:
                    raise CommandError('Rien n\'a été enregistré.\n' + '\n'.join(rapport['erreurs']))
                self.stdout.write(
                    f"{type_source} : {rapport['questions_importees']} questions créées, "
                    f"{rapport['questions_existantes']} déjà présentes")

        self.stdout.write(self.style.SUCCESS(
            f'Dans la base : {Matiere.objects.filter(choix_concours="ENA", tour_ena="premier_tour").count()} matières, '
            f'{Categorie.objects.count()} catégories, {SousCategorie.objects.count()} sous-catégories, '
            f'{Domaine.objects.count()} domaines, '
            f'{Lecon.objects.filter(type_lecon="quiz").count()} leçons de quiz, '
            f'{Lecon.objects.filter(type_lecon="evaluation").count()} leçons d\'évaluation, '
            f'{Question.objects.count()} questions, '
            f'{QuestionExamen.objects.count()} questions d\'examen'))
