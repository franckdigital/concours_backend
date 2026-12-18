"""
Génère une semaine de questions nouvelles (quiz, évaluations, examens) et le plan des leçons.

    python manage.py generer_questions
    python manage.py generer_questions --dossier "C:/.../questions" --lecons "C:/.../leçons"
    python manage.py generer_questions --examen 0            # sans questions d'examen

Les textes déjà présents dans les classeurs du dossier, dans seeds/ ou dans la base ne sont jamais repris.
Importer ensuite avec : python manage.py seed_questions --dossier <dossier>
"""
from datetime import date as Date
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError

from prepaconcours.generateur.base import cle
from prepaconcours.generateur.production import DOSSIERS, JOURS_PAR_SEMAINE, QUESTIONS_PAR_LECON, Epuise, ecrire_lecons, ecrire_lot, produire, textes_des_classeurs
from prepaconcours.models import Question, QuestionExamen


class Command(BaseCommand):
    help = 'Génère des classeurs de questions uniques : 200 par jour, par matière et par type'

    def add_arguments(self, parser):
        seeds = Path(settings.BASE_DIR) / 'seeds'
        parser.add_argument('--dossier', default=str(seeds / 'questions'), help='Dossier des questions (quiz, evaluations, examens)')
        parser.add_argument('--lecons', default=str(seeds / 'lecons'), help='Dossier du plan des leçons')
        parser.add_argument('--par-jour', type=int, default=200, help='Questions par jour, par matière et par type (200)')
        parser.add_argument('--jours', type=int, default=JOURS_PAR_SEMAINE, help='Nombre de jours (7)')
        parser.add_argument('--examen', type=int, default=1000, help='Questions par épreuve d\'examen (1000)')
        parser.add_argument('--date', default=None, help='Date de génération AAAA-MM-JJ (aujourd\'hui)')

    def handle(self, *args, **options):
        par_jour, jours, examen = options['par_jour'], options['jours'], options['examen']
        if par_jour <= 0 or jours <= 0 or par_jour % QUESTIONS_PAR_LECON:
            raise CommandError(f'--par-jour doit être un multiple de {QUESTIONS_PAR_LECON}, et --jours un nombre positif')
        if examen < 0 or examen % 2:
            raise CommandError('--examen doit être un nombre pair')
        try:
            date = Date.fromisoformat(options['date']) if options['date'] else Date.today()
        except ValueError:
            raise CommandError('--date doit être écrite AAAA-MM-JJ')

        dossier = Path(options['dossier'])
        existants = [f for sous_dossier in DOSSIERS.values() for f in (dossier / sous_dossier).glob(f'*_{date.isoformat()}.xlsx')]
        if existants:
            raise CommandError(f'Un lot du {date.isoformat()} existe déjà dans {dossier}. Choisissez une autre --date.')

        deja_vus = textes_des_classeurs(dossier) | textes_des_classeurs(Path(settings.BASE_DIR) / 'seeds')
        try:
            for modele in (Question, QuestionExamen):
                deja_vus.update(cle(texte) for texte in modele.objects.values_list('texte', flat=True).iterator())
        except DatabaseError as erreur:
            self.stderr.write(self.style.WARNING(f'Base non consultée ({erreur}) : seuls les classeurs évitent les doublons.'))
        self.stdout.write(f'{len(deja_vus)} questions déjà connues, à ne pas reprendre')

        try:
            lots = produire(date, deja_vus, par_jour, jours, examen, avertir=lambda m: self.stderr.write(self.style.WARNING(m)))
        except Epuise as erreur:
            raise CommandError(f'Rien n\'a été écrit. {erreur}')
        if not examen:
            lots = (lots[0], lots[1], {}, lots[3])
        ecrits = ecrire_lot(dossier, date, lots, par_jour, jours)
        for chemin, nombre in ecrits:
            self.stdout.write(f'{chemin} : {nombre} questions')
        self.stdout.write(f"{ecrire_lecons(options['lecons'], date, lots, par_jour, jours)} : {len(lots[3])} leçons")
        self.stdout.write(self.style.SUCCESS(f'{sum(n for _, n in ecrits)} questions générées le {date.isoformat()}'))
