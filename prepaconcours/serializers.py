from rest_framework import serializers
from .models import (
    Cycle, Matiere, Utilisateur, Question, Choix,
    Tentative, ReponseTentative, Certificat, ImportExcel, SessionQuiz,
    Lecon, ContenuPedagogique, SessionZoomLive,
    Evaluation, ExamenNational, SessionExamen, ParticipationExamen,
    QuestionExamen, SessionComposition, ReponseComposition,
    Plan, Abonnement, Transaction, QuotaUtilisation,
    Categorie, SousCategorie, Domaine,
    # Fonction Publique
    ConcoursFP, MatiereFP, CategorieFP, SousCategorieFP, DomaineFP, LeconFP, QuestionFP,
    SessionQuizFP, ReponseFP,
    # Cours Fonction Publique (PDF/Video)
    MatiereCoursFP, LeconCoursFP
)

class CycleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cycle
        fields = '__all__'

class MatiereSerializer(serializers.ModelSerializer):
    nb_lecons = serializers.SerializerMethodField()
    
    class Meta:
        model = Matiere
        fields = ['id', 'nom', 'cycle', 'choix_concours', 'tour_ena', 'matiere_examen_national', 'nb_lecons']
    
    def get_nb_lecons(self, obj):
        """Compte le nombre de leçons/contenus actifs pour cette matière selon le tour ENA"""
        from .models import ContenuPedagogique, Lecon, SessionZoomLive
        
        if obj.choix_concours == 'ENA':
            if obj.tour_ena == 'premier_tour':
                # Pour le premier tour : compter les leçons (catégories)
                return Lecon.objects.filter(matiere=obj, active=True).count()
            elif obj.tour_ena == 'second_tour':
                # Pour le second tour : compter les contenus pédagogiques
                return ContenuPedagogique.objects.filter(matiere=obj, active=True).count()
            elif obj.tour_ena == 'oral':
                # Pour l'oral : compter les sessions Zoom
                return SessionZoomLive.objects.filter(matiere=obj, active=True).count()
        
        # Pour les autres concours, compter les contenus pédagogiques par défaut
        return ContenuPedagogique.objects.filter(matiere=obj, active=True).count()


# === Serializers pour la hiérarchie Catégorie > SousCategorie > Domaine ===

class CategorieSerializer(serializers.ModelSerializer):
    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    nb_sous_categories = serializers.SerializerMethodField()
    
    class Meta:
        model = Categorie
        fields = ['id', 'nom', 'matiere', 'matiere_nom', 'description', 'icone', 'couleur', 
                  'ordre', 'active', 'date_creation', 'nb_sous_categories']
    
    def get_nb_sous_categories(self, obj):
        return obj.sous_categories.filter(active=True).count()


class SousCategorieSerializer(serializers.ModelSerializer):
    categorie_nom = serializers.CharField(source='categorie.nom', read_only=True)
    matiere_nom = serializers.CharField(source='categorie.matiere.nom', read_only=True)
    nb_domaines = serializers.SerializerMethodField()
    
    class Meta:
        model = SousCategorie
        fields = ['id', 'nom', 'categorie', 'categorie_nom', 'matiere_nom', 'description', 
                  'icone', 'couleur', 'ordre', 'active', 'date_creation', 'nb_domaines']
    
    def get_nb_domaines(self, obj):
        return obj.domaines.filter(active=True).count()


class DomaineSerializer(serializers.ModelSerializer):
    sous_categorie_nom = serializers.CharField(source='sous_categorie.nom', read_only=True, allow_null=True)
    matiere_nom = serializers.SerializerMethodField()
    nb_lecons = serializers.SerializerMethodField()
    
    class Meta:
        model = Domaine
        fields = ['id', 'nom', 'sous_categorie', 'sous_categorie_nom', 'matiere', 'matiere_nom',
                  'description', 'icone', 'couleur', 'ordre', 'active', 'date_creation', 'nb_lecons']
    
    def get_matiere_nom(self, obj):
        matiere = obj.get_matiere()
        return matiere.nom if matiere else None
    
    def get_nb_lecons(self, obj):
        return obj.lecons.filter(active=True).count()


class LeconSerializer(serializers.ModelSerializer):
    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    domaine_nom = serializers.CharField(source='domaine.nom', read_only=True, allow_null=True)
    full_path = serializers.SerializerMethodField()
    nb_questions_disponibles = serializers.SerializerMethodField()
    
    class Meta:
        model = Lecon
        fields = ['id', 'nom', 'matiere', 'matiere_nom', 'domaine', 'domaine_nom', 'full_path',
                  'description', 'type_lecon', 'ordre', 'active', 'date_creation', 'nb_questions_disponibles']
        # L'unicité est vérifiée dans validate : le contrôle automatique rendrait le domaine obligatoire
        validators = []
        extra_kwargs = {'domaine': {'required': False}}

    def validate(self, attrs):
        cle = {champ: attrs.get(champ, getattr(self.instance, champ, None))
               for champ in ('nom', 'matiere', 'type_lecon', 'domaine')}
        cle['type_lecon'] = cle['type_lecon'] or 'quiz'
        autres = Lecon.objects.filter(**cle)
        if self.instance:
            autres = autres.exclude(pk=self.instance.pk)
        if autres.exists():
            raise serializers.ValidationError('Cette leçon existe déjà dans cette matière et ce domaine.')
        return attrs

    def get_full_path(self, obj):
        """Retourne le chemin complet de la hiérarchie"""
        return obj.get_full_path()
    
    def get_nb_questions_disponibles(self, obj):
        """Calcule le nombre de questions disponibles pour cette leçon"""
        count = Question.objects.filter(lecon=obj).count()
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"[LECON SERIALIZER] Leçon '{obj.nom}' (id={obj.id}, matiere_id={obj.matiere_id}) -> {count} questions")
        return count

