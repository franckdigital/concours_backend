"""
Remplit la base : Matière > Catégorie > Sous-catégorie > Domaine > Leçon > Questions,
et les questions d'examen (composition nationale).

    python manage.py seed_questions                 # quiz, évaluations et examen
    python manage.py seed_questions --type quiz
    python manage.py seed_questions --type evaluation
    python manage.py seed_questions --type examen
    python manage.py seed_questions --dossier seeds/questions            # les lots de generer_questions
    python manage.py seed_questions --dossier seeds/questions --type quiz

Peut être relancé : ce qui existe déjà n'est pas recréé.
"""
from contextlib import nullcontext
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from prepaconcours.generateur.production import DOSSIERS
from prepaconcours.import_questions import importer_questions, importer_questions_examen
from prepaconcours.rangement import ranger_les_lecons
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

        parser.add_argument('--dossier', help='Importe tous les classeurs des sous-dossiers quiz, evaluations et examens')

    def _fichiers(self, type_source, dossier):
        if not dossier:
            chemin = Path(settings.BASE_DIR) / 'seeds' / FICHIERS[type_source]
            if not chemin.exists():
                raise CommandError(f'Fichier introuvable : {chemin}')
            return [chemin]
        return sorted(f for f in (Path(dossier) / DOSSIERS[type_source]).glob('*.xlsx') if not f.name.startswith('~$'))

    def handle(self, *args, **options):
        fichiers = [(type_source, chemin) for type_source in ([options['type']] if options['type'] else FICHIERS)
                    for chemin in self._fichiers(type_source, options['dossier'])]
        if not fichiers:
            raise CommandError(f"Aucun classeur trouvé dans {options['dossier']}")
        for type_source in ('quiz', 'evaluation'):
            if options['type'] in (None, type_source):
                questions, lecons = ranger_les_lecons(type_source)
                if questions:
                    self.stdout.write(f'Culture générale ({type_source}) : {questions} questions rangées dans la hiérarchie')
                if lecons:
                    self.stdout.write(f'Autres matières ({type_source}) : {lecons} leçons regroupées par thématique')
        # Les lots sont volumineux : chacun est enregistré à part, et la commande peut être relancée
        with transaction.atomic() if not options['dossier'] else nullcontext():
            for type_source, chemin in fichiers:
                with transaction.atomic():
                    rapport = (importer_questions_examen(chemin) if type_source == 'examen'
                               else importer_questions(chemin, type_source, creer_matieres=True))
                    if rapport['erreurs']:
                        raise CommandError(f'{chemin.name} : rien n\'a été enregistré.\n' + '\n'.join(rapport['erreurs']))
                self.stdout.write(
                    f"{chemin.name if options['dossier'] else type_source} : {rapport['questions_importees']} questions créées, "
                    f"{rapport['questions_existantes']} déjà présentes")

        self.stdout.write(self.style.SUCCESS(
            f'Dans la base : {Matiere.objects.filter(choix_concours="ENA", tour_ena="premier_tour").count()} matières, '
            f'{Categorie.objects.count()} catégories, {SousCategorie.objects.count()} sous-catégories, '
            f'{Domaine.objects.count()} domaines, '
            f'{Lecon.objects.filter(type_lecon="quiz").count()} leçons de quiz, '
            f'{Lecon.objects.filter(type_lecon="evaluation").count()} leçons d\'évaluation, '
            f'{Question.objects.count()} questions, '
            f'{QuestionExamen.objects.count()} questions d\'examen'))
