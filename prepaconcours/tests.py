from datetime import date, timedelta
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd
from django.conf import settings
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from .correction import bonne_reponse_ena, choix_ordonnes
from .generateur.base import cle
from .generateur.production import MATIERES
from .generateur.thematiques import regrouper
from .rangement import ranger_culture_generale, ranger_les_lecons
from .import_questions import importer_questions
from .models import Abonnement, CategorieFP, ConcoursFP, DomaineFP, LeconFP, MatiereFP, Plan, SessionQuizFP, SousCategorieFP, Tentative, Transaction, Categorie, ConfigurationComposition, Cycle, Domaine, ImportExcel, Lecon, Matiere, Question, QuestionExamen, SessionComposition, SessionQuiz, SousCategorie, Utilisateur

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


class TirageTest(TestCase):
    """Questions nouvelles d'abord, 50 par tentative, 200 par jour, par matière et par type"""

    def setUp(self):
        self.candidat = Utilisateur.objects.create_user('c@test.ci', 'x', nom_complet='Candidat')
        self.client = APIClient()
        self.client.force_authenticate(self.candidat)
        self.matiere = Matiere.objects.create(nom='Anglais', choix_concours='ENA', tour_ena='premier_tour')
        self.lecon = self.creer_lecon('Verbes 1', 30, 1)

    def creer_lecon(self, nom, nombre, ordre, type_source='quiz', matiere=None):
        matiere = matiere or self.matiere
        lecon = Lecon.objects.create(nom=nom, matiere=matiere, type_lecon=type_source, ordre=ordre)
        Question.objects.bulk_create([Question(
            texte=f'{nom} {i}', type_question='texte_court', reponse_attendue='oui', type_source=type_source,
            matiere=matiere, lecon=lecon) for i in range(nombre)])
        return lecon

    def demarrer(self, nombre, lecon='defaut', **autres):
        lecon = self.lecon if lecon == 'defaut' else lecon
        return self.client.post('/api/sessions_quiz/', {
            'matiere': self.matiere.id, 'lecon': lecon and lecon.id, 'nb_questions': nombre, 'choix_concours': 'ENA', **autres}, format='json')

    def repondre(self, session, juste=lambda numero: True):
        """Répond à tout et renvoie les identifiants des questions"""
        ids = [q['id'] for q in self.client.get(f'/api/sessions_quiz/{session}/questions/').data]
        for numero, question in enumerate(ids):
            reponse = self.client.post(f'/api/sessions_quiz/{session}/submit_answer/', {
                'question_id': question, 'reponse_texte': 'oui' if juste(numero) else 'non'}, format='json')
            self.assertEqual(reponse.status_code, 200, reponse.data)
        self.client.post(f'/api/sessions_quiz/{session}/finish/')
        return ids

    def test_nouvelles_puis_ratees(self):
        premieres = self.repondre(self.demarrer(20).data['id'], juste=lambda n: n >= 5)
        ratees = set(premieres[:5])
        session = self.demarrer(15).data
        suivantes = [q['id'] for q in self.client.get(f"/api/sessions_quiz/{session['id']}/questions/").data]
        self.assertEqual(len(set(suivantes)), 15)
        self.assertEqual(set(suivantes) & set(premieres), ratees)  # 10 nouvelles + les 5 ratées
        # L'ordre ne change pas quand on rouvre le quiz
        self.assertEqual(suivantes, [q['id'] for q in self.client.get(f"/api/sessions_quiz/{session['id']}/questions/").data])

    def test_nombre_ramene_au_possible(self):
        self.assertEqual(self.demarrer(100).data['nb_questions'], 30)
        grande = self.creer_lecon('Verbes 2', 80, 2)
        self.assertEqual(self.demarrer(80, grande).data['nb_questions'], 50)
        self.assertEqual(self.demarrer(50, None).data['nb_questions'], 50)  # mélange de la matière
        self.assertEqual(self.demarrer(10, self.creer_lecon('Vide', 0, 3)).status_code, 400)

    def test_proposition_apres_un_quiz(self):
        self.creer_lecon('Verbes 2', 25, 2)
        self.creer_lecon('Verbes 3', 25, 3)
        session = self.demarrer(30).data['id']
        self.repondre(session)
        suite = self.client.get(f'/api/sessions_quiz/{session}/suite/').data
        self.assertEqual((suite['proposition']['mode'], suite['proposition']['lecon_nom'], suite['proposition']['nb_questions']), ('lecon', 'Verbes 2', 25))
        self.assertEqual((suite['meme_lecon']['nouvelles'], suite['restantes_aujourdhui']), (0, 170))

        for lecon in Lecon.objects.exclude(id=self.lecon.id):
            session = self.demarrer(50, lecon).data['id']
            self.repondre(session)
        suite = self.client.get(f'/api/sessions_quiz/{session}/suite/').data
        self.assertEqual((suite['proposition']['mode'], suite['proposition']['nouvelles'], suite['proposition']['nb_questions']), ('mixte', 0, 50))
        self.assertEqual(self.demarrer(50, None).data['nb_questions'], 50)  # tout est connu : les anciennes reviennent

    def test_repasser_le_meme_quiz(self):
        session = self.demarrer(10).data['id']
        ids = {q['id'] for q in self.client.get(f'/api/sessions_quiz/{session}/questions/').data}
        nouvelle = self.client.post(f'/api/sessions_quiz/{session}/reinit/').data
        self.assertEqual({q['id'] for q in self.client.get(f"/api/sessions_quiz/{nouvelle['id']}/questions/").data}, ids)
        self.assertEqual(self.client.get(f'/api/sessions_quiz/{session}/').data['statut'], 'reinitialisee')

    def test_limite_quotidienne(self):
        grande = self.creer_lecon('Verbes 2', 200, 2)
        sessions = [self.demarrer(50, grande).data['id'] for _ in range(5)]
        for session in sessions[:4]:
            self.repondre(session)
        # Le cinquième quiz était déjà ouvert : ses questions sont refusées
        question = self.client.get(f'/api/sessions_quiz/{sessions[4]}/questions/').data[0]['id']
        refus = self.client.post(f'/api/sessions_quiz/{sessions[4]}/submit_answer/', {'question_id': question, 'reponse_texte': 'oui'}, format='json')
        for reponse in (refus, self.demarrer(10), self.client.post(f'/api/sessions_quiz/{sessions[0]}/reinit/')):
            self.assertEqual((reponse.status_code, reponse.data['code']), (429, 'limite_atteinte'))
            self.assertIn('200 questions de quiz', reponse.data['detail'])
        self.assertTrue(self.client.get(f'/api/sessions_quiz/{sessions[0]}/suite/').data['limite_atteinte'])
        self.assertEqual(self.client.get('/api/sessions_quiz/limites/').data['matieres'][0]['restantes'], 0)

        # Les évaluations, une autre matière et le lendemain ont leur propre compteur
        self.creer_lecon('Éval', 20, 1, 'evaluation')
        evaluation = self.client.post('/api/evaluation/matiere/create/', {'matiere_id': self.matiere.id, 'nb_questions': 50}, format='json')
        self.assertEqual((evaluation.status_code, evaluation.data['data']['nb_questions']), (200, 20))
        autre = Matiere.objects.create(nom='Culture Générale', choix_concours='ENA', tour_ena='premier_tour')
        self.assertEqual(self.demarrer(5, self.creer_lecon('Histoire', 5, 1, matiere=autre), matiere=autre.id).status_code, 201)
        SessionQuiz.objects.update(date_debut=timezone.now() - timedelta(days=1))
        self.assertEqual(self.demarrer(10).status_code, 201)

    def test_limite_partielle(self):
        grande = self.creer_lecon('Verbes 2', 200, 2)
        for nombre in (50, 50, 50, 40):
            self.repondre(self.demarrer(nombre, grande).data['id'])
        self.assertEqual(self.demarrer(50, grande).data['nb_questions'], 10)

    def test_evaluation(self):
        self.creer_lecon('Éval', 60, 1, 'evaluation')
        url = '/api/evaluation/matiere/create/'
        creation = {'matiere_id': self.matiere.id, 'nb_questions': 50}
        premiere = self.client.post(url, creation, format='json').data['data']['id']
        deja = set(self.repondre(premiere, juste=lambda n: n >= 10))
        suite = self.client.get(f'/api/sessions_quiz/{premiere}/suite/').data
        self.assertEqual((suite['type_source'], suite['proposition']['nouvelles'], suite['proposition']['nb_questions']), ('evaluation', 10, 50))
        self.assertEqual(self.client.get(f'/api/evaluation/matiere/{self.matiere.id}/questions/count/').data['data']['restantes_aujourdhui'], 150)
        seconde = self.client.post(url, creation, format='json').data['data']['id']
        self.assertEqual(len(set(self.repondre(seconde)) - deja), 10)
        for _ in range(2):
            self.repondre(self.client.post(url, creation, format='json').data['data']['id'])
        refus = self.client.post(url, creation, format='json')
        self.assertEqual((refus.status_code, refus.data['code'], refus.data['success']), (429, 'limite_atteinte', False))

    def test_evaluation_par_lecon(self):
        lecon, autre = self.creer_lecon('Éval 1', 20, 1, 'evaluation'), self.creer_lecon('Éval 2', 30, 2, 'evaluation')
        adresse = f'/api/ena-navigation/arborescence/?matiere_id={self.matiere.id}'
        self.assertEqual([x['nom'] for x in self.client.get(f'{adresse}&type_source=evaluation').data['autres_lecons']], ['Éval 1', 'Éval 2'])
        self.assertEqual([x['nom'] for x in self.client.get(adresse).data['autres_lecons']], ['Verbes 1'])
        self.assertEqual(self.client.get(f'{adresse}&type_source=x').status_code, 400)

        creer = lambda **donnees: self.client.post('/api/evaluation/matiere/create/', {
            'matiere_id': self.matiere.id, 'nb_questions': 50, **donnees}, format='json')
        for invalide in (self.lecon.id, 0x7fffffff, 'x'):  # une leçon de quiz, une leçon inconnue
            self.assertEqual(creer(lecon_id=invalide).status_code, 400)
        session = creer(lecon_id=lecon.id).data['data']['id']
        self.assertEqual(set(Question.objects.filter(id__in=self.repondre(session)).values_list('lecon', flat=True)), {lecon.id})
        suite = self.client.get(f'/api/sessions_quiz/{session}/suite/').data
        self.assertEqual((suite['meme_lecon']['lecon'], suite['proposition']['mode'], suite['proposition']['lecon']), (lecon.id, 'lecon', autre.id))
        # Sans leçon, l'évaluation mélange toute la matière
        session = creer().data['data']['id']
        self.repondre(session)
        self.assertEqual(self.client.get(f'/api/sessions_quiz/{session}/suite/').data['proposition']['mode'], 'evaluation')

    def test_composition_sans_reprise(self):
        plan = Plan.objects.create(code='basique', nom='Basique', prix=2000, duree='1_mois')
        Abonnement.objects.create(utilisateur=self.candidat, plan=plan, statut='actif', date_fin=timezone.now() + timedelta(days=30))
        ConfigurationComposition.objects.update_or_create(
            matiere_combinee='anglais', defaults={'nombre_questions': 20, 'nom_affichage': 'Anglais'})
        for i in range(50):
            QuestionExamen.objects.create(texte=f'Q{i}', matiere_combinee='anglais', type_question='vrai_faux', bonne_reponse='VRAI')
        tirages = []
        for _ in range(3):
            self.client.post('/api/sessions_composition/', {'matiere_combinee': 'anglais'}, format='json')
            tirages.append(set(SessionComposition.objects.latest('id').questions_ids))
        self.assertFalse(tirages[0] & tirages[1])
        self.assertEqual([len(t) for t in tirages], [20] * 3)
        self.assertEqual(len(tirages[2] - tirages[0] - tirages[1]), 10)


