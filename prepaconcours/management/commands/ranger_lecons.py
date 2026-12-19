"""
Range par thématique les leçons de quiz et d'évaluation déjà dans la base, sans rien importer.

    python manage.py ranger_lecons

Peut être relancé : ce qui est déjà rangé ne bouge pas, et les leçons créées à la main restent où elles sont.
"""
from django.core.management.base import BaseCommand

from prepaconcours.models import Lecon
from prepaconcours.rangement import ranger_les_lecons


class Command(BaseCommand):
    help = "Range par thématique les leçons de quiz et d'évaluation déjà importées"

    def handle(self, *args, **options):
        for type_lecon, libelle in (('quiz', 'Quiz'), ('evaluation', 'Évaluations')):
            questions, lecons = ranger_les_lecons(type_lecon)
            reste = Lecon.objects.filter(type_lecon=type_lecon, domaine__isnull=True, questions__isnull=False).distinct()
            self.stdout.write(f'{libelle} : {questions} questions de culture générale rangées, {lecons} leçons des autres matières '
                              f'regroupées, {len(reste)} leçons restent dans « Autres thèmes »')
            for lecon in reste[:20]:
                self.stdout.write(f'    {lecon.matiere.nom} : {lecon.nom}')
        self.stdout.write(self.style.SUCCESS('Terminé'))
