from django.core.management.base import BaseCommand
from prepaconcours.models import Plan


class Command(BaseCommand):
    help = "Crée les plans d'abonnement manquants, sans toucher à ceux réglés dans l'administration"

    def add_arguments(self, parser):
        parser.add_argument('--reinitialiser', action='store_true',
                            help="Remet aussi les plans existants à leurs valeurs d'origine (prix compris)")

    def handle(self, *args, **options):
        plans_data = [
            {
                'code': 'test',
                'nom': 'Plan Test Gratuit',
                'description': 'Essayez gratuitement les quiz ENA et Fonction Publique pendant 7 jours. Examens blancs et support réservés aux plans payants.',
                'prix': 0,
                'duree': '7_jours',
                'questions_par_jour': 200,  # Même quota que basique
                'examens_blancs_par_mois': 0,  # Pour le plan test, 0 = aucun (et non illimité)
                'acces_ena': True,  # Accès ENA
                'acces_fonction_publique': True,  # Accès FP comme basique
                'acces_tous_concours': False,  # Pas tous concours
                'mode_classique': True,  # Mode classique
                'mode_chronometre': True,  # Mode chronomètre comme basique
                'statistiques_basiques': True,  # Statistiques basiques comme basique
                'statistiques_avancees': False,  # Pas de statistiques avancées
                'corrections_detaillees': False,  # Pas de corrections détaillées
                'support_email': False,  # Support réservé aux plans payants
                'support_prioritaire': False,
                'support_vip': False,
                'export_pdf': False,
                'acces_second_tour_ena': False,
                'preparation_orale': False,
                'est_actif': True,
                'est_populaire': False,
                'ordre_affichage': 1,
            },
            {
                'code': 'basique',
                'nom': 'Plan Basique',
                'description': 'Accès aux quiz ENA et Fonction Publique avec statistiques de base',
                'prix': 2000,
                'duree': '1_mois',
                'questions_par_jour': 200,
                'examens_blancs_par_mois': 2,
                'acces_ena': True,
                'acces_fonction_publique': True,
                'acces_tous_concours': False,
                'mode_classique': True,
                'mode_chronometre': True,
                'statistiques_basiques': True,
                'statistiques_avancees': False,
                'corrections_detaillees': False,
                'support_email': True,
                'support_prioritaire': False,
                'support_vip': False,
                'export_pdf': False,
                'acces_second_tour_ena': False,
                'preparation_orale': False,
                'est_actif': True,
                'est_populaire': False,
                'ordre_affichage': 2,
            },
            {
                'code': 'premium',
                'nom': 'Plan Premium',
                'description': 'Accès illimité à tous les concours, contenus second tour ENA et préparation orale',
                'prix': 5000,
                'duree': '1_mois',
                'questions_par_jour': 0,  # Illimité
                'examens_blancs_par_mois': 0,  # Illimité
                'acces_ena': True,
                'acces_fonction_publique': True,
                'acces_tous_concours': True,
                'mode_classique': True,
                'mode_chronometre': True,
                'statistiques_basiques': True,
                'statistiques_avancees': True,
                'corrections_detaillees': True,
                'support_email': True,
                'support_prioritaire': True,
                'support_vip': False,
                'export_pdf': False,
                'acces_second_tour_ena': True,
                'preparation_orale': True,
                'est_actif': True,
                'est_populaire': True,  # Badge "Populaire"
                'ordre_affichage': 3,
            },
            {
                'code': 'annuel',
                'nom': 'Plan Annuel',
                'description': 'Meilleure valeur ! Accès illimité pendant 1 an avec contenus second tour ENA, préparation orale et toutes les fonctionnalités VIP',
                'prix': 50000,
                'duree': '12_mois',
                'questions_par_jour': 0,  # Illimité
                'examens_blancs_par_mois': 0,  # Illimité
                'acces_ena': True,
                'acces_fonction_publique': True,
                'acces_tous_concours': True,
                'mode_classique': True,
                'mode_chronometre': True,
                'statistiques_basiques': True,
                'statistiques_avancees': True,
                'corrections_detaillees': True,
                'support_email': True,
                'support_prioritaire': True,
                'support_vip': True,
                'export_pdf': True,
                'acces_second_tour_ena': True,
                'preparation_orale': True,
                'est_actif': True,
                'est_populaire': False,
                'ordre_affichage': 4,
            },
        ]

        created_count = 0
        updated_count = 0

        for plan_data in plans_data:
            enregistrer = Plan.objects.update_or_create if options['reinitialiser'] else Plan.objects.get_or_create
            plan, created = enregistrer(code=plan_data['code'], defaults=plan_data)
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'[OK] Plan cree: {plan.nom}'))
            elif options['reinitialiser']:
                updated_count += 1
                self.stdout.write(self.style.WARNING(f'[MAJ] Plan mis a jour: {plan.nom}'))

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS(f'Termine ! {created_count} plans crees, {updated_count} plans mis a jour.'))
        self.stdout.write('')
        self.stdout.write('Recapitulatif des plans:')
        for plan in Plan.objects.all().order_by('ordre_affichage'):
            questions = 'Illimite' if plan.questions_par_jour == 0 else f'{plan.questions_par_jour}/jour'
            self.stdout.write(f'   - {plan.nom}: {plan.prix} FCFA ({plan.get_duree_display()}) - {questions}')
