from io import BytesIO, StringIO
from pathlib import Path

import pandas as pd
from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from .correction import bonne_reponse_ena, choix_ordonnes
from .models import ConfigurationComposition, Cycle, ImportExcel, Lecon, Matiere, Question, QuestionExamen, SessionComposition, Utilisateur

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
                         {'questions_importees': 30, 'questions_existantes': 0, 'questions_echouees': 0, 'erreurs': []})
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


class SeedsParMatiereTest(TestCase):
    """Seeds « Questions et réponses » : leçons de chaque matière et hiérarchie de culture générale"""

    importer = ImportCompletTest.importer

    def setUp(self):
        ImportCompletTest.setUp(self)
        # Noms tels qu'ils sont saisis en production
        for nom in ('Aptitude Verbale', 'Culture Générale', 'Anglais', "Logique d'Organisation",
                    'Logique Numérique (Aptitude Numérique)'):
            Matiere.objects.create(nom=nom, choix_concours='ENA', tour_ena='premier_tour')

    def importer_seed(self, nom):
        reponse = self.importer((SEED.parent / nom).read_bytes(), import_type='questions')
        self.assertEqual((reponse.status_code, reponse.data['errors']), (200, []))

    def test_lecons_de_chaque_matiere(self):
        for _ in range(2):
            self.importer_seed('seed_lecons_quiz.xlsx')
            self.assertEqual((Matiere.objects.count(), Lecon.objects.count(), Question.objects.count()), (5, 16, 80))
        self.verifier_seed('seed_lecons_quiz.xlsx')

    def test_culture_generale(self):
        for _ in range(2):
            self.importer_seed('seed_culture_generale.xlsx')
            self.assertEqual((Lecon.objects.count(), Question.objects.count()), (52, 168))
        self.verifier_seed('seed_culture_generale.xlsx')
        # « Sport » existe pour plusieurs pays sans que les questions se mélangent
        self.assertEqual(Lecon.objects.filter(nom='Sport').count(), 7)

        matiere = Matiere.objects.get(nom='Culture Générale')
        with self.assertNumQueries(4):
            donnees = self.client.get(f'/api/ena-navigation/arborescence/?matiere_id={matiere.id}').data
        pays = {p['nom']: p['lecons'] for c in donnees['categories'] for p in c['sous_categories']}
        self.assertEqual(len(donnees['categories']), 5)
        self.assertEqual(len(pays), 24)
        self.assertEqual({lecon['nom']: lecon['nb_questions'] for lecon in pays['Ghana']}, {'Histoire': 3, 'Sport': 3})
        self.assertEqual(len(pays["Côte d'Ivoire"]), 6)
        self.assertEqual(donnees['autres_lecons'], [])
        self.assertEqual(self.client.get('/api/ena-navigation/arborescence/?matiere_id=x').status_code, 400)

    def verifier_seed(self, nom, source='quiz'):
        for ligne in pd.read_excel(SEED.parent / nom, dtype=str, keep_default_na=False).to_dict('records'):
            lecon = {'lecon__nom': ligne['lecon_nom']}
            if ligne['sous_categorie_nom']:
                lecon['lecon__domaine__sous_categorie__nom'] = ligne['sous_categorie_nom']
            texte = ligne.get('texte_question') or ligne['texte']
            question = Question.objects.get(texte=texte, type_source=source, **lecon)
            attendue = ligne['bonne_reponse'].replace(',', '') or ligne['reponse_attendue']
            if question.type_question == 'vrai_faux':
                attendue = {'VRAI': 'A', 'FAUX': 'B'}[attendue]
            self.assertEqual(bonne_reponse_ena(question, choix_ordonnes(question)), attendue, question.texte)

    def test_lecon_creee_dans_l_admin(self):
        matiere = Matiere.objects.get(nom='Anglais')
        donnees = {'nom': 'Reading', 'matiere': matiere.id, 'type_lecon': 'quiz'}
        creee = self.client.post('/api/lecons/', donnees, format='json')
        self.assertEqual(creee.status_code, 201, creee.data)
        self.assertEqual(self.client.post('/api/lecons/', donnees, format='json').status_code, 400)
        modifiee = self.client.put(f"/api/lecons/{creee.data['id']}/", {**donnees, 'ordre': 3}, format='json')
        self.assertEqual(modifiee.status_code, 200, modifiee.data)

    def verifier_seed_questions(self):
        self.verifier_seed('seed_questions_quiz.xlsx')
        self.verifier_seed('seed_questions_evaluation.xlsx', 'evaluation')
        for source, questions, lecons in (('quiz', 248, 68), ('evaluation', 85, 12)):
            self.assertEqual(Question.objects.filter(type_source=source).count(), questions)
            self.assertEqual(Lecon.objects.filter(type_lecon=source).count(), lecons)
        self.assertEqual(Matiere.objects.count(), 5)
        for matiere in Matiere.objects.all():
            reponse = self.client.post('/api/evaluation/matiere/create/', {
                'matiere_id': matiere.id, 'nb_questions': 10}, format='json')
            self.assertEqual(reponse.status_code, 200, reponse.data)

    def test_commande_seed_questions(self):
        for _ in range(2):
            call_command('seed_questions', stdout=StringIO())
        self.verifier_seed_questions()

    def test_commande_sur_une_base_vide(self):
        Matiere.objects.all().delete()
        call_command('seed_questions', stdout=StringIO())
        self.verifier_seed_questions()

    def test_boutons_des_pages_questions(self):
        """Pages Questions Quiz et Questions Éval, importées deux fois puis complétées par la commande"""
        for attendu in ('questions_importees', 'questions_existantes'):
            for url, nom, total in (('import-questions', 'seed_questions_quiz.xlsx', 248),
                                    ('import-questions-evaluation', 'seed_questions_evaluation.xlsx', 85)):
                reponse = self.importer((SEED.parent / nom).read_bytes(), url=f'/api/admin/{url}/')
                self.assertEqual((reponse.status_code, reponse.data['rapport']['erreurs']), (200, []))
                self.assertEqual(reponse.data['rapport'][attendu], total)
        call_command('seed_questions', stdout=StringIO())
        self.verifier_seed_questions()

    def test_mauvais_fichier_refuse(self):
        quiz = (SEED.parent / 'seed_questions_quiz.xlsx').read_bytes()
        self.assertEqual(self.importer(quiz, url='/api/admin/import-questions-evaluation/').status_code, 400)
        self.assertEqual(Question.objects.count(), 0)

    def test_import_general_du_fichier_quiz(self):
        self.importer_seed('seed_questions_quiz.xlsx')
        self.assertEqual(Question.objects.count(), 248)