class ClassementTest(TestCase):
    """Notes sur 20, dix premiers, puis les voisins du candidat"""

    def setUp(self):
        self.candidats = [Utilisateur.objects.create_user(f'c{i}@test.ci', 'x', nom_complet=f'Candidat {i}') for i in range(1, 16)]

    def composer(self, candidat, points, matiere='anglais', total=20, jours=0, **autres):
        return SessionComposition.objects.create(
            utilisateur=candidat, matiere_combinee=matiere, duree_prevue=45, est_terminee=True, score_final=points,
            nombre_total_questions=total, date_fin=timezone.now() - timedelta(days=jours), **autres)

    def lire(self, candidat, matiere=''):
        client = APIClient()
        client.force_authenticate(candidat)
        return client.get(f'/api/sessions_composition/classement/?matiere={matiere}').data

    def test_premiers_et_voisins(self):
        for i, candidat in enumerate(self.candidats):
            self.composer(candidat, 10 - i * 0.5)
        rangs = lambda donnees, cle: [c['rang'] for c in donnees[cle]]
        for numero, voisins in ((1, []), (9, [11]), (10, [11, 12]), (13, [11, 12, 13, 14, 15]), (15, [13, 14, 15])):
            donnees = self.lire(self.candidats[numero - 1], 'anglais')
            self.assertEqual((rangs(donnees, 'classement'), rangs(donnees, 'autour')), (list(range(1, 11)), voisins))
            self.assertEqual((donnees['user_position'], donnees['total_participants']), (numero, 15))
        self.assertEqual([c['score'] for c in donnees['autour']], [8, 7, 6])
        self.assertEqual([c['is_current_user'] for c in donnees['autour']], [False, False, True])
        absent = self.lire(Utilisateur.objects.create_user('z@test.ci', 'x', nom_complet='Z'), 'anglais')
        self.assertEqual((absent['user_position'], absent['autour']), (None, []))

    def test_toutes_les_epreuves(self):
        a, b, c, d = self.candidats[:4]
        self.composer(a, 10)  # 20 / 20 en anglais seulement : 1 x 20 / 5
        self.composer(b, 11, 'logique_combinee', 40)  # 11 / 20, coefficient 2
        self.composer(b, 5)  # 10 / 20
        self.composer(b, 2)  # moins bonne : ne compte pas
        self.composer(c, 2, jours=1)
        self.composer(d, 2, jours=2)
        self.composer(d, 10, type_session='entrainement')
        toutes = self.lire(a)
        self.assertEqual([(x['utilisateur']['id'], x['score'], x['epreuves']) for x in toutes['classement']],
                         [(b.id, 6.4, 2), (a.id, 4, 1), (d.id, 0.8, 1), (c.id, 0.8, 1)])  # à égalité, le premier à finir
        self.assertEqual([x['utilisateur']['id'] for x in self.lire(a, 'anglais')['classement']], [a.id, b.id, d.id, c.id])
        self.assertNotIn('@', str(toutes))


    def test_derniere_epreuve(self):
        a, b = self.candidats[:2]
        self.composer(a, 13.5, 'culture_aptitude', 40, jours=3)
        self.composer(a, 7, jours=2)
        self.composer(a, 6)  # 12 / 20, moins bien que la précédente
        self.composer(b, 6.5)
        self.composer(a, 10, 'logique_combinee', 40, type_session='entrainement')
        api = APIClient()
        api.force_authenticate(a)
        donnees = api.get('/api/sessions_composition/classement/?derniere=1').data
        self.assertEqual((donnees['derniere']['matiere'], donnees['derniere']['note']), ('anglais', 12))
        self.assertEqual((donnees['user_position'], donnees['total_participants'], donnees['classement'][0]['score']), (1, 2, 14))
        api.force_authenticate(self.candidats[5])
        donnees = api.get('/api/sessions_composition/classement/?derniere=1').data
        self.assertEqual((donnees['derniere'], donnees['user_position'], donnees['total_participants']), (None, None, 2))


