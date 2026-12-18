from io import BytesIO
from pathlib import Path

import pandas as pd
from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient

from .correction import bonne_reponse_ena, choix_ordonnes
from .models import Cycle, ImportExcel, Lecon, Matiere, Question, Utilisateur

SEED = Path(settings.BASE_DIR) / 'seeds' / 'seed_concours.xlsx'


class ImportCompletTest(TestCase):
    def setUp(self):
        self.admin = Utilisateur.objects.create_superuser('admin@test.ci', 'x', nom_complet='Admin')
        self.client = APIClient()
        self.client.force_authenticate(self.admin)

    def importer(self, contenu, import_type='complet', url='/api/imports/'):
        fichier = SimpleUploadedFile('seed.xlsx', contenu)
        return self.client.post(url, {'file': fichier, 'import_type': import_type}, format='multipart')

    def classeur_modifie(self, feuille, ligne, colonne, valeur):
        feuilles = pd.read_excel(SEED, sheet_name=None, dtype=str, keep_default_na=False)
        feuilles[feuille].loc[ligne, colonne] = valeur
        sortie = BytesIO()
        with pd.ExcelWriter(sortie, engine='openpyxl') as ecrivain:
            for nom, donnees in feuilles.items():
                donnees.to_excel(ecrivain, sheet_name=nom, index=False)
        return sortie.getvalue()

    def test_seed_importe_puis_sans_doublon(self):
        reponse = self.importer(SEED.read_bytes())
        self.assertEqual(reponse.status_code, 200, reponse.data)
        self.assertEqual(Question.objects.filter(type_source='quiz').count(), 30)
        self.assertEqual(Question.objects.filter(type_source='evaluation').count(), 30)
        self.assertTrue(Cycle.objects.filter(nom='Cycle Moyen Supérieur').exists())
        total = Question.objects.count()

        reponse = self.importer(SEED.read_bytes())
        self.assertEqual(reponse.data['nombre_elements_importes'], 0)
        self.assertEqual(Question.objects.count(), total)
        self.assertEqual(ImportExcel.objects.count(), 2)

    def test_classeur_reconnu_avec_le_type_par_defaut(self):
        reponse = self.importer(SEED.read_bytes(), 'questions')
        self.assertEqual(reponse.status_code, 200, reponse.data)
        self.assertEqual(Question.objects.count(), 60)

    def test_bonnes_reponses(self):
        self.importer(SEED.read_bytes())
        self.verifier_bonnes_reponses()

    def test_vrai_faux_converti_par_excel(self):
        self.assertEqual(self.importer(self.classeur_modifie('Quiz', 2, 'bonne_reponse', True)).status_code, 200)
        self.verifier_bonnes_reponses()

    def test_fichiers_au_format_des_modeles(self):
        quiz = self.importer((SEED.parent / 'seed_quiz.xlsx').read_bytes(), 'questions')
        self.assertEqual((quiz.status_code, quiz.data['created'], quiz.data['errors']), (200, 30, []))
        self.assertFalse(Lecon.objects.filter(type_lecon='quiz', domaine=None).exists())
        evaluation = self.importer(
            (SEED.parent / 'seed_evaluations.xlsx').read_bytes(), url='/api/admin/import-questions-evaluation/')
        self.assertEqual(evaluation.data['rapport'],
                         {'questions_importees': 30, 'questions_echouees': 0, 'erreurs': []})
        self.verifier_bonnes_reponses()

    def verifier_bonnes_reponses(self):
        for feuille, source in (('Quiz', 'quiz'), ('Evaluations', 'evaluation')):
            for ligne in pd.read_excel(SEED, sheet_name=feuille, dtype=str, keep_default_na=False).to_dict('records'):
                question = Question.objects.get(texte=ligne['texte'], type_source=source)
                attendue = ligne['bonne_reponse'].replace(',', '') or ligne['reponse_attendue']
                if question.type_question == 'vrai_faux':
                    attendue = {'VRAI': 'A', 'FAUX': 'B'}[attendue]
                self.assertEqual(bonne_reponse_ena(question, choix_ordonnes(question)), attendue, question.texte)

    def test_quiz_et_evaluation_demarrent(self):
        self.importer(SEED.read_bytes())
        for lecon in Lecon.objects.filter(type_lecon='quiz'):
            reponse = self.client.post('/api/sessions_quiz/', {
                'matiere': lecon.matiere_id, 'lecon': lecon.id, 'nb_questions': 5, 'choix_concours': 'ENA'}, format='json')
            self.assertEqual(reponse.status_code, 201, reponse.data)
        for matiere in Matiere.objects.filter(tour_ena='premier_tour'):
            reponse = self.client.post('/api/evaluation/matiere/create/', {
                'matiere_id': matiere.id, 'nb_questions': 10}, format='json')
            self.assertEqual(reponse.status_code, 200, reponse.data)

    def test_une_erreur_annule_tout(self):
        reponse = self.importer(self.classeur_modifie('Quiz', 3, 'bonne_reponse', 'Z'))
        self.assertEqual(reponse.status_code, 400)
        self.assertIn('Quiz, ligne 5', reponse.data['detail'])
        self.assertEqual(Cycle.objects.count() + Matiere.objects.count() + Question.objects.count(), 0)

    def test_cycle_modifiable_au_premier_tour(self):
        self.importer(SEED.read_bytes())
        matiere = Matiere.objects.get(nom='Aptitude verbale')
        cycle = Cycle.objects.get(nom='Cycle Moyen Supérieur')
        donnees = {'nom': matiere.nom, 'choix_concours': 'ENA', 'tour_ena': 'premier_tour',
                   'matiere_examen_national': None}
        for valeur in (cycle.id, None):
            reponse = self.client.put(f'/api/matieres/{matiere.id}/', {**donnees, 'cycle': valeur}, format='json')
            self.assertEqual((reponse.status_code, reponse.data['cycle']), (200, valeur))
            matiere.refresh_from_db()
            matiere.full_clean()

    def test_cycle_transmis_au_mobile(self):
        self.importer(SEED.read_bytes())
        cycle = Cycle.objects.get(nom='Cycle Moyen')
        Matiere.objects.filter(nom='Aptitude verbale').update(cycle=cycle)
        attendu = {'Aptitude verbale': cycle.id, 'Culture Générale': None, 'Logique Numérique': None}
        quiz = self.client.get('/api/ena-navigation/matieres_par_tour/?tour=premier_tour').data
        self.assertEqual({m['nom']: m['cycle'] for m in quiz}, attendu)
        evaluations = self.client.get('/api/evaluation/matieres/with-stats/').data['data']
        self.assertEqual({m['nom']: m['cycle'] for m in evaluations if m['available_questions']}, attendu)

    def test_fichier_illisible(self):
        self.assertEqual(self.importer(b'pas un classeur').status_code, 400)

    def test_reserve_aux_administrateurs(self):
        self.client.force_authenticate(Utilisateur.objects.create_user('u@test.ci', password='x', nom_complet='U'))
        self.assertEqual(self.importer(SEED.read_bytes()).status_code, 403)