class ContenuPedagogiqueSerializer(serializers.ModelSerializer):
    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    cycle_nom = serializers.CharField(source='matiere.cycle.nom', read_only=True)
    cycle = serializers.SerializerMethodField()
    
    class Meta:
        model = ContenuPedagogique
        fields = '__all__'
    
    def get_cycle(self, obj):
        if obj.matiere and obj.matiere.cycle:
            return {
                'id': obj.matiere.cycle.id,
                'nom': obj.matiere.cycle.nom
            }
        return None
    
    def create(self, validated_data):
        # Forcer active=True à la création
        validated_data['active'] = True
        return super().create(validated_data)

class SessionZoomLiveSerializer(serializers.ModelSerializer):
    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    
    class Meta:
        model = SessionZoomLive
        fields = '__all__'

# === Serializers pour les questions d'examen national ===

class QuestionExamenSerializer(serializers.ModelSerializer):
    choix_list = serializers.SerializerMethodField()
    matiere_combinee_display = serializers.CharField(source='get_matiere_combinee_display', read_only=True)
    type_question_display = serializers.CharField(source='get_type_question_display', read_only=True)
    
    class Meta:
        model = QuestionExamen
        fields = '__all__'
        read_only_fields = ('code_question', 'nombre_utilisations', 'date_creation', 'date_modification')
    
    def get_choix_list(self, obj):
        """Retourne la liste des choix formatés"""
        return obj.get_choix_list()
    
    def validate(self, data):
        """Validation personnalisée selon le type de question"""
        type_question = data.get('type_question')
        
        if type_question in ['choix_unique', 'choix_multiple']:
            if not (data.get('choix_a') and data.get('choix_b')):
                raise serializers.ValidationError("Les choix A et B sont obligatoires pour les QCM")
            if not data.get('bonne_reponse'):
                raise serializers.ValidationError("La bonne réponse est obligatoire pour les QCM")
        
        elif type_question == 'vrai_faux':
            if data.get('bonne_reponse') not in ['VRAI', 'FAUX']:
                raise serializers.ValidationError("La bonne réponse doit être 'VRAI' ou 'FAUX'")
        
        elif type_question in ['texte_court', 'texte_long']:
            if not data.get('reponse_attendue'):
                raise serializers.ValidationError("La réponse attendue est obligatoire pour les questions texte")
        
        return data

class QuestionExamenDetailSerializer(QuestionExamenSerializer):
    """Serializer détaillé incluant les statistiques d'utilisation"""
    
    class Meta(QuestionExamenSerializer.Meta):
        fields = '__all__'

class QuestionExamenPublicSerializer(serializers.ModelSerializer):
    """Serializer public pour les questions d'examen (sans les bonnes réponses)"""
    choix = serializers.SerializerMethodField()
    matiere_combinee_display = serializers.CharField(source='get_matiere_combinee_display', read_only=True)
    type_question_display = serializers.CharField(source='get_type_question_display', read_only=True)
    
    class Meta:
        model = QuestionExamen
        fields = [
            'id', 'code_question', 'texte', 'type_question', 'type_question_display',
            'matiere_combinee', 'matiere_combinee_display', 'choix_a', 'choix_b', 
            'choix_c', 'choix_d', 'choix_e', 'choix', 'temps_limite_secondes',
            'difficulte', 'image_base64'
        ]
    
    def get_choix(self, obj):
        """Retourne la liste des choix sans indiquer la bonne réponse"""
        return obj.get_choix_list()

# === Serializers pour le système d'examens ENA ===

class EvaluationSerializer(serializers.ModelSerializer):
    utilisateur_nom = serializers.CharField(source='utilisateur.nom_complet', read_only=True)
    
    class Meta:
        model = Evaluation
        fields = '__all__'
        read_only_fields = ('utilisateur', 'date_creation')

class ExamenNationalSerializer(serializers.ModelSerializer):
    utilisateur_nom = serializers.CharField(source='utilisateur.nom_complet', read_only=True)
    total_questions = serializers.SerializerMethodField()
    questions_details = serializers.SerializerMethodField()
    repartition_temps = serializers.SerializerMethodField()
    temps_restant_total = serializers.SerializerMethodField()
    temps_ecoule_total = serializers.SerializerMethodField()
    
    class Meta:
        model = ExamenNational
        fields = '__all__'
        read_only_fields = ('utilisateur', 'date_creation', 'rang_national')
    
    def get_total_questions(self, obj):
        """Retourne le nombre total de questions dans l'examen"""
        return obj.questions.count()
    
    def get_questions_details(self, obj):
        """Retourne les détails des questions pour l'examen"""
        if self.context.get('include_questions', False):
            from .serializers import QuestionSerializer
            return QuestionSerializer(obj.questions.all(), many=True).data
        return None
    
    def get_repartition_temps(self, obj):
        """Retourne la répartition du temps par matière"""
        return obj.get_repartition_temps()
    
    def get_temps_restant_total(self, obj):
        """Retourne le temps restant total en minutes"""
        return round(obj.get_temps_restant_total() / 60, 1)
    
    def get_temps_ecoule_total(self, obj):
        """Retourne si le temps total est écoulé"""
        return obj.is_temps_total_ecoule()

class SessionExamenSerializer(serializers.ModelSerializer):
    participants_count = serializers.SerializerMethodField()
    
    class Meta:
        model = SessionExamen
        fields = '__all__'
    
    def get_participants_count(self, obj):
        """Retourne le nombre de participants à la session"""
        return obj.participants.count()