class MotDePasseOublieTest(TestCase):
    def setUp(self):
        self.user = Utilisateur.objects.create_user('awa@test.ci', 'ancien-passe', nom_complet='Awa <b>Kone</b>', pin_echecs=5)
        self.api = APIClient()

    def demander(self, email='AWA@test.ci'):
        return self.api.post('/api/auth/password-reset/', {'email': email}, format='json')

    def changer(self, code, passe='Nouveau-passe-7', email='awa@test.ci'):
        return self.api.post('/api/auth/reset-password-confirm/', {'email': email, 'code': code, 'new_password': passe}, format='json')

    def code(self):
        return mail.outbox[-1].subject[:6]

    def vieillir(self, **duree):
        self.user.code_reinitialisation.refresh_from_db()
        demande = self.user.code_reinitialisation
        demande.envoye_le -= timedelta(**duree)
        demande.save()

    def test_parcours_complet(self):
        reponse = self.demander()
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(mail.outbox[0].to, ['awa@test.ci'])
        code = self.code()
        self.assertIn(code, mail.outbox[0].body)
        self.assertNotIn('<b>Kone', mail.outbox[0].alternatives[0][0])
        self.assertNotIn(code, self.user.code_reinitialisation.code)
        faible = self.changer(code, '12345678')
        self.assertEqual((faible.status_code, list(faible.data)), (400, ['new_password']))
        self.assertEqual(self.changer(code).status_code, 200)  # le code a survécu au mot de passe refusé
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('Nouveau-passe-7'))
        self.assertEqual(self.user.pin_echecs, 0)
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(self.changer(code, 'Encore-un-autre-8').status_code, 400)  # une seule fois

    def test_email_inconnu(self):
        self.assertEqual(self.demander('inconnu@test.ci').data, self.demander().data)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(self.demander('pas-un-email').status_code, 400)
        self.assertEqual(self.changer('123456', email='inconnu@test.ci').data, self.changer('abc').data)

    def test_cinq_essais_puis_expiration(self):
        self.demander()
        code = self.code()
        faux = '000000' if code != '000000' else '111111'
        for _ in range(5):
            self.assertEqual(self.changer(faux).status_code, 400)
        self.assertEqual(self.changer(code).status_code, 400)
        self.vieillir(minutes=2)
        self.demander()
        self.vieillir(minutes=31)
        self.assertEqual(self.changer(self.code()).status_code, 400)

    def test_envois_limites(self):
        self.demander()
        self.demander()
        self.assertEqual(len(mail.outbox), 1)  # moins d'une minute
        for _ in range(7):
            self.vieillir(minutes=2)
            self.assertEqual(self.demander().status_code, 200)
        self.vieillir(minutes=2)
        self.assertEqual(self.demander().status_code, 429)
        self.assertEqual(len(mail.outbox), 8)

    def test_messagerie_en_panne(self):
        with patch('prepaconcours.mot_de_passe.send_email', side_effect=OSError), self.assertLogs('prepaconcours.mot_de_passe'):
            self.assertEqual(self.demander().status_code, 503)
        self.assertEqual(self.demander().status_code, 200)
        self.assertEqual(len(mail.outbox), 1)