class QuestionsExamenTest(TestCase):
    URL = '/api/admin/import-questions-ena/'
    importer = ImportCompletTest.importer
    setUp = ImportCompletTest.setUp

    def test_import_puis_sans_doublon(self):
        fichier = (SEED.parent / 'seed_questions_examen.xlsx').read_bytes()
        for attendu in ('questions_importees', 'questions_existantes'):
            reponse = self.importer(fichier, url=self.URL)
            self.assertEqual((reponse.status_code, reponse.data['rapport']['erreurs']), (200, []))
            self.assertEqual(reponse.data['rapport'][attendu], 160)
        call_command('seed_questions', type='examen', stdout=StringIO())
        self.assertEqual(QuestionExamen.objects.filter(active=True, validee=True).count(), 160)
        for ligne in pd.read_excel(SEED.parent / 'seed_questions_examen.xlsx', dtype=str).to_dict('records'):
            question = QuestionExamen.objects.get(texte=ligne['texte'], choix_a=ligne['choix_a'], choix_b=ligne['choix_b'])
            self.assertEqual((question.bonne_reponse, question.matiere_combinee),
                             (ligne['bonne_reponse'], ligne['matiere_combinee']))
        self.assertEqual(len(self.client.get('/api/questions-examen/').data), 160)
        for matiere, nombre in (('culture_aptitude', 40), ('logique_combinee', 40), ('anglais', 20)):
            reponse = self.client.post('/api/sessions_composition/', {'matiere_combinee': matiere}, format='json')
            self.assertEqual(reponse.status_code, 201, reponse.data)
            self.assertEqual(len(SessionComposition.objects.latest('id').questions_ids), nombre)

    def test_modele_de_l_admin(self):
        modele = self.client.get('/api/admin/template-excel-ena/').content
        reponse = self.importer(modele, url=self.URL)
        self.assertEqual((reponse.status_code, reponse.data['rapport']['erreurs']), (200, []))
        self.assertGreater(QuestionExamen.objects.count(), 0)

    def test_creation_apres_suppression(self):
        donnees = {'matiere_combinee': 'anglais', 'type_question': 'vrai_faux', 'bonne_reponse': 'VRAI'}
        creees = [self.client.post('/api/questions-examen/', {**donnees, 'texte': t}, format='json') for t in 'abc']
        self.assertEqual([r.status_code for r in creees], [201] * 3)
        self.client.delete(f"/api/questions-examen/{creees[0].data['id']}/")
        self.assertEqual(self.client.post('/api/questions-examen/', {**donnees, 'texte': 'd'}, format='json').status_code, 201)

    def test_nombre_de_questions_de_la_configuration(self):
        call_command('seed_questions', type='examen', stdout=StringIO())
        ConfigurationComposition.objects.update_or_create(
            matiere_combinee='culture_aptitude', defaults={'nombre_questions': 60, 'nom_affichage': 'CG + AV'})
        session = self.client.post('/api/sessions_composition/', {'matiere_combinee': 'culture_aptitude'}, format='json').data
        self.assertEqual(session['nombre_questions'], 60)
        questions = self.client.get(f"/api/sessions_composition/{session['id']}/questions/").data
        self.assertEqual(len(questions), 60)

    def test_suppression_multiple(self):
        call_command('seed_questions', stdout=StringIO())
        candidat = APIClient()
        candidat.force_authenticate(Utilisateur.objects.create_user('candidat@test.ci', 'x', nom_complet='Candidat'))
        for url, modele in (('questions-examen', QuestionExamen), ('questions', Question), ('lecons', Lecon)):
            ids = list(modele.objects.values_list('id', flat=True))
            url = f'/api/{url}/supprimer/'
            self.assertEqual(candidat.post(url, {'ids': ids}, format='json').status_code, 403)
            for invalide in ([], None, ['x'], 'tout'):
                self.assertEqual(self.client.post(url, {'ids': invalide}, format='json').status_code, 400)
            self.assertEqual(modele.objects.count(), len(ids))
            self.assertEqual(self.client.post(url, {'ids': ids[:2]}, format='json').data, {'supprimes': 2})
            self.assertEqual(modele.objects.count(), len(ids) - 2)
            self.client.post(url, {'ids': ids}, format='json')
            self.assertEqual(modele.objects.count(), 0)