class ParticipationExamenSerializer(serializers.ModelSerializer):
    utilisateur_nom = serializers.CharField(source='utilisateur.nom_complet', read_only=True)
    session_titre = serializers.CharField(source='session.titre', read_only=True)
    
    class Meta:
        model = ParticipationExamen
        fields = '__all__'

class ClassementExamenSerializer(serializers.ModelSerializer):
    """Serializer pour le classement des examens nationaux"""
    utilisateur_nom = serializers.CharField(source='utilisateur.nom_complet', read_only=True)
    position = serializers.SerializerMethodField()
    
    class Meta:
        model = ExamenNational
        fields = ['id', 'utilisateur_nom', 'score', 'temps_total_en_secondes', 
                 'date_examen', 'rang_national', 'position']
    
    def get_position(self, obj):
        """Retourne la position dans le classement"""
        return obj.rang_national

class UtilisateurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Utilisateur
        exclude = ['password', 'code_pin', 'pin_echecs', 'pin_bloque_jusqua']

class QuestionChoixSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choix
        fields = ['id', 'texte', 'est_correct', 'explication']
        read_only_fields = ['id']

class QuestionDetailSerializer(serializers.ModelSerializer):
    choix = QuestionChoixSerializer(many=True, read_only=True)
    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    
    class Meta:
        model = Question
        fields = [
            'id', 'matiere', 'matiere_nom', 'texte', 'image_base64', 'type_question', 
            'reponse_attendue', 'explication', 'correction_mode',
            'temps_limite', 'date_ajout', 'choix'
        ]
        read_only_fields = ['date_ajout']

class ChoixPublicSerializer(serializers.ModelSerializer):
    """Choix sans indiquer s'il est correct"""
    class Meta:
        model = Choix
        fields = ['id', 'texte']

class QuestionPassageSerializer(QuestionDetailSerializer):
    """Question envoyée pendant un quiz : ni bonne réponse, ni explication"""
    choix = ChoixPublicSerializer(many=True, read_only=True)

    class Meta(QuestionDetailSerializer.Meta):
        fields = [f for f in QuestionDetailSerializer.Meta.fields
                  if f not in ('reponse_attendue', 'explication', 'correction_mode')]

class MatiereNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Matiere
        fields = ['id', 'nom', 'cycle', 'choix_concours']

class QuestionSerializer(serializers.ModelSerializer):
    """Serializer pour la lecture des questions avec détails des relations"""
    matiere = MatiereSerializer(read_only=True)
    lecon = LeconSerializer(read_only=True)
    
    class Meta:
        model = Question
        fields = '__all__'
        extra_kwargs = {
            'choix_concours': {'required': False}
        }

class QuestionCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer pour la création/modification des questions avec IDs"""
    matiere = serializers.PrimaryKeyRelatedField(queryset=Matiere.objects.all())
    lecon = serializers.PrimaryKeyRelatedField(queryset=Lecon.objects.all(), required=False, allow_null=True)
    choix = serializers.ListField(child=serializers.DictField(), required=False, write_only=True)
    
    class Meta:
        model = Question
        fields = ['id', 'texte', 'image_base64', 'matiere', 'lecon', 'type_question', 'explication', 
                  'reponse_attendue', 'correction_mode', 'date_ajout', 'temps_limite', 
                  'choix_concours', 'choix']
        extra_kwargs = {
            'choix_concours': {'required': False},
            'date_ajout': {'required': False},
            'temps_limite': {'required': False},
            'correction_mode': {'required': False},
            'image_base64': {'required': False}
        }
        
    def validate(self, data):
        """Validation personnalisée pour les questions ENA"""
        matiere = data.get('matiere')
        lecon = data.get('lecon')
        
        # Si une leçon est spécifiée, vérifier qu'elle appartient à la matière
        if lecon and matiere and lecon.matiere != matiere:
            raise serializers.ValidationError({
                'lecon': f'La leçon "{lecon.nom}" n\'appartient pas à la matière "{matiere.nom}"'
            })
            
        return data
    
    def create(self, validated_data):
        """Créer une question avec ses choix"""
        choix_data = validated_data.pop('choix', [])
        question = Question.objects.create(**validated_data)
        
        # Créer les choix associés
        for choix_item in choix_data:
            Choix.objects.create(
                question=question,
                texte=choix_item.get('texte', ''),
                est_correct=choix_item.get('est_correct', False),
                explication=choix_item.get('explication', '')
            )
        
        return question
    
    def update(self, instance, validated_data):
        """Mettre à jour une question et ses choix"""
        choix_data = validated_data.pop('choix', None)
        
        # Mettre à jour les champs de la question
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Si des choix sont fournis, les mettre à jour
        if choix_data is not None:
            # Supprimer les anciens choix
            instance.choix.all().delete()
            
            # Créer les nouveaux choix
            for choix_item in choix_data:
                Choix.objects.create(
                    question=instance,
                    texte=choix_item.get('texte', ''),
                    est_correct=choix_item.get('est_correct', False),
                    explication=choix_item.get('explication', '')
                )
        
        return instance

class QuestionListeSerializer(serializers.ModelSerializer):
    """Ligne des tableaux de l'administration : sans les comptages de MatiereSerializer et LeconSerializer"""
    matiere = serializers.SerializerMethodField()
    lecon = serializers.SerializerMethodField()
    choix = serializers.SerializerMethodField()  # repris par le formulaire de modification

    class Meta:
        model = Question
        fields = '__all__'

    def get_choix(self, obj):
        return [{'id': c.id, 'texte': c.texte, 'est_correct': c.est_correct} for c in sorted(obj.choix.all(), key=lambda c: c.id)]

    def get_matiere(self, obj):
        return {'id': obj.matiere.id, 'nom': obj.matiere.nom, 'choix_concours': obj.matiere.choix_concours, 'tour_ena': obj.matiere.tour_ena}

    def get_lecon(self, obj):
        lecon = obj.lecon
        return lecon and {'id': lecon.id, 'nom': lecon.nom, 'matiere': lecon.matiere_id, 'type_lecon': lecon.type_lecon, 'domaine': lecon.domaine_id, 'full_path': lecon.get_full_path()}


class ChoixSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choix
        fields = '__all__'

class TentativeSerializer(serializers.ModelSerializer):
    session = serializers.PrimaryKeyRelatedField(queryset=SessionQuiz.objects.all(), required=False, allow_null=True)
    utilisateur = serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model = Tentative
        fields = '__all__'
        # Calculés par le serveur à la fin du quiz
        read_only_fields = ('score', 'terminee')
        extra_kwargs = {
            'cycle': {'required': False, 'allow_null': True},
            'choix_concours': {'required': False}
        }

class SessionQuizSerializer(serializers.ModelSerializer):
    utilisateur = serializers.PrimaryKeyRelatedField(read_only=True)
    cycle = serializers.PrimaryKeyRelatedField(queryset=Cycle.objects.all(), required=False, allow_null=True)
    matiere = serializers.PrimaryKeyRelatedField(queryset=Matiere.objects.all(), required=True)
    # Remplacement du champ niveau par lecon
    lecon = serializers.PrimaryKeyRelatedField(queryset=Lecon.objects.all(), required=False, allow_null=True)
    nb_questions = serializers.IntegerField(required=True, min_value=1)
    choix_concours = serializers.ChoiceField(choices=SessionQuiz.CHOIX_CONCOURS, required=False)
    # Champs calculés pour les résultats
    bonnes_reponses = serializers.SerializerMethodField()
    total_questions = serializers.SerializerMethodField()
    temps_total = serializers.SerializerMethodField()

    class Meta:
        model = SessionQuiz
        fields = '__all__'
        # Calculés ou choisis par le serveur
        read_only_fields = ('score', 'statut', 'date_fin', 'questions')
    
    def get_bonnes_reponses(self, obj):
        """Calcule le nombre de bonnes réponses depuis ReponseTentative"""
        from .models import Tentative, ReponseTentative
        tentative = Tentative.objects.filter(session=obj).first()
        if tentative:
            return ReponseTentative.objects.filter(tentative=tentative, est_correct=True).count()
        return 0
    
    def get_total_questions(self, obj):
        """Retourne le nombre total de questions de la session"""
        return obj.nb_questions or obj.questions.count()
    
    def get_temps_total(self, obj):
        """Calcule le temps total depuis ReponseTentative"""
        from .models import Tentative, ReponseTentative
        tentative = Tentative.objects.filter(session=obj).first()
        if tentative:
            return sum(r.temps_question_en_secondes or 0 for r in ReponseTentative.objects.filter(tentative=tentative))
        return 0

    def validate(self, data):
        # Vérifie que les champs essentiels sont bien présents
        choix_concours = data.get('choix_concours', 'ENA')
        
        # Pour ENA, vérifier qu'au moins une matière est spécifiée
        if choix_concours == 'ENA':
            if not data.get('matiere'):
                raise serializers.ValidationError({'matiere': 'Ce champ est obligatoire pour ENA.'})
        
        # Vérifier le nombre de questions
        if not data.get('nb_questions') or data['nb_questions'] < 1:
            raise serializers.ValidationError({'nb_questions': 'Veuillez indiquer un nombre de questions valide.'})
        
        return data

class ReponseTentativeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReponseTentative
        fields = '__all__'
        read_only_fields = ('est_correct',)

class CertificatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Certificat
        fields = '__all__'

class ImportExcelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImportExcel
        fields = '__all__'

# --- Serializers pour inscription et reset password ---
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

Utilisateur = get_user_model()

from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import translation
from .identification import comptes_du_telephone, erreur_code_pin, erreur_nom_utilisateur, normaliser_telephone

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    email = serializers.EmailField(max_length=150)
    # Facultatifs pour les versions de l'application déjà installées
    username = serializers.CharField(required=False, allow_blank=True)
    code_pin = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = Utilisateur
        fields = ('nom_complet', 'email', 'telephone', 'username', 'password', 'code_pin', 'auth_provider')

    def validate_password(self, valeur):
        with translation.override('fr'):
            try:
                validate_password(valeur)
            except DjangoValidationError as erreur:
                raise serializers.ValidationError([str(m) for m in erreur.messages])
        return valeur

    def validate_email(self, valeur):
        if Utilisateur.objects.filter(email__iexact=valeur).exists():
            raise serializers.ValidationError('Un compte existe déjà avec cet email.')
        return valeur

    def validate_telephone(self, valeur):
        if not valeur:
            return None
        if len(normaliser_telephone(valeur)) < 8:
            raise serializers.ValidationError('Numéro de téléphone invalide.')
        if comptes_du_telephone(valeur):
            raise serializers.ValidationError('Un compte existe déjà avec ce numéro.')
        return normaliser_telephone(valeur)

    def validate_username(self, valeur):
        if valeur and (erreur := erreur_nom_utilisateur(valeur)):
            raise serializers.ValidationError(erreur)
        return valeur or None

    def validate_code_pin(self, valeur):
        if valeur and (erreur := erreur_code_pin(valeur)):
            raise serializers.ValidationError(erreur)
        return valeur

    def create(self, validated_data):
        pin = validated_data.pop('code_pin', '')
        if pin:
            validated_data['code_pin'] = make_password(pin)
        return Utilisateur.objects.create_user(**validated_data)