class NotificationsTest(TestCase):
    """La cloche de l'accueil : messages automatiques et annonces"""

    def setUp(self):
        self.user = Utilisateur.objects.create_user('n@test.ci', 'x', nom_complet='N')
        self.api = APIClient()
        self.api.force_authenticate(self.user)

    def lire(self):
        self.user.refresh_from_db()
        return self.api.get('/api/notifications/').data

    def abonner(self, fin, duree='1_mois'):
        plan = Plan.objects.update_or_create(code='basique', defaults={'nom': 'Plan Basique', 'prix': 2000, 'duree': duree})[0]
        Abonnement.objects.all().delete()
        return Abonnement.objects.create(utilisateur=self.user, plan=plan, statut='actif', date_fin=timezone.now() + fin)

    def titres(self):
        return [n['titre'] for n in self.lire()['notifications']]

    def test_lecture_et_annonces(self):
        admin = APIClient()
        admin.force_authenticate(Utilisateur.objects.create_superuser('a@test.ci', 'x', nom_complet='A'))
        self.assertEqual((self.lire()['non_lues'], self.lire()['non_lues']), (1, 1))  # bienvenue, une seule fois
        self.api.post('/api/notifications/lues/')
        self.assertEqual((self.lire()['non_lues'], self.lire()['notifications'][0]['lue']), (0, True))

        annonce = {'titre': 'Concours ouvert', 'texte': 'Inscriptions en ligne.', 'lien': 'examen'}
        self.assertEqual(self.api.post('/api/admin/notifications/', annonce).status_code, 403)
        self.assertEqual(admin.post('/api/admin/notifications/', {**annonce, 'lien': 'ailleurs'}).status_code, 400)
        cree = admin.post('/api/admin/notifications/', annonce).data
        recue = self.lire()
        self.assertEqual((recue['non_lues'], recue['notifications'][0]['titre'], recue['notifications'][0]['type']), (1, 'Concours ouvert', 'annonce'))
        self.assertEqual(len(admin.get('/api/admin/notifications/').data), 1)  # sans les messages personnels
        # Inscrit après l'annonce
        self.user = Utilisateur.objects.create_user('m@test.ci', 'x', nom_complet='M')
        self.api.force_authenticate(self.user)
        self.assertEqual(len(self.lire()['notifications']), 1)
        self.assertEqual(admin.delete(f"/api/admin/notifications/{cree['id']}/").status_code, 204)

    def test_messages_automatiques(self):
        self.abonner(timedelta(days=20))
        self.assertIn('Plan Basique activé', self.titres())
        self.assertNotIn('Votre abonnement se termine bientôt', self.titres())
        self.abonner(timedelta(days=2))
        self.assertIn('Votre abonnement se termine bientôt', self.titres())
        self.abonner(timedelta(days=-1))
        self.assertIn('Votre abonnement est terminé', self.titres())
        SessionComposition.objects.create(
            utilisateur=self.user, matiere_combinee='anglais', duree_prevue=45, est_terminee=True, score_final=6.5,
            nombre_total_questions=20, date_fin=timezone.now())
        self.assertIn('13 / 20', self.lire()['notifications'][0]['texte'])
        self.assertNotIn("L'évaluation vous est ouverte", self.titres())
        matiere = Matiere.objects.create(nom='Anglais')
        for source, score, titre in (('quiz', 30, "L'évaluation vous est ouverte"), ('evaluation', 80, 'La composition nationale vous est ouverte')):
            session = SessionQuiz.objects.create(utilisateur=self.user, matiere=matiere, choix_concours='ENA', statut='terminee')
            session.questions.add(Question.objects.create(texte=source, matiere=matiere, type_source=source))
            Tentative.objects.create(utilisateur=self.user, session=session, matiere=matiere, choix_concours='ENA', terminee=True, score=score)
            self.assertIn(titre, self.titres())
        self.assertEqual(len(self.titres()), len(set(self.titres())) + 1)  # deux abonnements activés