class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()

class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])

class RequestIPResetSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    telephone = serializers.CharField(required=False)
    def validate(self, attrs):
        if not attrs.get('email') and not attrs.get('telephone'):
            raise serializers.ValidationError('Veuillez fournir un email ou un téléphone.')
        return attrs

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = 'email'

    def to_internal_value(self, data):
        # Permet d'accepter 'username' dans la requête, mais le mappe sur 'email' pour SimpleJWT
        if 'username' in data and 'email' not in data:
            data = data.copy()
            data['email'] = data['username']
        return super().to_internal_value(data)

    def validate(self, attrs):
        # Récupère l'identifiant (email ou téléphone) depuis 'email' (après mapping) ou 'username'
        identifier = attrs.get('email') or attrs.get('username')
        password = attrs.get('password')

        if not identifier or not password:
            raise serializers.ValidationError('Veuillez fournir un identifiant et un mot de passe.')

        Utilisateur = get_user_model()
        user = None

        # Essayer de trouver l'utilisateur par email
        try:
            user = Utilisateur.objects.get(email=identifier)
        except Utilisateur.DoesNotExist:
            # Sinon chercher par téléphone
            try:
                user = Utilisateur.objects.get(telephone=identifier)
            except Utilisateur.DoesNotExist:
                raise serializers.ValidationError('Aucun utilisateur trouvé avec cet identifiant.')

        # Debug: log password verification
        print(f'DEBUG: Attempting login for user: {user.email}')
        print(f'DEBUG: Password check result: {user.check_password(password)}')
        print(f'DEBUG: User is_active: {user.is_active}')
        
        # Vérifier le mot de passe
        if not user.check_password(password):
            print(f'DEBUG: Password verification failed for user {user.email}')
            raise serializers.ValidationError('Mot de passe incorrect.')

        if not user.is_active:
            raise serializers.ValidationError('Ce compte est désactivé. Veuillez contacter un administrateur.')

        # Appeler le parent avec email et password (SimpleJWT attend 'email' comme username_field)
        data = super().validate({'email': user.email, 'password': password})
        return data

    @classmethod
    def get_token(cls, user):
        return super().get_token(user)

# --- Serializers pour le système d'examens ENA ---

class EvaluationSerializer(serializers.ModelSerializer):
    """Serializer pour les évaluations ENA"""
    utilisateur = serializers.PrimaryKeyRelatedField(read_only=True)
    utilisateur_nom = serializers.CharField(source='utilisateur.nom_complet', read_only=True)
    
    class Meta:
        model = Evaluation
        fields = '__all__'
        read_only_fields = ('utilisateur', 'date_creation')

class ExamenNationalSerializer(serializers.ModelSerializer):
    """Serializer pour les examens nationaux ENA"""
    utilisateur = serializers.PrimaryKeyRelatedField(read_only=True)
    utilisateur_nom = serializers.CharField(source='utilisateur.nom_complet', read_only=True)
    
    class Meta:
        model = ExamenNational
        fields = '__all__'
        read_only_fields = ('utilisateur', 'rang_national', 'date_creation')

class ClassementExamenSerializer(serializers.ModelSerializer):
    """Serializer pour le classement des examens nationaux"""
    utilisateur_nom = serializers.CharField(source='utilisateur.nom_complet', read_only=True)
    utilisateur_email = serializers.CharField(source='utilisateur.email', read_only=True)
    
    class Meta:
        model = ExamenNational
        fields = ('id', 'utilisateur_nom', 'utilisateur_email', 'score', 'temps_total_en_secondes', 
                 'rang_national', 'date_examen')
        read_only_fields = '__all__'

class SessionExamenSerializer(serializers.ModelSerializer):
    """Serializer pour les sessions d'examen national"""
    nombre_participants = serializers.SerializerMethodField()
    
    class Meta:
        model = SessionExamen
        fields = '__all__'
        read_only_fields = ('date_creation',)
    
    def get_nombre_participants(self, obj):
        return obj.participants.count()

class ParticipationExamenSerializer(serializers.ModelSerializer):
    """Serializer pour les participations aux examens"""
    utilisateur_nom = serializers.CharField(source='utilisateur.nom_complet', read_only=True)
    session_titre = serializers.CharField(source='session_examen.titre', read_only=True)
    
    class Meta:
        model = ParticipationExamen
        fields = '__all__'
        read_only_fields = ('date_inscription',)

# === Serializers pour les compositions nationales ===

class SessionCompositionSerializer(serializers.ModelSerializer):
    """Serializer pour les sessions de composition"""
    utilisateur = serializers.PrimaryKeyRelatedField(read_only=True)
    utilisateur_nom = serializers.CharField(source='utilisateur.nom_complet', read_only=True)
    matiere_combinee_display = serializers.CharField(source='get_matiere_combinee_display', read_only=True)
    nombre_questions = serializers.SerializerMethodField()

    class Meta:
        model = SessionComposition
        fields = ['id', 'matiere_combinee', 'type_session', 'date_creation', 'date_debut', 'date_fin', 'duree_prevue', 'score_final', 'nombre_bonnes_reponses', 'nombre_total_questions', 'nombre_questions', 'utilisateur', 'utilisateur_nom', 'matiere_combinee_display']
        read_only_fields = ('utilisateur', 'date_creation', 'date_debut', 'date_fin', 'score_final', 'nombre_bonnes_reponses', 'nombre_total_questions', 'duree_prevue')

    def get_nombre_questions(self, obj):
        """Nombre de questions tirées au sort, connu avant de commencer"""
        return len(obj.questions_ids)

class ReponseCompositionSerializer(serializers.ModelSerializer):
    """Serializer pour les réponses de composition"""
    question_texte = serializers.CharField(source='question_examen.texte_question', read_only=True)
    
    class Meta:
        model = ReponseComposition
        fields = '__all__'
        read_only_fields = ('date_reponse', 'est_correcte')


class ConfigurationCompositionSerializer(serializers.ModelSerializer):
    """Serializer pour les configurations des 3 feuilles de composition"""
    matiere_combinee_display = serializers.CharField(source='get_matiere_combinee_display', read_only=True)
    
    class Meta:
        from .models import ConfigurationComposition
        model = ConfigurationComposition
        fields = [
            'id', 'matiere_combinee', 'matiere_combinee_display',
            'titre_principal', 'sous_titre_1', 'sous_titre_2',
            'nom_affichage', 'duree_minutes', 'nombre_questions',
            'instruction_principale',
            'bareme_bonne_reponse', 'bareme_mauvaise_reponse', 'bareme_absence_reponse',
            'couleur_primaire', 'couleur_secondaire',
            'message_intro', 'bouton_commencer', 'bouton_terminer',
            'pied_de_page', 'est_actif',
            'date_creation', 'date_modification'
        ]
        read_only_fields = ('date_creation', 'date_modification')


# === Serializers pour les abonnements ===

class PlanSerializer(serializers.ModelSerializer):
    """Serializer pour les plans d'abonnement"""
    duree_display = serializers.CharField(source='get_duree_display', read_only=True)
    examens_inclus = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Plan
        read_only_fields = ['code']  # utilisé par l'application et le serveur
        extra_kwargs = {
            'questions_par_jour': {'min_value': 0},
            'examens_blancs_par_mois': {'min_value': 0},
        }
        fields = [
            'id', 'code', 'nom', 'description', 'prix', 'duree', 'duree_display',
            'questions_par_jour', 'examens_blancs_par_mois', 'examens_inclus',
            'acces_ena', 'acces_fonction_publique', 'acces_tous_concours',
            'mode_classique', 'mode_chronometre',
            'statistiques_basiques', 'statistiques_avancees',
            'corrections_detaillees', 'support_email', 'support_prioritaire', 'support_vip',
            'export_pdf', 'acces_second_tour_ena', 'preparation_orale',
            'est_actif', 'est_populaire', 'ordre_affichage'
        ]

    def validate_prix(self, prix):
        if prix == 0:
            # Seul l'essai est limité à une activation par candidat
            if self.instance and self.instance.code != 'test':
                raise serializers.ValidationError('Seul le plan Test peut être gratuit.')
        elif prix < 100 or prix % 5:
            raise serializers.ValidationError('CinetPay demande un montant de 100 FCFA minimum, multiple de 5.')
        return prix


class AbonnementSerializer(serializers.ModelSerializer):
    """Serializer pour les abonnements utilisateur"""
    plan = PlanSerializer(read_only=True)
    plan_id = serializers.PrimaryKeyRelatedField(
        queryset=Plan.objects.filter(est_actif=True),
        source='plan',
        write_only=True
    )
    utilisateur_nom = serializers.CharField(source='utilisateur.nom_complet', read_only=True)
    est_actif = serializers.SerializerMethodField()
    jours_restants = serializers.SerializerMethodField()
    
    class Meta:
        model = Abonnement
        fields = [
            'id', 'utilisateur', 'utilisateur_nom', 'plan', 'plan_id',
            'date_debut', 'date_fin', 'statut', 'transaction_id',
            'est_actif', 'jours_restants'
        ]
        read_only_fields = ('utilisateur', 'date_debut', 'transaction_id')
    
    def get_est_actif(self, obj):
        return obj.est_actif()
    
    def get_jours_restants(self, obj):
        return obj.jours_restants()


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer pour les transactions de paiement"""
    plan = PlanSerializer(read_only=True)
    plan_id = serializers.PrimaryKeyRelatedField(
        queryset=Plan.objects.filter(est_actif=True),
        source='plan',
        write_only=True
    )
    utilisateur_nom = serializers.CharField(source='utilisateur.nom_complet', read_only=True)
    utilisateur_email = serializers.CharField(source='utilisateur.email', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'utilisateur', 'utilisateur_nom', 'utilisateur_email', 'plan', 'plan_id',
            'transaction_id', 'cinetpay_transaction_id', 'payment_url',
            'montant', 'devise', 'statut', 'statut_display',
            'methode_paiement', 'telephone',
            'date_creation', 'date_paiement'
        ]
        read_only_fields = (
            'utilisateur', 'transaction_id', 'cinetpay_transaction_id',
            'payment_url', 'montant', 'devise', 'statut', 'date_creation', 'date_paiement'
        )


class InitierPaiementSerializer(serializers.Serializer):
    """Serializer pour initier un paiement CinetPay"""
    plan_id = serializers.IntegerField(required=True)
    telephone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    
    def validate_plan_id(self, value):
        try:
            plan = Plan.objects.get(id=value, est_actif=True)
        except Plan.DoesNotExist:
            raise serializers.ValidationError("Plan invalide ou inactif")
        return value


class QuotaUtilisationSerializer(serializers.ModelSerializer):
    """Serializer pour les quotas d'utilisation"""
    
    class Meta:
        model = QuotaUtilisation
        fields = ['id', 'date', 'questions_utilisees', 'examens_blancs_utilises']
        read_only_fields = ('date',)