class GenerationTest(TestCase):
    """Commande generer_questions, import des classeurs produits et suivi dans l'administration"""

    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(Utilisateur.objects.create_superuser('admin@test.ci', 'x', nom_complet='Admin'))

    def generer(self, dossier, date):
        call_command('generer_questions', dossier=f'{dossier}/questions', lecons=f'{dossier}/lecons', jours=1, par_jour=100,
                     examen=40, date=date, stdout=StringIO())

    def test_generation_import_et_suivi(self):
        with TemporaryDirectory() as dossier:
            self.generer(dossier, '2026-12-18')
            with self.assertRaises(CommandError):
                self.generer(dossier, '2026-12-18')
            self.generer(dossier, '2026-12-25')
            for _ in range(2):
                call_command('seed_questions', dossier=f'{dossier}/questions', stdout=StringIO())
                self.assertEqual((Question.objects.count(), QuestionExamen.objects.count()), (2000, 240))
            plan = pd.read_excel(f'{dossier}/lecons/plan_lecons_2026-12-18.xlsx')
        self.assertEqual(plan['nombre_questions'].sum(), 1000)
        rangees = plan[plan['matiere_nom'] == 'Culture Générale']
        self.assertEqual((len(plan) - len(rangees), rangees['nombre_questions'].sum()), (16, 200))
        self.assertFalse(plan[['categorie_nom', 'sous_categorie_nom', 'domaine_nom']].isna().any().any())
        self.assertFalse(Question.objects.filter(lecon__domaine__isnull=True).exists())
        culture = Question.objects.filter(type_source='quiz', matiere__nom='Culture Générale')
        self.assertEqual(culture.count(), 200)

        textes = [cle(t) for modele in (Question, QuestionExamen) for t in modele.objects.values_list('texte', flat=True)]
        self.assertEqual(len(set(textes)), len(textes))
        for question in Question.objects.prefetch_related('choix'):
            choix = choix_ordonnes(question)
            self.assertTrue(bonne_reponse_ena(question, choix), question.texte)
            self.assertEqual(len({cle(c.texte) for c in choix}), len(choix))
        self.assertEqual(set(Question.objects.values_list('date_generation', flat=True)), {date(2026, 12, 18), date(2026, 12, 25)})

        dix_jours = timezone.now() - timedelta(days=10)
        Question.objects.filter(date_generation=date(2026, 12, 18)).update(date_ajout=dix_jours)
        suivi = self.client.get('/api/questions/suivi/?type_source=quiz').data
        self.assertEqual((suivi['total'], suivi['total_cette_semaine'], suivi['en_retard']), (1000, 500, False))
        self.assertEqual(suivi['ajout_precedent'], dix_jours)
        self.assertEqual(suivi['prochain_ajout'], timezone.localdate() + timedelta(days=7))
        self.assertEqual({(m['total'], m['cette_semaine']) for m in suivi['matieres']}, {(200, 100)})
        self.assertEqual(sum(s['total'] for s in suivi['semaines']), 1000)
        Question.objects.update(date_ajout=dix_jours)
        self.assertTrue(self.client.get('/api/questions/suivi/').data['en_retard'])
        self.assertEqual({m['total'] for m in self.client.get('/api/questions-examen/suivi/').data['matieres']}, {80})

        self.verifier_liste_et_suppression()

    def verifier_liste_et_suppression(self):
        url = '/api/questions/?type_source=quiz'
        with self.assertNumQueries(3):
            page = self.client.get(f'{url}&page=2&taille=50').data
        self.assertEqual((page['count'], page['total'], len(page['results'])), (1000, 1000, 50))
        self.assertTrue(page['results'][0]['lecon']['full_path'])
        trouvees = self.client.get(f'{url}&page=1&recherche=Anglais').data
        self.assertEqual(trouvees['total'], 1000)
        self.assertGreaterEqual(trouvees['count'], 200)

        examen = self.client.get('/api/questions-examen/?page=1&matiere_combinee=anglais').data
        self.assertEqual((examen['count'], len(examen['results'])), (80, 10))

        supprimer = '/api/questions/supprimer/?type_source=quiz&recherche=Anglais'
        self.assertEqual(self.client.post(supprimer, {'tout': True, 'attendu': 5}, format='json').status_code, 409)
        self.assertEqual(Question.objects.count(), 2000)
        reponse = self.client.post(supprimer, {'tout': True, 'attendu': trouvees['count']}, format='json')
        self.assertEqual(reponse.data, {'supprimes': trouvees['count']})
        self.assertEqual(Question.objects.filter(type_source='evaluation').count(), 1000)

        candidat = APIClient()
        candidat.force_authenticate(Utilisateur.objects.create_user('x@test.ci', 'x', nom_complet='X'))
        for adresse in ('questions/suivi/', 'questions-examen/suivi/', 'questions-examen/?page=1'):
            self.assertEqual(candidat.get(f'/api/{adresse}').status_code, 403)
        self.assertEqual(candidat.post(supprimer, {'tout': True, 'attendu': 0}, format='json').status_code, 403)


class SuppressionHierarchieTest(TestCase):
    """Bouton « Supprimer tout » de la page Hiérarchie"""

    def test_supprimer_les_categories(self):
        matiere = Matiere.objects.create(nom='Culture Générale', choix_concours='ENA', tour_ena='premier_tour')
        categories = [Categorie.objects.create(nom=nom, matiere=matiere) for nom in ('Afrique', 'Amérique')]
        sous_categorie = SousCategorie.objects.create(nom="Côte d'Ivoire", categorie=categories[0])
        domaine = Domaine.objects.create(nom='Sport', sous_categorie=sous_categorie)
        rangee = Lecon.objects.create(nom='Basket', matiere=matiere, domaine=domaine)
        Question.objects.create(texte='Q', matiere=matiere, lecon=rangee)
        libre = Lecon.objects.create(nom='Capitales', matiere=matiere)
        corps = {'ids': [c.id for c in categories]}

        client = APIClient()
        client.force_authenticate(Utilisateur.objects.create_user('candidat@test.ci', 'x', nom_complet='Candidat'))
        self.assertEqual(client.post('/api/categories/supprimer/', corps, format='json').status_code, 403)
        client.force_authenticate(Utilisateur.objects.create_superuser('admin@test.ci', 'x', nom_complet='Admin'))
        self.assertEqual(client.post('/api/categories/supprimer/', corps, format='json').data, {'supprimes': 2})
        self.assertEqual((Categorie.objects.count(), Domaine.objects.count(), Question.objects.count()), (0, 0, 0))
        self.assertEqual(list(Lecon.objects.all()), [libre])
        self.assertTrue(Matiere.objects.filter(id=matiere.id).exists())