class StatutAbonnementSerializer(serializers.Serializer):
    """Serializer pour le statut d'abonnement de l'utilisateur"""
    a_abonnement_actif = serializers.BooleanField()
    abonnement = AbonnementSerializer(allow_null=True)
    peut_poser_question = serializers.BooleanField()
    message_quota = serializers.CharField()
    questions_utilisees_aujourdhui = serializers.IntegerField()
    questions_restantes_aujourdhui = serializers.IntegerField(allow_null=True)


# ============================================================================
# FONCTION PUBLIQUE - Serializers
# ============================================================================

class QuestionFPSerializer(serializers.ModelSerializer):
    """Serializer pour les questions Fonction Publique"""
    lecon_nom = serializers.CharField(source='lecon.nom', read_only=True)
    full_path = serializers.SerializerMethodField()
    
    class Meta:
        model = QuestionFP
        fields = [
            'id', 'lecon', 'lecon_nom', 'texte', 'type_question', 'difficulte',
            'choix_a', 'choix_b', 'choix_c', 'choix_d',
            'bonne_reponse', 'reponse_attendue', 'explication', 'image_base64',
            'points', 'temps_limite_secondes', 'ordre', 'active',
            'date_creation', 'full_path'
        ]
        read_only_fields = ('date_creation', 'date_modification')
    
    def get_full_path(self, obj):
        return obj.get_full_path()


class QuestionFPPassageSerializer(QuestionFPSerializer):
    """Question envoyée au candidat : ni bonne réponse, ni explication"""

    class Meta(QuestionFPSerializer.Meta):
        fields = [f for f in QuestionFPSerializer.Meta.fields
                  if f not in ('bonne_reponse', 'reponse_attendue', 'explication')]


class LeconFPSerializer(serializers.ModelSerializer):
    """Serializer pour les leçons Fonction Publique"""
    domaine_nom = serializers.CharField(source='domaine.nom', read_only=True)
    nb_questions = serializers.SerializerMethodField()
    full_path = serializers.SerializerMethodField()
    
    class Meta:
        model = LeconFP
        fields = [
            'id', 'domaine', 'domaine_nom', 'nom', 'description', 'contenu',
            'icone', 'couleur', 'ordre', 'active', 'date_creation',
            'nb_questions', 'full_path'
        ]
    
    def get_nb_questions(self, obj):
        return obj.questions_fp.filter(active=True).count()
    
    def get_full_path(self, obj):
        return obj.get_full_path()


class LeconFPDetailSerializer(LeconFPSerializer):
    """Serializer détaillé avec les questions"""
    questions = QuestionFPSerializer(source='questions_fp', many=True, read_only=True)
    
    class Meta(LeconFPSerializer.Meta):
        fields = LeconFPSerializer.Meta.fields + ['questions']


class LeconFPPublicSerializer(LeconFPSerializer):
    """Leçon et ses questions, sans les réponses"""
    questions = QuestionFPPassageSerializer(source='questions_fp', many=True, read_only=True)

    class Meta(LeconFPSerializer.Meta):
        fields = LeconFPSerializer.Meta.fields + ['questions']


class DomaineFPSerializer(serializers.ModelSerializer):
    """Serializer pour les domaines Fonction Publique"""
    sous_categorie_nom = serializers.CharField(source='sous_categorie.nom', read_only=True)
    nb_lecons = serializers.SerializerMethodField()
    
    class Meta:
        model = DomaineFP
        fields = [
            'id', 'sous_categorie', 'sous_categorie_nom', 'nom', 'description',
            'icone', 'couleur', 'ordre', 'active', 'date_creation', 'nb_lecons'
        ]
    
    def get_nb_lecons(self, obj):
        return obj.lecons_fp.filter(active=True).count()


class DomaineFPDetailSerializer(DomaineFPSerializer):
    """Serializer détaillé avec les leçons"""
    lecons = LeconFPSerializer(source='lecons_fp', many=True, read_only=True)
    
    class Meta(DomaineFPSerializer.Meta):
        fields = DomaineFPSerializer.Meta.fields + ['lecons']


class SousCategorieFPSerializer(serializers.ModelSerializer):
    """Serializer pour les sous-catégories Fonction Publique"""
    categorie_nom = serializers.CharField(source='categorie.nom', read_only=True)
    nb_domaines = serializers.SerializerMethodField()
    
    class Meta:
        model = SousCategorieFP
        fields = [
            'id', 'categorie', 'categorie_nom', 'nom', 'description',
            'icone', 'couleur', 'ordre', 'active', 'date_creation', 'nb_domaines'
        ]
    
    def get_nb_domaines(self, obj):
        return obj.domaines_fp.filter(active=True).count()


class SousCategorieFPDetailSerializer(SousCategorieFPSerializer):
    """Serializer détaillé avec les domaines"""
    domaines = DomaineFPSerializer(source='domaines_fp', many=True, read_only=True)
    
    class Meta(SousCategorieFPSerializer.Meta):
        fields = SousCategorieFPSerializer.Meta.fields + ['domaines']


class CategorieFPSerializer(serializers.ModelSerializer):
    """Serializer pour les catégories Fonction Publique"""
    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    nb_sous_categories = serializers.SerializerMethodField()
    
    class Meta:
        model = CategorieFP
        fields = [
            'id', 'matiere', 'matiere_nom', 'nom', 'description',
            'icone', 'couleur', 'ordre', 'active', 'date_creation', 'nb_sous_categories'
        ]
    
    def get_nb_sous_categories(self, obj):
        return obj.sous_categories_fp.filter(active=True).count()


class CategorieFPDetailSerializer(CategorieFPSerializer):
    """Serializer détaillé avec les sous-catégories"""
    sous_categories = SousCategorieFPSerializer(source='sous_categories_fp', many=True, read_only=True)
    
    class Meta(CategorieFPSerializer.Meta):
        fields = CategorieFPSerializer.Meta.fields + ['sous_categories']


class MatiereFPSerializer(serializers.ModelSerializer):
    """Serializer pour les matières Fonction Publique"""
    concours_nom = serializers.CharField(source='concours.nom', read_only=True)
    nb_categories = serializers.SerializerMethodField()
    nb_questions = serializers.SerializerMethodField()
    
    class Meta:
        model = MatiereFP
        fields = [
            'id', 'concours', 'concours_nom', 'nom', 'code', 'description',
            'icone', 'couleur', 'coefficient', 'duree_epreuve_minutes',
            'ordre', 'active', 'date_creation', 'nb_categories', 'nb_questions'
        ]
    
    def get_nb_categories(self, obj):
        return obj.categories_fp.filter(active=True).count()
    
    def get_nb_questions(self, obj):
        return QuestionFP.objects.filter(
            lecon__domaine__sous_categorie__categorie__matiere=obj,
            active=True
        ).count()


class MatiereFPDetailSerializer(MatiereFPSerializer):
    """Serializer détaillé avec les catégories"""
    categories = CategorieFPSerializer(source='categories_fp', many=True, read_only=True)
    
    class Meta(MatiereFPSerializer.Meta):
        fields = MatiereFPSerializer.Meta.fields + ['categories']


class ConcoursFPSerializer(serializers.ModelSerializer):
    """Serializer pour les concours Fonction Publique"""
    nb_matieres = serializers.SerializerMethodField()
    nb_questions = serializers.SerializerMethodField()
    stats = serializers.SerializerMethodField()
    
    class Meta:
        model = ConcoursFP
        fields = [
            'id', 'nom', 'code', 'description', 'icone', 'couleur',
            'ordre', 'active', 'date_creation', 'nb_matieres', 'nb_questions', 'stats'
        ]
    
    def get_nb_matieres(self, obj):
        return obj.matieres_fp.filter(active=True).count()
    
    def get_nb_questions(self, obj):
        return QuestionFP.objects.filter(
            lecon__domaine__sous_categorie__categorie__matiere__concours=obj,
            active=True
        ).count()
    
    def get_stats(self, obj):
        return obj.get_stats()


class ConcoursFPDetailSerializer(ConcoursFPSerializer):
    """Serializer détaillé avec les matières"""
    matieres = MatiereFPSerializer(source='matieres_fp', many=True, read_only=True)
    
    class Meta(ConcoursFPSerializer.Meta):
        fields = ConcoursFPSerializer.Meta.fields + ['matieres']


# Session et Réponses FP
class ReponseFPSerializer(serializers.ModelSerializer):
    """Serializer pour les réponses FP"""
    question_texte = serializers.CharField(source='question.texte', read_only=True)
    
    class Meta:
        model = ReponseFP
        fields = [
            'id', 'session', 'question', 'question_texte',
            'reponse_donnee', 'est_correcte', 'temps_reponse', 'date_reponse'
        ]


class SessionQuizFPSerializer(serializers.ModelSerializer):
    """Serializer pour les sessions de quiz FP"""
    utilisateur_nom = serializers.CharField(source='utilisateur.nom_complet', read_only=True)
    lecon_nom = serializers.CharField(source='lecon.nom', read_only=True)
    
    class Meta:
        model = SessionQuizFP
        fields = [
            'id', 'utilisateur', 'utilisateur_nom', 'lecon', 'lecon_nom',
            'date_debut', 'date_fin', 'statut',
            'score', 'nombre_bonnes_reponses', 'nombre_total_questions', 'temps_total_secondes'
        ]


class SessionQuizFPDetailSerializer(SessionQuizFPSerializer):
    """Serializer détaillé avec les réponses"""
    reponses = ReponseFPSerializer(source='reponses_fp', many=True, read_only=True)
    
    class Meta(SessionQuizFPSerializer.Meta):
        fields = SessionQuizFPSerializer.Meta.fields + ['reponses']


# ==================== COURS FONCTION PUBLIQUE (PDF/VIDEO) ====================

class LeconCoursFPSerializer(serializers.ModelSerializer):
    """Serializer pour les leçons de cours FP"""
    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    has_pdf = serializers.SerializerMethodField()
    has_video = serializers.SerializerMethodField()
    
    class Meta:
        model = LeconCoursFP
        fields = [
            'id', 'matiere', 'matiere_nom', 'titre', 'description',
            'pdf_url', 'video_url', 'video_embed_url', 
            'duree_video_minutes', 'icone', 'ordre', 'active', 'gratuit',
            'date_creation', 'date_modification', 'has_pdf', 'has_video'
        ]
    
    def get_has_pdf(self, obj):
        return obj.has_pdf()
    
    def get_has_video(self, obj):
        return obj.has_video()


class MatiereCoursFPSerializer(serializers.ModelSerializer):
    """Serializer pour les matières de cours FP"""
    nb_lecons = serializers.SerializerMethodField()
    
    class Meta:
        model = MatiereCoursFP
        fields = [
            'id', 'nom', 'description', 'icone', 'couleur',
            'ordre', 'active', 'date_creation', 'nb_lecons'
        ]
    
    def get_nb_lecons(self, obj):
        return obj.get_nb_lecons()


class MatiereCoursFPDetailSerializer(MatiereCoursFPSerializer):
    """Serializer détaillé avec les leçons"""
    lecons = LeconCoursFPSerializer(source='lecons_cours_fp', many=True, read_only=True)
    
    class Meta(MatiereCoursFPSerializer.Meta):
        fields = MatiereCoursFPSerializer.Meta.fields + ['lecons']