class RangementTest(TestCase):
    """Questions de culture générale importées avant que le générateur ne connaisse la hiérarchie"""

    def test_ranger_les_anciennes_questions(self):
        matiere = Matiere.objects.create(nom='Culture Générale', choix_concours='ENA', tour_ena='premier_tour')
        ancienne = Lecon.objects.create(nom="Capitales d'Afrique 1", matiere=matiere)
        manuelle = Lecon.objects.create(nom='Actualité', matiere=matiere)
        evaluation = Lecon.objects.create(nom="Capitales d'Afrique 1", matiere=matiere, type_lecon='evaluation')
        mali = Question.objects.create(texte='Quelle est la capitale du Mali ?', matiere=matiere, lecon=ancienne, type_source='quiz')
        togo = Question.objects.create(texte='Quelle est la capitale du Togo ?', matiere=matiere, lecon=ancienne, type_source='quiz')
        session = SessionQuiz.objects.create(
            utilisateur=Utilisateur.objects.create_user('c@test.ci', 'x', nom_complet='C'), matiere=matiere, lecon=ancienne, nb_questions=2)

        self.assertEqual([ranger_culture_generale(), ranger_culture_generale()], [2, 0])
        for question, chemin in ((mali, 'Afrique > Mali > Histoire et géographie > Géographie'),
                                 (togo, "Afrique > Toute l'Afrique > Histoire et géographie > Capitales")):
            question.refresh_from_db()
            self.assertEqual(question.lecon.get_full_path(), f'Culture Générale > {chemin}')
        session.refresh_from_db()
        self.assertIsNone(session.lecon)
        self.assertFalse(Lecon.objects.filter(id=ancienne.id).exists())
        self.assertEqual(Lecon.objects.filter(id__in=[manuelle.id, evaluation.id], domaine__isnull=True).count(), 2)

    def test_lecons_des_premiers_classeurs(self):
        matiere = Matiere.objects.create(nom='Culture Générale', choix_concours='ENA', tour_ena='premier_tour')
        lecon = Lecon.objects.create(nom='Évaluation de culture générale', matiere=matiere, type_lecon='evaluation')
        question = Question.objects.create(texte='Q', matiere=matiere, lecon=lecon, type_source='evaluation')
        self.assertEqual([ranger_culture_generale('evaluation'), ranger_culture_generale('evaluation')], [1, 0])
        question.refresh_from_db()
        self.assertEqual(question.lecon.get_full_path(),
                         'Culture Générale > Thèmes généraux > Culture générale > Connaissances générales > Évaluation de culture générale')

    def test_chaque_theme_a_une_thematique(self):
        for _, matiere, themes in MATIERES[1:]:
            for theme, _ in themes:
                self.assertTrue(regrouper(matiere, f'{theme} 1'), f'{matiere} : {theme}')

    def test_regrouper_les_autres_matieres(self):
        verbale = Matiere.objects.create(nom='Aptitude Verbale', choix_concours='ENA', tour_ena='premier_tour')
        synonymes = Lecon.objects.create(nom='Synonymes 1', matiere=verbale)
        manuelle = Lecon.objects.create(nom='Dictée', matiere=verbale)
        evaluation = Lecon.objects.create(nom='Synonymes 1', matiere=verbale, type_lecon='evaluation')
        self.assertEqual([ranger_les_lecons('quiz'), ranger_les_lecons('quiz')], [(0, 1), (0, 0)])
        synonymes.refresh_from_db()
        self.assertEqual(synonymes.get_full_path(), 'Aptitude Verbale > Vocabulaire > Synonymes > Exercices > Synonymes 1')
        self.assertEqual(Lecon.objects.filter(id__in=[manuelle.id, evaluation.id], domaine__isnull=True).count(), 2)

        call_command('ranger_lecons', stdout=StringIO())
        evaluation.refresh_from_db()
        self.assertEqual((evaluation.domaine, evaluation.type_lecon), (synonymes.domaine, 'evaluation'))

    def test_ancien_classeur_d_evaluation(self):
        """Classeur sans hiérarchie, importé avant puis après le rangement : aucune question en double"""
        matiere = Matiere.objects.create(nom='Culture Générale', choix_concours='ENA', tour_ena='premier_tour')
        ancienne = Lecon.objects.create(nom="Capitales d'Afrique 1", matiere=matiere, type_lecon='evaluation')
        Question.objects.create(texte='Quelle est la capitale du Mali ?', matiere=matiere, lecon=ancienne, type_source='evaluation')
        fichier = BytesIO()
        pd.DataFrame([{'texte': f'Quelle est la capitale du {pays} ?', 'type_question': 'texte_court', 'matiere_nom': matiere.nom,
                       'lecon_nom': ancienne.nom, 'reponse_attendue': 'x'} for pays in ('Mali', 'Togo')]).to_excel(fichier, index=False)
        for creees in (1, 0):
            fichier.seek(0)
            self.assertEqual(importer_questions(fichier, 'evaluation')['questions_importees'], creees)
        self.assertEqual(set(Question.objects.values_list('lecon__nom', 'lecon__domaine__sous_categorie__nom', 'lecon__type_lecon')),
                         {('Géographie', 'Mali', 'evaluation'), ('Capitales', "Toute l'Afrique", 'evaluation')})


class ConnexionTest(TestCase):
    INSCRIPTION = {
        'nom_complet': 'Awa Kone', 'email': 'awa@test.ci', 'telephone': '+225 07 12 34 56 78',
        'username': 'Awa.K', 'password': 'Cocody-2026', 'code_pin': '4826',
    }

    def setUp(self):
        self.client = APIClient()

    def inscrire(self, **champs):
        return self.client.post('/api/auth/register/', {**self.INSCRIPTION, **champs}, format='json')

    def connecter(self, identifiant, **secret):
        return self.client.post('/api/auth/login/', {'username': identifiant, **secret}, format='json')

    def test_connexion_par_chaque_identifiant(self):
        self.assertEqual(self.inscrire().status_code, 201)
        user = Utilisateur.objects.get()
        self.assertNotIn('4826', user.code_pin)
        self.assertEqual(user.telephone, '0712345678')
        for identifiant in ('awa.k', 'AWA@test.ci', '0712345678', '07 12 34 56 78', '+2250712345678'):
            for secret in ({'password': 'Cocody-2026'}, {'code_pin': '4826'}):
                reponse = self.connecter(identifiant, **secret)
                self.assertEqual(reponse.status_code, 200, (identifiant, reponse.data))
                self.assertEqual(reponse.data['user']['username'], 'Awa.K')
        self.assertEqual(self.connecter('awa.k', password='4826').status_code, 401)
        self.assertEqual(self.connecter('inconnu', code_pin='4826').status_code, 401)

    def test_inscription_refusee_avec_le_champ_en_cause(self):
        self.inscrire()
        autre = {'email': 'b@test.ci', 'telephone': '0500000001', 'username': 'bob'}
        for champ, valeur in (('email', 'AWA@test.ci'), ('telephone', '0712345678'), ('username', 'awa.k'),
                              ('username', '0500000001'), ('code_pin', '123'), ('code_pin', '1234'),
                              ('code_pin', '0000'), ('code_pin', '٤٨٢٦')):
            reponse = self.inscrire(**{**autre, champ: valeur})
            self.assertEqual(reponse.status_code, 400, (champ, valeur))
            self.assertEqual(list(reponse.data), [champ])

    def test_ancienne_application_sans_pin_ni_nom(self):
        for i in (1, 2):
            reponse = self.client.post('/api/auth/register/', {
                'nom_complet': 'Ancien', 'email': f'a{i}@test.ci', 'telephone': f'050000000{i}',
                'password': 'Cocody-2026'}, format='json')
            self.assertEqual(reponse.status_code, 201, reponse.data)
        self.assertEqual(self.connecter('a1@test.ci', code_pin='4826').status_code, 401)

    def test_pin_bloque_apres_cinq_echecs(self):
        self.inscrire()
        for _ in range(5):
            self.assertEqual(self.connecter('awa.k', code_pin='9137').status_code, 401)
        self.assertEqual(self.connecter('awa.k', code_pin='4826').status_code, 429)
        self.assertEqual(self.connecter('awa.k', password='Cocody-2026').status_code, 200)
        self.assertEqual(self.connecter('awa.k', code_pin='4826').status_code, 200)

    def test_blocage_du_pin_de_plus_en_plus_long(self):
        self.inscrire()
        Utilisateur.objects.update(pin_echecs=9)
        self.connecter('awa.k', code_pin='9137')
        attente = Utilisateur.objects.get().pin_bloque_jusqua - timezone.now()
        self.assertTrue(timedelta(minutes=29) < attente <= timedelta(minutes=30))

    def test_administrateur_sans_pin(self):
        self.inscrire()
        Utilisateur.objects.update(is_admin=True)
        self.assertEqual(self.connecter('awa.k', code_pin='4826').status_code, 401)
        self.assertEqual(self.connecter('awa.k', password='Cocody-2026').status_code, 200)

    def test_telephone_partage_par_d_anciens_comptes(self):
        for i in (1, 2):
            Utilisateur.objects.create_user(f'a{i}@test.ci', '07 00 00 00 00', f'secret-{i}', nom_complet='A')
        self.assertEqual(self.connecter('0700000000', password='secret-2').data['user']['email'], 'a2@test.ci')
        self.assertEqual(self.connecter('0700000000', code_pin='4826').status_code, 401)

    def test_definir_son_pin_apres_coup(self):
        user = Utilisateur.objects.create_user('old@test.ci', '0500000009', 'Cocody-2026', nom_complet='Old')
        envoi = {'password': 'Cocody-2026', 'code_pin': '4826', 'username': 'old'}
        self.assertEqual(self.client.post('/api/auth/code-pin/', envoi, format='json').status_code, 401)
        self.client.force_authenticate(user)
        refus = self.client.post('/api/auth/code-pin/', {**envoi, 'password': 'faux'}, format='json')
        self.assertEqual(list(refus.data), ['password'])
        self.assertEqual(self.client.post('/api/auth/code-pin/', envoi, format='json').status_code, 200)
        self.client.force_authenticate(None)
        self.assertEqual(self.connecter('old', code_pin='4826').status_code, 200)

    def test_pin_jamais_renvoye(self):
        self.inscrire()
        admin = Utilisateur.objects.create_superuser('admin@test.ci', 'x', nom_complet='Admin')
        self.client.force_authenticate(admin)
        self.assertNotContains(self.client.get('/api/utilisateurs/'), 'code_pin')


@override_settings(CINETPAY_API_KEY='sk_test_x', CINETPAY_API_PASSWORD='secret')
class PaiementTest(TestCase):
    def setUp(self):
        cache.clear()
        self.user = Utilisateur.objects.create_user('awa@test.ci', '0712345678', 'x', nom_complet='Awa Kone')
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        self.plan = Plan.objects.create(code='basique', nom='Plan Basique', prix=2000, duree='1_mois')
        self.statut = 'PENDING'
        self.envoye = []
        faux = patch('prepaconcours.cinetpay.requests.request', side_effect=self.repondre)
        faux.start()
        self.addCleanup(faux.stop)

    def repondre(self, methode, url, json=None, headers=None, timeout=None):
        self.envoye.append((methode, url, json))
        if url.endswith('/oauth/login'):
            contenu = {'code': 200, 'access_token': 'jeton', 'expires_in': 300}
        elif methode == 'POST':
            contenu = {'code': 200, 'payment_url': 'https://pay.test/' + 'a' * 300}
        else:
            contenu = {'code': 200, 'status': self.statut}
        return type('Reponse', (), {'status_code': 200, 'json': lambda _: contenu})()

    def initier(self):
        return self.client.post('/api/paiement/initier/', {'plan_id': self.plan.id}, format='json')

    def test_paiement_puis_activation_unique(self):
        reponse = self.initier()
        self.assertEqual(reponse.status_code, 200, reponse.data)
        reference = reponse.data['transaction_id']
        demande = self.envoye[-1][2]
        self.assertEqual((demande['amount'], demande['client_phone_number']), (2000, '+2250712345678'))
        self.assertTrue(self.envoye[-1][1].startswith('https://api.cinetpay.net/'))
        verifier = lambda: self.client.post('/api/paiement/verifier/', {'transaction_id': reference}, format='json').data
        # Un webhook qui se dit payé ne suffit pas : CinetPay répond encore « en attente »
        webhook = lambda: APIClient().post(
            '/api/paiement/webhook/', {'merchant_transaction_id': reference, 'status': 'SUCCESS'}, format='json')
        self.assertEqual(webhook().status_code, 200)
        self.assertEqual(verifier()['statut'], 'pending')
        self.assertFalse(Abonnement.objects.exists())
        self.statut = 'SUCCESS'
        self.assertEqual(webhook().status_code, 200)
        self.assertEqual(verifier()['statut'], 'success')
        self.assertEqual(Abonnement.objects.get().plan, self.plan)

    def test_paiement_refuse(self):
        reference = self.initier().data['transaction_id']
        self.statut = 'FAILED'
        reponse = self.client.post('/api/paiement/verifier/', {'transaction_id': reference}, format='json')
        self.assertEqual(reponse.data['statut'], 'failed')
        self.assertEqual(Transaction.objects.get().statut, 'failed')
        self.assertFalse(Abonnement.objects.exists())

    def test_erreurs_lisibles(self):
        with override_settings(CINETPAY_API_PASSWORD=''):
            self.assertIn('pas encore disponible', self.initier().data['detail'])
        Utilisateur.objects.update(telephone='')
        self.user.refresh_from_db()
        self.assertIn('Paramètres', self.initier().data['detail'])
        self.assertEqual(Transaction.objects.filter(statut='failed').count(), 2)

    def test_adresses_appelees_par_cinetpay(self):
        anonyme = APIClient()
        self.assertEqual(anonyme.get('/api/paiement/webhook/').status_code, 200)
        self.assertEqual(anonyme.post('/api/paiement/webhook/', {'merchant_transaction_id': 'X'}, format='json').status_code, 404)
        self.assertContains(anonyme.get('/api/paiement/retour/?transaction_id=X'), 'Fermez cette page')


class PlansTest(TestCase):
    def setUp(self):
        call_command('init_plans', stdout=StringIO())
        self.admin, self.candidat = APIClient(), APIClient()
        self.admin.force_authenticate(Utilisateur.objects.create_superuser('admin@test.ci', 'x', nom_complet='Admin'))
        self.user = Utilisateur.objects.create_user('awa@test.ci', '0712345678', 'x', nom_complet='Awa Kone')
        self.candidat.force_authenticate(self.user)

    def modifier(self, code_plan, client=None, **champs):
        plan = Plan.objects.get(code=code_plan)
        return (client or self.admin).patch(f'/api/plans/{plan.id}/', champs, format='json')

    def test_plan_gratuit(self):
        plan = Plan.objects.get(code='test')
        self.assertEqual((plan.duree, plan.examens_inclus, plan.support_email), ('7_jours', False, False))

    def test_modification_par_l_admin(self):
        self.assertEqual(self.modifier('basique', prix=3000, nom='Essentiel', code='autre').status_code, 200)
        plan = Plan.objects.get(code='basique')
        self.assertEqual((plan.prix, plan.nom), (3000, 'Essentiel'))
        call_command('init_plans', stdout=StringIO())
        self.assertEqual(Plan.objects.get(code='basique').prix, 3000)
        for prix in (0, 50, 2001, -5, ''):
            self.assertEqual(self.modifier('basique', prix=prix).status_code, 400, prix)
        for intrus, statut in ((self.candidat, 403), (APIClient(), 401)):
            self.assertEqual(self.modifier('basique', intrus, prix=100).status_code, statut)
        self.assertEqual(self.admin.delete(f'/api/plans/{plan.id}/').status_code, 405)

    def test_plan_masque(self):
        self.modifier('annuel', est_actif=False)
        codes = lambda client, url='/api/plans/': [p['code'] for p in client.get(url).data]
        self.assertNotIn('annuel', codes(APIClient()))
        self.assertNotIn('annuel', codes(self.candidat, '/api/plans/?tous=1'))
        self.assertIn('annuel', codes(self.admin, '/api/plans/?tous=1'))
        self.assertEqual(self.modifier('annuel', est_actif=True).status_code, 200)

    def test_examens_reserves_aux_plans_payants(self):
        composer = lambda: self.candidat.post('/api/sessions_composition/', {'matiere_combinee': 'anglais'}, format='json')
        self.assertEqual(composer().status_code, 403)
        for code, statut in (('test', 403), ('basique', 201), ('premium', 201)):
            Abonnement.objects.all().delete()
            Abonnement.objects.create(utilisateur=self.user, plan=Plan.objects.get(code=code), statut='actif',
                                      date_fin=timezone.now() + timedelta(days=7))
            self.assertEqual(composer().status_code, statut, code)
        Abonnement.objects.update(plan=Plan.objects.get(code='test'))
        self.assertEqual(self.candidat.post('/api/examens-nationaux/creer_session_examen/').status_code, 403)
        self.assertIn('plan payant', composer().data['detail'])


class StatistiquesTest(TestCase):
    def setUp(self):
        self.user = Utilisateur.objects.create_user('awa@test.ci', '0712345678', 'x', nom_complet='Awa Kone')
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        self.anglais = Matiere.objects.create(nom='Anglais', choix_concours='ENA', tour_ena='premier_tour')
        self.droit = Matiere.objects.create(nom='Droit', choix_concours='ENA', tour_ena='premier_tour')

    def quiz(self, matiere, score, jours=0, secondes=60):
        """`score` None : quiz commencé, pas terminé"""
        session = SessionQuiz.objects.create(utilisateur=self.user, matiere=matiere)
        Tentative.objects.create(
            utilisateur=self.user, matiere=matiere, session=session, score=score, terminee=score is not None,
            temps_total_en_secondes=secondes, date_test=timezone.now() - timedelta(days=jours))

    def quiz_fp(self, score):
        concours = ConcoursFP.objects.create(nom='FP')
        matiere = MatiereFP.objects.create(concours=concours, nom='Civisme')
        categorie = CategorieFP.objects.create(matiere=matiere, nom='c')
        sous = SousCategorieFP.objects.create(categorie=categorie, nom='s')
        lecon = LeconFP.objects.create(domaine=DomaineFP.objects.create(sous_categorie=sous, nom='d'), nom='l')
        SessionQuizFP.objects.create(utilisateur=self.user, lecon=lecon, statut='terminee', score=score, temps_total_secondes=30)
        SessionQuizFP.objects.create(utilisateur=self.user, lecon=lecon)  # ouvert, aucune réponse

    def stats(self, concours=''):
        reponse = self.client.get(f'/api/user/stats/?concours={concours}')
        self.assertEqual(reponse.status_code, 200)
        return reponse.json()

    def test_sans_quiz(self):
        stats = self.stats()
        self.assertEqual((stats['totalQuizzes'], stats['averageScore'], stats['streak'], stats['matieres']), (0, 0, 0, []))
        self.assertEqual(len(stats['semaines']), 6)

    def test_calculs(self):
        for score, jours in ((40, 3), (60, 2), (85.5, 1)):
            self.quiz(self.anglais, score, jours)
        self.quiz(self.droit, 20, 10)
        self.quiz(self.droit, None, 10)
        SessionQuiz.objects.create(utilisateur=self.user, matiere=self.droit)  # ouvert, aucune réponse
        self.quiz_fp(70)

        ena = self.stats('ENA')
        self.assertEqual((ena['totalQuizzes'], ena['completedQuizzes'], ena['totalTimeSpent']), (5, 4, 240))
        self.assertEqual((ena['averageScore'], ena['bestScore']), (51.4, 85.5))  # des nombres, pas du texte
        self.assertEqual((ena['streak'], ena['bestStreak'], ena['favoriteSubject']), (3, 3, 'Anglais'))
        self.assertEqual(ena['matieres'], [
            {'nom': 'Anglais', 'quiz': 3, 'moyenne': 61.8, 'meilleur': 85.5, 'progression': 45.5},
            {'nom': 'Droit', 'quiz': 1, 'moyenne': 20.0, 'meilleur': 20.0, 'progression': None}])
        self.assertEqual(sum(s['quiz'] for s in ena['semaines']), 4)
        self.assertEqual(ena['recentActivity'][0]['score'], 85.5)

        fp = self.stats('fonction_publique')
        self.assertEqual((fp['totalQuizzes'], fp['averageScore'], fp['favoriteSubject']), (1, 70, 'Civisme'))
        self.assertEqual(self.stats()['completedQuizzes'], 5)

    def test_serie_interrompue(self):
        for jours in (2, 3, 4):
            self.quiz(self.anglais, 50, jours)
        self.assertEqual((self.stats()['streak'], self.stats()['bestStreak']), (0, 3))
