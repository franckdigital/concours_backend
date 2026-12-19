from datetime import timedelta

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.utils import timezone

# --- Cycle ---
class Cycle(models.Model):
    nom = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nom

# --- Matiere ---
CHOIX_CONCOURS = [
    ('ENA', 'ENA'),
    ('fonction_publique', 'Fonction Publique'),
    ('examen_national', 'Examen National'),
]

# Tours pour ENA
TOURS_ENA = [
    ('premier_tour', 'Premier Tour'),
    ('second_tour', 'Second Tour'),
    ('oral', 'Oral'),
]

# Matières combinées pour l'examen national
MATIERES_EXAMEN_NATIONAL = [
    ('culture_aptitude', 'Culture générale + Aptitude verbale'),
    ('logique_combinee', 'Logique + Raisonnement'),
    ('anglais', 'Anglais'),
]

class Matiere(models.Model):
    nom = models.CharField(max_length=100)
    # Le cycle n'est utilisé que pour le second tour et la fonction publique
    cycle = models.ForeignKey(Cycle, null=True, blank=True, on_delete=models.CASCADE, related_name='matieres', 
                             help_text="Cycle (uniquement pour second_tour et fonction_publique)")
    choix_concours = models.CharField(max_length=20, choices=CHOIX_CONCOURS, default='ENA')
    # Nouveau champ pour les tours ENA
    tour_ena = models.CharField(max_length=20, choices=TOURS_ENA, null=True, blank=True, help_text="Tour ENA (uniquement pour choix_concours='ENA')")
    # Nouveau champ pour les matières d'examen national
    matiere_examen_national = models.CharField(max_length=20, choices=MATIERES_EXAMEN_NATIONAL, null=True, blank=True, help_text="Matière combinée pour l'examen national")

    class Meta:
        # Pour le premier tour, pas besoin de cycle dans l'unicité
        unique_together = ('nom', 'cycle', 'choix_concours', 'tour_ena')
    
    def clean(self):
        from django.core.exceptions import ValidationError
        # Validation : le cycle est obligatoire seulement pour second_tour ENA.
        # Au premier tour et à l'oral il est facultatif : sans cycle, la matière est commune à tous.
        # Pour Fonction Publique, le cycle n'est pas requis
        if self.choix_concours == 'ENA' and self.tour_ena == 'second_tour' and not self.cycle:
            raise ValidationError("Le cycle est obligatoire pour le second tour ENA")
        # Pour l'examen national, la matière combinée est obligatoire
        if self.choix_concours == 'examen_national' and not self.matiere_examen_national:
            raise ValidationError("La matière combinée est obligatoire pour l'examen national")
        # Pour l'examen national, pas de cycle ni de tour ENA
        if self.choix_concours == 'examen_national' and (self.cycle or self.tour_ena):
            raise ValidationError("Le cycle et le tour ENA ne doivent pas être définis pour l'examen national")

    def __str__(self):
        if self.choix_concours == 'ENA' and self.tour_ena:
            if self.tour_ena == 'premier_tour':
                return f"{self.nom} - {self.get_tour_ena_display()}"
            elif self.cycle:
                return f"{self.nom} - {self.get_tour_ena_display()} ({self.cycle.nom})"
            else:
                return f"{self.nom} - {self.get_tour_ena_display()}"
        return f"{self.nom} ({self.cycle.nom if self.cycle else 'Sans cycle'})"

# --- Catégorie (niveau 1 de la hiérarchie après Matière) ---
class Categorie(models.Model):
    """
    Catégorie de contenu (ex: Afrique, Europe, Asie pour Culture générale)
    Hiérarchie: Matière > Catégorie > SousCategorie > Domaine > Leçon > Questions
    """
    nom = models.CharField(max_length=200, help_text="Nom de la catégorie (ex: Afrique, Europe)")
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='categories',
                               help_text="Matière parente")
    description = models.TextField(null=True, blank=True, help_text="Description de la catégorie")
    icone = models.CharField(max_length=50, null=True, blank=True, help_text="Nom de l'icône (Ionicons)")
    couleur = models.CharField(max_length=7, default='#667eea', help_text="Code couleur hex")
    
    ordre = models.PositiveIntegerField(default=0, help_text="Ordre d'affichage")
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['ordre', 'nom']
        unique_together = ('nom', 'matiere')
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
    
    def __str__(self):
        return f"{self.nom} ({self.matiere.nom})"


# --- Sous-Catégorie (niveau 2 de la hiérarchie) ---
class SousCategorie(models.Model):
    """
    Sous-catégorie de contenu (ex: Côte d'Ivoire, Sénégal pour Afrique)
    Hiérarchie: Matière > Catégorie > SousCategorie > Domaine > Leçon > Questions
    """
    nom = models.CharField(max_length=200, help_text="Nom de la sous-catégorie (ex: Côte d'Ivoire)")
    categorie = models.ForeignKey(Categorie, on_delete=models.CASCADE, related_name='sous_categories',
                                  help_text="Catégorie parente")
    description = models.TextField(null=True, blank=True, help_text="Description de la sous-catégorie")
    icone = models.CharField(max_length=50, null=True, blank=True, help_text="Nom de l'icône (Ionicons)")
    couleur = models.CharField(max_length=7, default='#764ba2', help_text="Code couleur hex")
    
    ordre = models.PositiveIntegerField(default=0, help_text="Ordre d'affichage")
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['ordre', 'nom']
        unique_together = ('nom', 'categorie')
        verbose_name = "Sous-catégorie"
        verbose_name_plural = "Sous-catégories"
    
    def __str__(self):
        return f"{self.nom} ({self.categorie.nom})"


# --- Domaine (niveau 3 de la hiérarchie) ---
class Domaine(models.Model):
    """
    Domaine de contenu (ex: Sport, Politique, Économie)
    Hiérarchie: Matière > Catégorie > SousCategorie > Domaine > Leçon > Questions
    """
    nom = models.CharField(max_length=200, help_text="Nom du domaine (ex: Sport, Politique)")
    sous_categorie = models.ForeignKey(SousCategorie, on_delete=models.CASCADE, related_name='domaines',
                                       null=True, blank=True, help_text="Sous-catégorie parente (optionnel)")
    # Lien direct avec la matière si pas de hiérarchie complète
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='domaines',
                               null=True, blank=True, help_text="Matière directe (si pas de catégorie/sous-catégorie)")
    description = models.TextField(null=True, blank=True, help_text="Description du domaine")
    icone = models.CharField(max_length=50, null=True, blank=True, help_text="Nom de l'icône (Ionicons)")
    couleur = models.CharField(max_length=7, default='#00b894', help_text="Code couleur hex")
    
    ordre = models.PositiveIntegerField(default=0, help_text="Ordre d'affichage")
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(default=timezone.now)
    
    def clean(self):
        from django.core.exceptions import ValidationError
        # Doit avoir soit une sous_categorie, soit une matiere directe
        if not self.sous_categorie and not self.matiere:
            raise ValidationError("Un domaine doit être lié à une sous-catégorie ou directement à une matière")
    
    class Meta:
        ordering = ['ordre', 'nom']
        verbose_name = "Domaine"
        verbose_name_plural = "Domaines"
    
    def __str__(self):
        if self.sous_categorie:
            return f"{self.nom} ({self.sous_categorie.nom})"
        return f"{self.nom} ({self.matiere.nom if self.matiere else 'Sans parent'})"
    
    def get_matiere(self):
        """Retourne la matière associée (directement ou via la hiérarchie)"""
        if self.matiere:
            return self.matiere
        if self.sous_categorie:
            return self.sous_categorie.categorie.matiere
        return None


# --- Leçon (catégories de leçons pour quiz et évaluations ENA) ---
TYPE_LECON_CHOICES = [
    ('quiz', 'Quiz ENA'),
    ('evaluation', 'Évaluation ENA'),
]

class Lecon(models.Model):
    """
    Représente une leçon pour les quiz ou évaluations ENA (ex: Basket, Football pour Sport)
    Hiérarchie: Matière > Catégorie > SousCategorie > Domaine > Leçon > Questions
    """
    
    nom = models.CharField(max_length=200, help_text="Nom de la leçon (ex: Basket, Football)")
    # Lien avec le domaine (optionnel)
    domaine = models.ForeignKey(Domaine, on_delete=models.CASCADE, related_name='lecons',
                                null=True, blank=True, help_text="Domaine parent (optionnel)")
    # Lien direct avec la matière pour compatibilité
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='lecons', 
                               help_text="Matière ENA (premier tour)")
    description = models.TextField(null=True, blank=True, help_text="Description de la leçon")
    type_lecon = models.CharField(max_length=20, choices=TYPE_LECON_CHOICES, default='quiz',
                                  help_text="Type de leçon: quiz ou évaluation")
    
    ordre = models.PositiveIntegerField(default=0, help_text="Ordre d'affichage dans la matière")
    active = models.BooleanField(default=True, help_text="Automatiquement activé à la création")
    date_creation = models.DateTimeField(default=timezone.now)
    
    def clean(self):
        from django.core.exceptions import ValidationError
        # Validation : les leçons ne peuvent être créées que pour les matières du premier tour ENA
        if self.matiere.choix_concours != 'ENA' or self.matiere.tour_ena != 'premier_tour':
            raise ValidationError("Les leçons ne peuvent être créées que pour les matières du premier tour ENA")
    
    class Meta:
        ordering = ['ordre', 'nom']
        # Le domaine en fait partie : « Sport » peut exister pour chaque pays
        unique_together = ('nom', 'matiere', 'type_lecon', 'domaine')
        verbose_name = "Leçon"
        verbose_name_plural = "Leçons"
    
    def __str__(self):
        type_display = "Quiz" if self.type_lecon == 'quiz' else "Éval"
        if self.domaine:
            return f"{self.nom} ({self.domaine.nom}) - {type_display}"
        return f"{self.nom} ({self.matiere.nom}) - {type_display}"
    
    def get_full_path(self):
        """Retourne le chemin complet de la hiérarchie"""
        parts = [self.matiere.nom]
        if self.domaine:
            if self.domaine.sous_categorie:
                parts.append(self.domaine.sous_categorie.categorie.nom)
                parts.append(self.domaine.sous_categorie.nom)
            parts.append(self.domaine.nom)
        parts.append(self.nom)
        return " > ".join(parts)

# --- Contenu Pédagogique (pour second tour ENA uniquement) ---
class ContenuPedagogique(models.Model):
    """Contenus PDF et vidéo pour le second tour ENA uniquement"""
    
    TYPE_CONTENU = [
        ('pdf', 'PDF'),
        ('video', 'Vidéo'),
    ]
    
    titre = models.CharField(max_length=200, help_text="Titre du contenu pédagogique")
    # Relation uniquement avec les matières du second tour ENA (qui ont un cycle)
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='contenus_pedagogiques',
                               help_text="Matière du second tour ENA (avec cycle)")
    type_contenu = models.CharField(max_length=10, choices=TYPE_CONTENU)
    description = models.TextField(null=True, blank=True)
    
    # Champs spécifiques selon le type
    fichier_pdf = models.FileField(upload_to='contenus/pdf/', null=True, blank=True, help_text="Fichier PDF")
    url_video = models.URLField(null=True, blank=True, help_text="URL de la vidéo")
    youtube_video_id = models.CharField(max_length=50, null=True, blank=True, help_text="ID de la vidéo YouTube (ex: dQw4w9WgXcQ)")
    duree_minutes = models.PositiveIntegerField(null=True, blank=True, help_text="Durée en minutes (pour vidéos)")
    
    ordre = models.PositiveIntegerField(default=0, help_text="Ordre d'affichage")
    active = models.BooleanField(default=True, help_text="Automatiquement activé à la création")
    date_creation = models.DateTimeField(default=timezone.now)
    
    def clean(self):
        from django.core.exceptions import ValidationError
        # Validation : les contenus pédagogiques ne peuvent être créés que pour les matières du second tour ENA
        if self.matiere.choix_concours != 'ENA' or self.matiere.tour_ena != 'second_tour':
            raise ValidationError("Les contenus pédagogiques ne peuvent être créés que pour les matières du second tour ENA")
        if not self.matiere.cycle:
            raise ValidationError("La matière doit avoir un cycle pour le second tour ENA")
    
    class Meta:
        ordering = ['ordre', 'titre']
        verbose_name = "Contenu Pédagogique (Second Tour)"
        verbose_name_plural = "Contenus Pédagogiques (Second Tour)"
    
    def __str__(self):
        return f"{self.titre} ({self.get_type_contenu_display()}) - {self.matiere.nom}"

# --- Session Zoom Live (pour oral ENA uniquement) ---
class SessionZoomLive(models.Model):
    """Sessions Zoom live pour l'oral ENA uniquement"""
    
    STATUT_CHOICES = [
        ('programmee', 'Programmée'),
        ('en_cours', 'En cours'),
        ('terminee', 'Terminée'),
        ('annulee', 'Annulée'),
    ]
    
    titre = models.CharField(max_length=200, help_text="Titre de la session")
    # Relation uniquement avec les matières de l'oral ENA (sans cycle)
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='sessions_zoom',
                               help_text="Matière de l'oral ENA (sans cycle)")
    description = models.TextField(null=True, blank=True)
    
    # Informations Zoom
    url_zoom = models.URLField(help_text="Lien Zoom pour rejoindre la session")
    meeting_id = models.CharField(max_length=50, null=True, blank=True, help_text="ID de la réunion Zoom")
    mot_de_passe = models.CharField(max_length=50, null=True, blank=True, help_text="Mot de passe Zoom")
    
    # Planning
    date_session = models.DateTimeField(help_text="Date et heure de la session")
    duree_minutes = models.PositiveIntegerField(default=60, help_text="Durée prévue en minutes")
    
    # Gestion
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='programmee')
    nombre_participants_max = models.PositiveIntegerField(default=50, help_text="Nombre maximum de participants")
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(default=timezone.now)
    
    def clean(self):
        from django.core.exceptions import ValidationError
        # Validation : les sessions Zoom ne peuvent être créées que pour les matières de l'oral ENA
        if self.matiere.choix_concours != 'ENA' or self.matiere.tour_ena != 'oral':
            raise ValidationError("Les sessions Zoom ne peuvent être créées que pour les matières de l'oral ENA")
    
    class Meta:
        ordering = ['date_session']
        verbose_name = "Session Zoom Live (Oral)"
        verbose_name_plural = "Sessions Zoom Live (Oral)"
    
    def __str__(self):
        return f"{self.titre} - {self.date_session.strftime('%d/%m/%Y %H:%M')} ({self.matiere.nom})"


# --- Custom User Manager ---
class UtilisateurManager(BaseUserManager):
    def create_user(self, email=None, telephone=None, password=None, **extra_fields):
        if not email and not telephone:
            raise ValueError('Un email ou un téléphone est requis')
        email = self.normalize_email(email) if email else None
        user = self.model(email=email, telephone=telephone, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_admin', True)
        extra_fields.setdefault('is_superuser', True)
        # Remove is_staff if present - it's a property derived from is_admin
        extra_fields.pop('is_staff', None)
        return self.create_user(email, password=password, **extra_fields)


# --- Utilisateur ---
class Utilisateur(AbstractBaseUser, PermissionsMixin):
    # Champs correspondant à la structure existante dans la DB
    nom_complet = models.CharField(max_length=150)
    email = models.EmailField(max_length=150, unique=True, default='')
    telephone = models.CharField(max_length=20, null=True, blank=True)
    username = models.CharField("Nom d'utilisateur", max_length=30, unique=True, null=True, blank=True)
    code_pin = models.CharField(max_length=128, blank=True, default='', editable=False, help_text="Code PIN à 4 chiffres, haché")
    pin_echecs = models.PositiveIntegerField(default=0, editable=False)
    pin_bloque_jusqua = models.DateTimeField(null=True, blank=True, editable=False)
    auth_provider = models.CharField(max_length=20, default='local')
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    date_inscription = models.DateTimeField(default=timezone.now)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    last_login_ua = models.TextField(null=True, blank=True)
    last_login_device = models.TextField(null=True, blank=True)
    cycle = models.ForeignKey(Cycle, null=True, blank=True, on_delete=models.SET_NULL)
    notifications_vues_le = models.DateTimeField(null=True, blank=True, editable=False)
    plan_test_utilise = models.BooleanField(default=False, help_text="Indique si l'utilisateur a déjà utilisé le plan test gratuit")

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nom_complet']

    objects = UtilisateurManager()
    
    class Meta:
        db_table = 'prepaconcours_utilisateur'
    
    @property
    def is_staff(self):
        """Propriété pour compatibilité Django admin"""
        return self.is_admin

    def __str__(self):
        return self.nom_complet

# --- Question ---

# Types de source pour distinguer quiz et évaluation
TYPE_SOURCE_CHOICES = [
    ('quiz', 'Quiz ENA'),
    ('evaluation', 'Évaluation ENA'),
]

class Question(models.Model):
    # Suppression de NIVEAU_CHOICES - remplacé par les leçons
    TYPE_CHOICES = [
        ('choix_unique', 'Choix unique'),
        ('choix_multiple', 'Choix multiple'),
        ('vrai_faux', 'Vrai/Faux'),
        ('texte_court', 'Texte court'),
        ('texte_long', 'Texte long'),
    ]
    CORRECTION_MODE_CHOICES = [
        ('exacte', 'Exacte'),
        ('mot_cle', 'Mot-clé'),
        ('regex', 'Regex'),
    ]
    texte = models.TextField()
    image_base64 = models.TextField(null=True, blank=True, help_text="Image de la question encodée en base64 (pour les questions de logique)")
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='questions')
    # Remplacement du champ niveau par une relation avec Lecon
    lecon = models.ForeignKey(Lecon, on_delete=models.CASCADE, related_name='questions', null=True, blank=True, help_text="Leçon à laquelle appartient cette question")
    type_question = models.CharField(max_length=20, choices=TYPE_CHOICES, default='choix_unique')
    # Nouveau champ pour distinguer quiz vs évaluation
    type_source = models.CharField(max_length=20, choices=TYPE_SOURCE_CHOICES, default='quiz', help_text="Type de source: quiz ou évaluation")
    explication = models.TextField(null=True, blank=True)
    reponse_attendue = models.TextField(null=True, blank=True, help_text="Pour les questions texte : réponse attendue, mot-clé ou regex")
    correction_mode = models.CharField(max_length=10, choices=CORRECTION_MODE_CHOICES, default='exacte', null=True, blank=True, help_text="Mode de correction automatique pour les questions texte")
    date_ajout = models.DateTimeField(default=timezone.now, db_index=True, help_text="Date de mise en ligne")
    date_generation = models.DateField(null=True, blank=True, help_text="Date de génération du fichier importé")
    temps_limite = models.PositiveIntegerField(
        null=True, 
        blank=True, 
        help_text="Durée limite en secondes pour répondre à cette question (laisser vide pour la valeur par défaut)"
    )
    choix_concours = models.CharField(max_length=32, choices=CHOIX_CONCOURS, default='ENA')
    
    def save(self, *args, **kwargs):
        # Définir une valeur par défaut pour temps_limite en fonction du type de question
        if self.temps_limite is None:
            if self.type_question in ['choix_unique', 'vrai_faux']:
                self.temps_limite = 60  # 1 minute pour QCM et Vrai/Faux
            elif self.type_question == 'choix_multiple':
                self.temps_limite = 90  # 1 minute 30 pour QCM multiple
            elif self.type_question == 'texte_court':
                self.temps_limite = 120  # 2 minutes pour réponse courte
            else:  # texte_long
                self.temps_limite = 300  # 5 minutes pour réponse longue
                
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.texte[:50]}... ({self.matiere.nom})"

# --- Question Examen National ENA ---
class QuestionExamen(models.Model):
    """
    Questions spécifiques à l'examen national ENA
    Liées aux matières et leçons existantes du système ENA
    """
    TYPE_CHOICES = [
        ('choix_unique', 'Choix unique'),
        ('choix_multiple', 'Choix multiple'),
        ('vrai_faux', 'Vrai/Faux'),
        ('texte_court', 'Texte court'),
        ('texte_long', 'Texte long'),
    ]
    
    CORRECTION_MODE_CHOICES = [
        ('exacte', 'Exacte'),
        ('mot_cle', 'Mot-clé'),
        ('regex', 'Regex'),
    ]
    
    # Identification et contenu
    code_question = models.CharField(max_length=20, unique=True, help_text="Code unique de la question (ex: ENA2024-CG-001)")
    texte = models.TextField(help_text="Énoncé de la question")
    type_question = models.CharField(max_length=20, choices=TYPE_CHOICES, default='choix_unique')
    
    # Relations avec le système ENA existant
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='questions_examen', null=True, blank=True,
                               help_text="Matière de l'examen national (choix_concours='examen_national')")
    lecon = models.ForeignKey(Lecon, on_delete=models.CASCADE, related_name='questions_examen', null=True, blank=True,
                             help_text="Leçon spécifique (optionnelle, pour organiser les questions par thème)")
    
    # Champ de compatibilité pour l'import Excel (sera déduit automatiquement)
    matiere_combinee = models.CharField(max_length=20, null=True, blank=True, 
                                       help_text="Matière combinée (calculée automatiquement depuis matiere.matiere_examen_national)")
    
    # Réponses et choix
    choix_a = models.TextField(null=True, blank=True, help_text="Choix A (pour QCM)")
    choix_b = models.TextField(null=True, blank=True, help_text="Choix B (pour QCM)")
    choix_c = models.TextField(null=True, blank=True, help_text="Choix C (pour QCM)")
    choix_d = models.TextField(null=True, blank=True, help_text="Choix D (pour QCM)")
    choix_e = models.TextField(null=True, blank=True, help_text="Choix E (optionnel)")
    
    # Bonnes réponses
    bonne_reponse = models.CharField(max_length=10, null=True, blank=True, help_text="Bonne(s) réponse(s) pour QCM (ex: A, AB, VRAI)")
    reponse_attendue = models.TextField(null=True, blank=True, help_text="Réponse attendue pour questions texte")
    correction_mode = models.CharField(max_length=10, choices=CORRECTION_MODE_CHOICES, default='exacte', help_text="Mode de correction pour questions texte")
    
    # Explications et métadonnées
    explication = models.TextField(null=True, blank=True, help_text="Explication de la réponse")
    difficulte = models.CharField(max_length=10, choices=[('facile', 'Facile'), ('moyen', 'Moyen'), ('difficile', 'Difficile')], default='moyen')
    temps_limite_secondes = models.PositiveIntegerField(default=120, help_text="Temps limite en secondes pour cette question")
    
    # Statut et gestion
    active = models.BooleanField(default=True, help_text="Question active pour les examens")
    validee = models.BooleanField(default=False, help_text="Question validée par un administrateur")
    nombre_utilisations = models.PositiveIntegerField(default=0, help_text="Nombre de fois utilisée dans des examens")
    
    # Image optionnelle (pour questions de logique avec schémas/diagrammes)
    image_base64 = models.TextField(null=True, blank=True, help_text="Image de la question en base64 (pour schémas, diagrammes)")
    
    # Métadonnées
    date_creation = models.DateTimeField(default=timezone.now)
    date_generation = models.DateField(null=True, blank=True, help_text="Date de génération du fichier importé")
    date_modification = models.DateTimeField(auto_now=True)
    
    def clean(self):
        from django.core.exceptions import ValidationError
        
        # Validation : la matière doit être de type examen_national
        if self.matiere and self.matiere.choix_concours != 'examen_national':
            raise ValidationError("La matière doit être de type 'examen_national'")
        
        # Validation : la leçon doit appartenir à la matière sélectionnée
        if self.lecon and self.matiere and self.lecon.matiere != self.matiere:
            raise ValidationError("La leçon doit appartenir à la matière sélectionnée")
        
        # Synchroniser matiere_combinee avec matiere.matiere_examen_national
        if self.matiere:
            self.matiere_combinee = self.matiere.matiere_examen_national
        
        # Validation selon le type de question
        if self.type_question in ['choix_unique', 'choix_multiple']:
            if not (self.choix_a and self.choix_b):
                raise ValidationError("Les choix A et B sont obligatoires pour les QCM")
            if not self.bonne_reponse:
                raise ValidationError("La bonne réponse est obligatoire pour les QCM")
        
        elif self.type_question == 'vrai_faux':
            if self.bonne_reponse not in ['VRAI', 'FAUX', 'A', 'B']:
                raise ValidationError("La bonne réponse doit être 'VRAI', 'FAUX', 'A' ou 'B' pour les questions Vrai/Faux")
        
        elif self.type_question in ['texte_court', 'texte_long']:
            if not self.reponse_attendue:
                raise ValidationError("La réponse attendue est obligatoire pour les questions texte")
    
    @staticmethod
    def debut_du_code(matiere_combinee):
        prefixe = {'culture_aptitude': 'CA', 'logique_combinee': 'LC', 'anglais': 'AN'}.get(matiere_combinee, 'XX')
        return f'ENA{timezone.now().year}-{prefixe}-'

    def save(self, *args, **kwargs):
        # Générer automatiquement le code_question si pas défini
        if not self.code_question:
            debut = self.debut_du_code(self.matiere.matiere_examen_national if self.matiere else self.matiere_combinee)
            # Le numéro peut être déjà pris si des questions ont été supprimées
            numero = QuestionExamen.objects.filter(code_question__startswith=debut).count() + 1
            while QuestionExamen.objects.filter(code_question=f'{debut}{numero:03d}').exists():
                numero += 1
            self.code_question = f'{debut}{numero:03d}'
        
        # Synchroniser matiere_combinee
        if self.matiere:
            self.matiere_combinee = self.matiere.matiere_examen_national
            
        self.clean()
        super().save(*args, **kwargs)
    
    def get_choix_list(self):
        """Retourne la liste des choix disponibles au format attendu par le frontend"""
        choix = []
        if self.choix_a:
            choix.append({'id': 0, 'lettre': 'A', 'texte': self.choix_a})
        if self.choix_b:
            choix.append({'id': 1, 'lettre': 'B', 'texte': self.choix_b})
        if self.choix_c:
            choix.append({'id': 2, 'lettre': 'C', 'texte': self.choix_c})
        if self.choix_d:
            choix.append({'id': 3, 'lettre': 'D', 'texte': self.choix_d})
        if self.choix_e:
            choix.append({'id': 4, 'lettre': 'E', 'texte': self.choix_e})
        return choix
    
    def verifier_reponse(self, reponse_utilisateur):
        """Vérifie si la réponse est correcte"""
        from .correction import reponse_juste
        return reponse_juste(self, reponse_utilisateur, 'mot_cle')
    
    def incrementer_utilisation(self):
        """Incrémente le compteur d'utilisation"""
        self.nombre_utilisations += 1
        self.save(update_fields=['nombre_utilisations'])
    
    @property
    def matiere_nom(self):
        """Nom de la matière pour compatibilité avec l'import Excel"""
        return self.matiere.nom if self.matiere else None
    
    @property 
    def lecon_nom(self):
        """Nom de la leçon pour compatibilité avec l'import Excel"""
        return self.lecon.nom if self.lecon else None
    
    def get_statistiques(self):
        """Retourne les statistiques d'utilisation de cette question"""
        # Statistiques d'évaluations
        return {
            'nombre_utilisations': self.nombre_utilisations,
            'taux_reussite': 0.0,  # À calculer selon les réponses des utilisateurs
            'difficulte_percue': self.difficulte,
            'temps_moyen_reponse': self.temps_limite_secondes
        }
    
    class Meta:
        ordering = ['matiere__nom', 'lecon__nom', 'code_question']
        verbose_name = "Question Examen National"
        verbose_name_plural = "Questions Examen National"
        indexes = [
            models.Index(fields=['matiere', 'active']),
            models.Index(fields=['type_question', 'difficulte']),
            models.Index(fields=['validee', 'active']),
        ]
    
    def __str__(self):
        if self.lecon:
            return f"{self.code_question} - {self.matiere.nom} ({self.lecon.nom})"
        return f"{self.code_question} - {self.matiere.nom if self.matiere else 'Sans matière'}"

# --- Choix Examen ---
class ChoixExamen(models.Model):
    """Choix de réponse pour les questions d'examen national"""
    question_examen = models.ForeignKey(QuestionExamen, on_delete=models.CASCADE, related_name='choix_examen')
    texte_choix = models.TextField(help_text="Texte du choix de réponse")
    est_correcte = models.BooleanField(default=False, help_text="Ce choix est-il correct ?")
    ordre = models.PositiveIntegerField(default=1, help_text="Ordre d'affichage du choix")
    
    class Meta:
        ordering = ['ordre']
        verbose_name = "Choix d'examen"
        verbose_name_plural = "Choix d'examens"
    
    def __str__(self):
        return f"{self.question_examen.code_question} - Choix {self.ordre}: {self.texte_choix[:50]}"

# --- Choix ---
class Choix(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choix')
    texte = models.CharField(max_length=255)
    est_correct = models.BooleanField(default=False)
    explication = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ['id']
        unique_together = ('question', 'texte')

    def __str__(self):
        return f"{self.texte} ({'Correct' if self.est_correct else 'Faux'})"

# --- Tentative ---
class Tentative(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='tentatives')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='tentatives')
    cycle = models.ForeignKey(Cycle, on_delete=models.SET_NULL, null=True, blank=True, related_name='tentatives')
    choix_concours = models.CharField(max_length=32, choices=CHOIX_CONCOURS, default='ENA')
    date_test = models.DateTimeField(default=timezone.now)
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    temps_total_en_secondes = models.PositiveIntegerField(default=0)
    temps_limite = models.PositiveIntegerField(null=True, blank=True, help_text="Durée limite en minutes pour cette tentative")
    terminee = models.BooleanField(default=False)
    session = models.ForeignKey('SessionQuiz', on_delete=models.CASCADE, null=True, blank=True, related_name='tentatives')

    def __str__(self):
        return f"{self.utilisateur.nom_complet} - {self.matiere.nom} ({self.date_test})"

# --- ReponseTentative ---
class ReponseTentative(models.Model):
    tentative = models.ForeignKey(Tentative, on_delete=models.CASCADE, related_name='reponses')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    choix = models.ForeignKey(Choix, on_delete=models.CASCADE, null=True, blank=True)
    texte_reponse = models.TextField(null=True, blank=True, help_text="Réponse libre pour les questions texte")
    est_correct = models.BooleanField(null=True)
    temps_question_en_secondes = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return f"Tentative {self.tentative.id} - Q{self.question.id} - C{self.choix.id if self.choix else ''}"

# --- Certificat ---
class Certificat(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='certificats')
    cycle = models.ForeignKey(Cycle, on_delete=models.CASCADE, related_name='certificats')
    date_obtention = models.DateTimeField(default=timezone.now)
    score_final = models.DecimalField(max_digits=5, decimal_places=2)
    fichier_pdf_url = models.TextField()

    def __str__(self):
        return f"Certificat {self.utilisateur.nom_complet} - {self.cycle.nom}"

# --- SessionQuiz ---
class SessionQuiz(models.Model):
    # Suppression de NIVEAU_CHOICES - remplacé par les leçons
    CHOIX_CONCOURS = [
        ('ENA', 'ENA'),
        ('fonction_publique', 'Fonction Publique'),
    ]
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='sessions_quiz')
    cycle = models.ForeignKey(Cycle, on_delete=models.SET_NULL, null=True, blank=True, related_name='sessions_quiz')
    choix_concours = models.CharField(max_length=32, choices=CHOIX_CONCOURS, default='ENA')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='sessions_quiz', null=True, blank=True)
    # Remplacement du champ niveau par une relation avec Lecon
    lecon = models.ForeignKey(Lecon, on_delete=models.CASCADE, related_name='sessions_quiz', null=True, blank=True, help_text="Leçon pour cette session de quiz")
    date_debut = models.DateTimeField(default=timezone.now)
    date_fin = models.DateTimeField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=[('en_cours','En cours'),('terminee','Terminée'),('reinitialisee','Réinitialisée')], default='en_cours')
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    nb_questions = models.PositiveIntegerField(default=0)
    questions = models.ManyToManyField('Question', related_name='sessions', blank=True)

    def __str__(self):
        cycle_nom = self.cycle.nom if self.cycle else "Aucun cycle"
        lecon_nom = self.lecon.nom if self.lecon else "Aucune leçon"
        return f"{self.utilisateur} - {cycle_nom} - {lecon_nom} ({self.statut})"

# --- ImportExcel ---
class ImportExcel(models.Model):
    IMPORT_TYPES = [
        ('questions', 'Questions'),
        ('questions_evaluation', 'Questions Évaluation'),
        ('matieres', 'Matières'),
        ('utilisateurs', 'Utilisateurs'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('processing', 'En cours'),
        ('completed', 'Terminé'),
        ('failed', 'Échoué'),
    ]
    
    utilisateur = models.ForeignKey(Utilisateur, null=True, blank=True, on_delete=models.SET_NULL, related_name='imports_excel')
    fichier_nom = models.CharField(max_length=255, verbose_name="Nom du fichier")
    import_type = models.CharField(max_length=30, choices=IMPORT_TYPES, default='questions', verbose_name="Type d'import")
    nombre_elements_importes = models.PositiveIntegerField(default=0, verbose_name="Éléments importés")
    nombre_echecs = models.PositiveIntegerField(default=0, verbose_name="Échecs")
    date_import = models.DateTimeField(default=timezone.now, verbose_name="Date d'import")
    date_fin = models.DateTimeField(null=True, blank=True, verbose_name="Date de fin")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Statut")
    details = models.JSONField(null=True, blank=True, help_text="Détails supplémentaires sur l'import")
    erreur = models.TextField(null=True, blank=True, verbose_name="Message d'erreur")

    class Meta:
        verbose_name = "Import Excel"
        verbose_name_plural = "Imports Excel"
        ordering = ['-date_import']

    def __str__(self):
        return f"Import {self.import_type} - {self.fichier_nom} ({self.get_status_display()})"
        
    def save(self, *args, **kwargs):
        # Mettre à jour la date de fin si le statut est terminé ou échoué
        if self.status in ['completed', 'failed'] and not self.date_fin:
            self.date_fin = timezone.now()
        super().save(*args, **kwargs)

# --- Evaluation ENA ---
class Evaluation(models.Model):
    """
    Évaluation ENA : test de validation avant l'examen national
    Accessible uniquement si l'utilisateur a >=30% de score moyen sur tous ses quiz ENA
    """
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='evaluations')
    date_evaluation = models.DateTimeField(default=timezone.now)
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    temps_total_en_secondes = models.PositiveIntegerField(default=0)
    terminee = models.BooleanField(default=False)
    questions = models.ManyToManyField('Question', related_name='evaluations', blank=True)
    
    # Métadonnées
    date_creation = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-date_evaluation']
    
    def __str__(self):
        return f"Évaluation de {self.utilisateur.nom_complet} - {self.date_evaluation.strftime('%d/%m/%Y')}"

# --- Examen National ENA ---
class ExamenNational(models.Model):
    """
    Examen National ENA : examen officiel avec classement
    Accessible uniquement si l'utilisateur a >=50% de score à l'évaluation
    Durée totale : 3h (180 minutes) - 60 minutes par matière combinée
    """
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='examens_nationaux')
    date_examen = models.DateTimeField(default=timezone.now)
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    temps_total_en_secondes = models.PositiveIntegerField(default=0)
    terminee = models.BooleanField(default=False)
    questions = models.ManyToManyField('QuestionExamen', related_name='examens_nationaux', blank=True)
    
    # Gestion du temps par matière combinée (3h = 180 minutes total)
    DUREE_TOTALE_MINUTES = 180  # 3 heures
    DUREE_PAR_MATIERE_MINUTES = 60  # 1 heure par matière combinée
    DUREE_TOTALE_SECONDES = DUREE_TOTALE_MINUTES * 60  # 10800 secondes
    DUREE_PAR_MATIERE_SECONDES = DUREE_PAR_MATIERE_MINUTES * 60  # 3600 secondes
    
    # Temps passé par matière combinée (en secondes)
    temps_culture_aptitude = models.PositiveIntegerField(default=0, help_text="Temps passé sur Culture générale + Aptitude verbale")
    temps_logique_combinee = models.PositiveIntegerField(default=0, help_text="Temps passé sur Logique d'organisation + Logique numérique")
    temps_anglais = models.PositiveIntegerField(default=0, help_text="Temps passé sur Anglais")
    
    # Heure de début pour chaque matière (pour contrôle du temps)
    debut_culture_aptitude = models.DateTimeField(null=True, blank=True)
    debut_logique_combinee = models.DateTimeField(null=True, blank=True)
    debut_anglais = models.DateTimeField(null=True, blank=True)
    
    # Classement
    rang_national = models.PositiveIntegerField(null=True, blank=True, help_text="Rang dans le classement national")
    
    # Métadonnées
    date_creation = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-score', 'temps_total_en_secondes']  # Classement par score décroissant, puis temps croissant
    
    def __str__(self):
        return f"Examen National de {self.utilisateur.nom_complet} - {self.date_examen.strftime('%d/%m/%Y')}"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Recalculer les rangs après chaque sauvegarde
        if self.terminee and self.score is not None:
            self.update_rankings()
    
    def get_temps_restant_total(self):
        """Retourne le temps restant total en secondes"""
        if self.terminee:
            return 0
        return max(0, self.DUREE_TOTALE_SECONDES - self.temps_total_en_secondes)
    
    def get_temps_restant_matiere(self, matiere_code):
        """Retourne le temps restant pour une matière spécifique"""
        if self.terminee:
            return 0
        
        temps_utilise = 0
        if matiere_code == 'culture_aptitude':
            temps_utilise = self.temps_culture_aptitude
        elif matiere_code == 'logique_combinee':
            temps_utilise = self.temps_logique_combinee
        elif matiere_code == 'anglais':
            temps_utilise = self.temps_anglais
        
        return max(0, self.DUREE_PAR_MATIERE_SECONDES - temps_utilise)
    
    def is_temps_matiere_ecoule(self, matiere_code):
        """Vérifie si le temps alloué à une matière est écoulé"""
        return self.get_temps_restant_matiere(matiere_code) <= 0
    
    def is_temps_total_ecoule(self):
        """Vérifie si le temps total de l'examen est écoulé"""
        return self.get_temps_restant_total() <= 0
    
    def get_repartition_temps(self):
        """Retourne la répartition du temps par matière"""
        return {
            'duree_totale_minutes': self.DUREE_TOTALE_MINUTES,
            'duree_par_matiere_minutes': self.DUREE_PAR_MATIERE_MINUTES,
            'matieres': {
                'culture_aptitude': {
                    'nom': 'Culture générale et Aptitude verbale',
                    'duree_allouee_minutes': self.DUREE_PAR_MATIERE_MINUTES,
                    'temps_utilise_minutes': round(self.temps_culture_aptitude / 60, 1),
                    'temps_restant_minutes': round(self.get_temps_restant_matiere('culture_aptitude') / 60, 1)
                },
                'logique_combinee': {
                    'nom': 'Logique d\'organisation et Logique numérique',
                    'duree_allouee_minutes': self.DUREE_PAR_MATIERE_MINUTES,
                    'temps_utilise_minutes': round(self.temps_logique_combinee / 60, 1),
                    'temps_restant_minutes': round(self.get_temps_restant_matiere('logique_combinee') / 60, 1)
                },
                'anglais': {
                    'nom': 'Anglais',
                    'duree_allouee_minutes': self.DUREE_PAR_MATIERE_MINUTES,
                    'temps_utilise_minutes': round(self.temps_anglais / 60, 1),
                    'temps_restant_minutes': round(self.get_temps_restant_matiere('anglais') / 60, 1)
                }
            }
        }
    
    @classmethod
    def update_rankings(cls):
        """Met à jour le classement national de tous les examens terminés"""
        examens = cls.objects.filter(terminee=True, score__isnull=False).order_by('-score', 'temps_total_en_secondes')
        
        for index, examen in enumerate(examens, start=1):
            if examen.rang_national != index:
                examen.rang_national = index
                examen.save(update_fields=['rang_national'])

# --- Session d'Examen (pour planifier les examens nationaux) ---
class SessionExamen(models.Model):
    """
    Session d'examen national planifiée (une fois par semaine)
    """
    STATUT_CHOICES = [
        ('programmee', 'Programmée'),
        ('en_cours', 'En cours'),
        ('terminee', 'Terminée'),
        ('annulee', 'Annulée'),
    ]
    
    titre = models.CharField(max_length=200, help_text="Titre de la session d'examen")
    date_debut = models.DateTimeField(help_text="Date et heure de début de l'examen")
    date_fin = models.DateTimeField(help_text="Date et heure de fin de l'examen")
    duree_minutes = models.PositiveIntegerField(default=180, help_text="Durée de l'examen en minutes (3h par défaut)")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='programmee')
    
    # Configuration
    nombre_questions = models.PositiveIntegerField(default=100, help_text="Nombre de questions dans l'examen")
    questions = models.ManyToManyField('Question', related_name='sessions_examen', blank=True)
    
    # Participants
    participants = models.ManyToManyField(Utilisateur, through='ParticipationExamen', related_name='sessions_examen')
    
    # Métadonnées
    date_creation = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-date_debut']
    
    def __str__(self):
        return f"{self.titre} - {self.date_debut.strftime('%d/%m/%Y %H:%M')}"

# --- Participation à un Examen ---
class ParticipationExamen(models.Model):
    """
    Participation d'un utilisateur à une session d'examen national
    """
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    session_examen = models.ForeignKey(SessionExamen, on_delete=models.CASCADE)
    examen_national = models.OneToOneField(ExamenNational, on_delete=models.CASCADE, null=True, blank=True)
    
    # Statut de participation
    inscrit = models.BooleanField(default=True)
    present = models.BooleanField(default=False)
    
    # Métadonnées
    date_inscription = models.DateTimeField(default=timezone.now)
    
    class Meta:
        unique_together = ('utilisateur', 'session_examen')
    
    def __str__(self):
        return f"{self.utilisateur.nom_complet} - {self.session_examen.titre}"

# --- IP Reset Request ---
from django.utils import timezone
import uuid

class IPResetRequest(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='ip_reset_requests')
    token = models.CharField(max_length=64, unique=True, default=uuid.uuid4)
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)

    def is_valid(self):
        return not self.used and timezone.now() < self.expires_at

    def __str__(self):
        return f"Reset IP {self.utilisateur.nom_complet} ({self.token})"

# --- Mot de passe oublié ---
class CodeReinitialisation(models.Model):
    """Le dernier code envoyé par email à un utilisateur (voir mot_de_passe.py)"""
    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE, related_name='code_reinitialisation')
    code = models.CharField(max_length=128, blank=True, default='', editable=False, help_text="Haché ; vide une fois utilisé")
    envoye_le = models.DateTimeField(null=True, blank=True)
    essais = models.PositiveIntegerField(default=0)
    # Nombre d'envois depuis « jour », pour en limiter le nombre
    jour = models.DateTimeField()
    envois = models.PositiveIntegerField(default=0)

# --- Session Composition ---
class SessionComposition(models.Model):
    TYPE_SESSION_CHOICES = [
        ('composition', 'Composition Nationale'),
        ('entrainement', 'Entraînement'),
    ]
    
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='sessions_composition')
    matiere_combinee = models.CharField(max_length=20, choices=MATIERES_EXAMEN_NATIONAL)
    type_session = models.CharField(max_length=20, choices=TYPE_SESSION_CHOICES, default='composition')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_debut = models.DateTimeField(null=True, blank=True)
    date_fin = models.DateTimeField(null=True, blank=True)
    duree_prevue = models.IntegerField(help_text="Durée prévue en minutes")
    est_terminee = models.BooleanField(default=False)
    score_final = models.FloatField(null=True, blank=True)
    nombre_bonnes_reponses = models.IntegerField(default=0)
    nombre_total_questions = models.IntegerField(default=0)
    questions_ids = models.JSONField(default=list, blank=True, editable=False,
                                     help_text="Questions tirées au sort pour cette session, dans l'ordre")

    # Marge laissée après la fin du temps pour que les dernières réponses arrivent
    MARGE_RESEAU = timedelta(minutes=3)

    class Meta:
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.utilisateur.nom_complet} - {self.get_matiere_combinee_display()} ({self.date_creation.strftime('%d/%m/%Y')})"
    
    def temps_ecoule(self):
        """Vrai quand le candidat ne peut plus répondre. Le temps court dès l'envoi des questions."""
        if not self.date_debut:
            return False
        minutes = self.duree_prevue
        if self.type_session == 'entrainement':
            # Un minuteur par question : 5 minutes en logique, 1 minute ailleurs
            par_question = 5 if self.matiere_combinee == 'logique_combinee' else 1
            minutes = max(minutes, par_question * len(self.questions_ids))
        return timezone.now() > self.date_debut + timedelta(minutes=minutes) + self.MARGE_RESEAU

    def calculer_score(self):
        """Calcule le score selon le barème ENA : +0.5 bonne, -0.25 mauvaise, 0 pas de réponse"""
        reponses = list(self.reponses_composition.all())
        score = 0
        bonnes_reponses = 0
        
        for reponse in reponses:
            if reponse.est_correcte:
                score += 0.5
                bonnes_reponses += 1
            elif reponse.reponse_donnee.strip():  # Mauvaise réponse (pas vide)
                score -= 0.25
        
        self.score_final = max(0, score)  # Score minimum de 0
        self.nombre_bonnes_reponses = bonnes_reponses
        # Les questions restées sans réponse comptent dans le total
        self.nombre_total_questions = len(self.questions_ids) or len(reponses)
        self.save()
        
        return self.score_final

# --- Réponse Composition ---
class ReponseComposition(models.Model):
    session_composition = models.ForeignKey(SessionComposition, on_delete=models.CASCADE, related_name='reponses_composition')
    question_examen = models.ForeignKey('QuestionExamen', on_delete=models.CASCADE)
    reponse_donnee = models.TextField(blank=True)  # Pour QCM: lettre (a,b,c,d), pour texte: réponse complète
    est_correcte = models.BooleanField(default=False)
    temps_reponse = models.IntegerField(default=0, help_text="Temps de réponse en secondes")
    date_reponse = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('session_composition', 'question_examen')
    
    def __str__(self):
        return f"{self.session_composition.utilisateur.nom_complet} - Q{self.question_examen.id}"


# --- Configuration Composition (Pages dynamiques) ---
class ConfigurationComposition(models.Model):
    """Configuration dynamique des pages de composition nationale"""
    MATIERE_CHOICES = [
        ('culture_aptitude', 'Culture générale + Aptitude verbale'),
        ('anglais', 'Anglais'),
        ('logique_combinee', 'Logique d\'organisation + Logique numérique'),
    ]
    
    matiere_combinee = models.CharField(max_length=30, choices=MATIERE_CHOICES, unique=True)
    
    # En-tête de la feuille de composition
    titre_principal = models.CharField(max_length=200, default='FEUILLE DE COMPOSITION')
    sous_titre_1 = models.CharField(max_length=200, default="CONCOURS DIRECT D'ENTRÉE EN 2024")
    sous_titre_2 = models.CharField(max_length=200, default="AU CYCLE MOYEN DE L'ENA")
    
    # Informations de la matière
    nom_affichage = models.CharField(max_length=200, help_text="Nom affiché sur la page (ex: Culture générale + Aptitude verbale)")
    duree_minutes = models.IntegerField(default=90, help_text="Durée en minutes")
    nombre_questions = models.IntegerField(default=40, help_text="Nombre de questions")
    
    # Instructions
    instruction_principale = models.TextField(
        default="Choisissez la bonne réponse parmi les quatre propositions.",
        help_text="Instruction principale affichée"
    )
    bareme_bonne_reponse = models.DecimalField(max_digits=4, decimal_places=2, default=0.5, help_text="Points pour une bonne réponse")
    bareme_mauvaise_reponse = models.DecimalField(max_digits=4, decimal_places=2, default=-0.25, help_text="Points pour une mauvaise réponse")
    bareme_absence_reponse = models.DecimalField(max_digits=4, decimal_places=2, default=0, help_text="Points pour absence de réponse")
    
    # Couleurs de la page
    couleur_primaire = models.CharField(max_length=7, default='#667eea', help_text="Code couleur hex (ex: #667eea)")
    couleur_secondaire = models.CharField(max_length=7, default='#764ba2', help_text="Code couleur hex secondaire")
    
    # Messages dynamiques
    message_intro = models.TextField(
        default='Cliquez sur "Commencer" pour démarrer le timer et commencer la composition.',
        help_text="Message affiché avant de commencer"
    )
    bouton_commencer = models.CharField(max_length=100, default='Commencer la composition')
    bouton_terminer = models.CharField(max_length=100, default='Terminer la composition')
    
    # Pied de page
    pied_de_page = models.TextField(blank=True, help_text="Texte du pied de page (optionnel)")
    
    # Métadonnées
    est_actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Configuration Composition"
        verbose_name_plural = "Configurations Compositions"
        ordering = ['matiere_combinee']
    
    def __str__(self):
        return f"Config: {self.get_matiere_combinee_display()}"


# --- Plans d'abonnement ---
TYPE_PLAN_CHOICES = [
    ('test', 'Test'),
    ('basique', 'Basique'),
    ('premium', 'Premium'),
    ('annuel', 'Annuel'),
]

DUREE_PLAN_CHOICES = [
    ('24h', '24 heures'),
    ('7_jours', '7 jours'),
    ('1_mois', '1 mois'),
    ('12_mois', '12 mois'),
]

class Plan(models.Model):
    """Modèle représentant un plan d'abonnement"""
    code = models.CharField(max_length=20, choices=TYPE_PLAN_CHOICES, unique=True)
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    prix = models.IntegerField(help_text="Prix en FCFA")
    duree = models.CharField(max_length=20, choices=DUREE_PLAN_CHOICES)
    
    # Limites et fonctionnalités
    questions_par_jour = models.IntegerField(default=0, help_text="0 = illimité")
    examens_blancs_par_mois = models.IntegerField(default=0, help_text="0 = illimité")
    acces_ena = models.BooleanField(default=True)
    acces_fonction_publique = models.BooleanField(default=False)
    acces_tous_concours = models.BooleanField(default=False)
    mode_classique = models.BooleanField(default=True)
    mode_chronometre = models.BooleanField(default=False)
    statistiques_basiques = models.BooleanField(default=False)
    statistiques_avancees = models.BooleanField(default=False)
    corrections_detaillees = models.BooleanField(default=False)
    support_email = models.BooleanField(default=False)
    support_prioritaire = models.BooleanField(default=False)
    support_vip = models.BooleanField(default=False)
    export_pdf = models.BooleanField(default=False)
    
    # Fonctionnalités Premium/Annuel
    acces_second_tour_ena = models.BooleanField(default=False, help_text="Accès aux contenus pédagogiques du second tour ENA")
    preparation_orale = models.BooleanField(default=False, help_text="Préparation à l'oral via sessions Zoom ou en présentiel")
    
    # Métadonnées
    est_actif = models.BooleanField(default=True)
    est_populaire = models.BooleanField(default=False, help_text="Afficher le badge 'Populaire'")
    ordre_affichage = models.IntegerField(default=0)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['ordre_affichage']
    
    def __str__(self):
        return f"{self.nom} - {self.prix} FCFA"
    
    @property
    def examens_inclus(self):
        """0 examen par mois : illimité pour un plan payant, aucun pour un plan gratuit"""
        return self.prix > 0 or self.examens_blancs_par_mois > 0


STATUT_ABONNEMENT_CHOICES = [
    ('actif', 'Actif'),
    ('expire', 'Expiré'),
    ('annule', 'Annulé'),
    ('en_attente', 'En attente de paiement'),
]

class Abonnement(models.Model):
    """Modèle représentant l'abonnement d'un utilisateur"""
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='abonnements')
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name='abonnements')
    
    date_debut = models.DateTimeField(auto_now_add=True)
    date_fin = models.DateTimeField()
    statut = models.CharField(max_length=20, choices=STATUT_ABONNEMENT_CHOICES, default='en_attente')
    
    # Référence de paiement
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    
    class Meta:
        ordering = ['-date_debut']
    
    def __str__(self):
        return f"{self.utilisateur.nom_complet} - {self.plan.nom} ({self.statut})"
    
    def est_actif(self):
        """Vérifie si l'abonnement est encore actif"""
        return self.statut == 'actif' and self.date_fin > timezone.now()
    
    def jours_restants(self):
        """Retourne le nombre de jours restants"""
        if not self.est_actif():
            return 0
        delta = self.date_fin - timezone.now()
        return max(0, delta.days)
    
    @classmethod
    def get_abonnement_actif(cls, utilisateur):
        """Récupère l'abonnement actif de l'utilisateur"""
        return cls.objects.filter(
            utilisateur=utilisateur,
            statut='actif',
            date_fin__gt=timezone.now()
        ).first()


STATUT_TRANSACTION_CHOICES = [
    ('pending', 'En attente'),
    ('success', 'Succès'),
    ('failed', 'Échoué'),
]

class Transaction(models.Model):
    """Modèle pour suivre les transactions de paiement CinetPay"""
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='transactions')
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name='transactions')
    abonnement = models.ForeignKey(Abonnement, on_delete=models.SET_NULL, null=True, blank=True, related_name='transactions')
    
    # Informations CinetPay
    transaction_id = models.CharField(max_length=100, unique=True, help_text="ID unique de la transaction")
    cinetpay_transaction_id = models.CharField(max_length=100, blank=True, null=True, help_text="ID CinetPay")
    payment_token = models.CharField(max_length=255, blank=True, null=True)
    payment_url = models.URLField(max_length=500, blank=True, null=True)
    
    # Montant et statut
    montant = models.IntegerField(help_text="Montant en FCFA")
    devise = models.CharField(max_length=10, default='XOF')
    statut = models.CharField(max_length=20, choices=STATUT_TRANSACTION_CHOICES, default='pending')
    
    # Métadonnées
    methode_paiement = models.CharField(max_length=50, blank=True, null=True, help_text="Mobile Money, Carte, etc.")
    telephone = models.CharField(max_length=20, blank=True, null=True)
    
    # Réponse CinetPay
    cinetpay_response = models.JSONField(blank=True, null=True)
    
    # Dates
    date_creation = models.DateTimeField(auto_now_add=True)
    date_mise_a_jour = models.DateTimeField(auto_now=True)
    date_paiement = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.transaction_id} - {self.utilisateur.nom_complet} - {self.montant} FCFA ({self.statut})"


class QuotaUtilisation(models.Model):
    """Modèle pour suivre l'utilisation quotidienne des questions"""
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='quotas_utilisation')
    date = models.DateField(default=timezone.now)
    questions_utilisees = models.IntegerField(default=0)
    examens_blancs_utilises = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ('utilisateur', 'date')
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.utilisateur.nom_complet} - {self.date} - {self.questions_utilisees} questions"
    
    @classmethod
    def get_ou_creer_quota_jour(cls, utilisateur):
        """Récupère ou crée le quota du jour pour un utilisateur"""
        today = timezone.now().date()
        quota, created = cls.objects.get_or_create(
            utilisateur=utilisateur,
            date=today,
            defaults={'questions_utilisees': 0, 'examens_blancs_utilises': 0}
        )
        return quota
    
    @classmethod
    def incrementer_questions(cls, utilisateur, nombre=1):
        """Incrémente le compteur de questions utilisées"""
        quota = cls.get_ou_creer_quota_jour(utilisateur)
        quota.questions_utilisees += nombre
        quota.save()
        return quota.questions_utilisees
    
    @classmethod
    def peut_poser_question(cls, utilisateur):
        """Vérifie si l'utilisateur peut encore poser des questions aujourd'hui"""
        abonnement = Abonnement.get_abonnement_actif(utilisateur)
        
        if not abonnement:
            return False, "Aucun abonnement actif"
        
        plan = abonnement.plan
        
        # Si illimité (0 = illimité)
        if plan.questions_par_jour == 0:
            return True, "Illimité"
        
        quota = cls.get_ou_creer_quota_jour(utilisateur)
        
        if quota.questions_utilisees >= plan.questions_par_jour:
            return False, f"Limite quotidienne atteinte ({plan.questions_par_jour} questions)"
        
        return True, f"{plan.questions_par_jour - quota.questions_utilisees} questions restantes"


# ============================================================================
# FONCTION PUBLIQUE - Modèles hiérarchiques
# Structure: Concours → Matière → Catégorie → SousCategorie → Domaine → Leçon → Question
# ============================================================================

class ConcoursFP(models.Model):
    """
    Concours Fonction Publique (niveau racine)
    Ex: Concours Fonction Publique, Concours Administrateur Civil, etc.
    """
    nom = models.CharField(max_length=200, unique=True, help_text="Nom du concours (ex: Concours Fonction Publique)")
    code = models.CharField(max_length=50, unique=True, help_text="Code unique (ex: FP2024)")
    description = models.TextField(null=True, blank=True, help_text="Description du concours")
    icone = models.CharField(max_length=50, default='briefcase', help_text="Nom de l'icône (Ionicons)")
    couleur = models.CharField(max_length=7, default='#667eea', help_text="Code couleur hex")
    
    ordre = models.PositiveIntegerField(default=0, help_text="Ordre d'affichage")
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['ordre', 'nom']
        verbose_name = "Concours Fonction Publique"
        verbose_name_plural = "Concours Fonction Publique"
    
    def __str__(self):
        return self.nom
    
    def get_stats(self):
        """Retourne les statistiques du concours"""
        total_questions = QuestionFP.objects.filter(
            lecon__domaine__sous_categorie__categorie__matiere__concours=self,
            active=True
        ).count()
        total_matieres = self.matieres_fp.filter(active=True).count()
        return {
            'total_questions': total_questions,
            'total_matieres': total_matieres
        }


class MatiereFP(models.Model):
    """
    Matière Fonction Publique
    Ex: Culture générale, Droit administratif, Économie
    """
    concours = models.ForeignKey(ConcoursFP, on_delete=models.CASCADE, related_name='matieres_fp',
                                 help_text="Concours parent")
    nom = models.CharField(max_length=200, help_text="Nom de la matière")
    code = models.CharField(max_length=50, help_text="Code unique (ex: CG, DA)")
    description = models.TextField(null=True, blank=True)
    icone = models.CharField(max_length=50, default='book', help_text="Nom de l'icône")
    couleur = models.CharField(max_length=7, default='#764ba2', help_text="Code couleur hex")
    
    coefficient = models.DecimalField(max_digits=3, decimal_places=1, default=1.0, help_text="Coefficient de la matière")
    duree_epreuve_minutes = models.PositiveIntegerField(default=60, help_text="Durée de l'épreuve en minutes")
    
    ordre = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['ordre', 'nom']
        unique_together = ('concours', 'nom')
        verbose_name = "Matière FP"
        verbose_name_plural = "Matières FP"
    
    def __str__(self):
        return f"{self.nom} ({self.concours.nom})"


class CategorieFP(models.Model):
    """
    Catégorie Fonction Publique
    Ex: Afrique, Europe, Asie (pour Culture générale)
    """
    matiere = models.ForeignKey(MatiereFP, on_delete=models.CASCADE, related_name='categories_fp',
                                help_text="Matière parente")
    nom = models.CharField(max_length=200, help_text="Nom de la catégorie")
    description = models.TextField(null=True, blank=True)
    icone = models.CharField(max_length=50, null=True, blank=True)
    couleur = models.CharField(max_length=7, default='#00b894')
    
    ordre = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['ordre', 'nom']
        unique_together = ('matiere', 'nom')
        verbose_name = "Catégorie FP"
        verbose_name_plural = "Catégories FP"
    
    def __str__(self):
        return f"{self.nom} ({self.matiere.nom})"


class SousCategorieFP(models.Model):
    """
    Sous-catégorie Fonction Publique
    Ex: Côte d'Ivoire, Sénégal, Nigeria (pour Afrique)
    """
    categorie = models.ForeignKey(CategorieFP, on_delete=models.CASCADE, related_name='sous_categories_fp',
                                  help_text="Catégorie parente")
    nom = models.CharField(max_length=200, help_text="Nom de la sous-catégorie")
    description = models.TextField(null=True, blank=True)
    icone = models.CharField(max_length=50, null=True, blank=True)
    couleur = models.CharField(max_length=7, default='#fdcb6e')
    
    ordre = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['ordre', 'nom']
        unique_together = ('categorie', 'nom')
        verbose_name = "Sous-catégorie FP"
        verbose_name_plural = "Sous-catégories FP"
    
    def __str__(self):
        return f"{self.nom} ({self.categorie.nom})"


class DomaineFP(models.Model):
    """
    Domaine Fonction Publique
    Ex: Sport, Politique, Économie (pour Côte d'Ivoire)
    """
    sous_categorie = models.ForeignKey(SousCategorieFP, on_delete=models.CASCADE, related_name='domaines_fp',
                                       help_text="Sous-catégorie parente")
    nom = models.CharField(max_length=200, help_text="Nom du domaine")
    description = models.TextField(null=True, blank=True)
    icone = models.CharField(max_length=50, null=True, blank=True)
    couleur = models.CharField(max_length=7, default='#e17055')
    
    ordre = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['ordre', 'nom']
        unique_together = ('sous_categorie', 'nom')
        verbose_name = "Domaine FP"
        verbose_name_plural = "Domaines FP"
    
    def __str__(self):
        return f"{self.nom} ({self.sous_categorie.nom})"


class LeconFP(models.Model):
    """
    Leçon Fonction Publique
    Ex: Football, Basketball (pour Sport)
    """
    domaine = models.ForeignKey(DomaineFP, on_delete=models.CASCADE, related_name='lecons_fp',
                                help_text="Domaine parent")
    nom = models.CharField(max_length=200, help_text="Nom de la leçon")
    description = models.TextField(null=True, blank=True)
    contenu = models.TextField(null=True, blank=True, help_text="Contenu pédagogique de la leçon")
    icone = models.CharField(max_length=50, null=True, blank=True)
    couleur = models.CharField(max_length=7, default='#0984e3')
    
    ordre = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['ordre', 'nom']
        unique_together = ('domaine', 'nom')
        verbose_name = "Leçon FP"
        verbose_name_plural = "Leçons FP"
    
    def __str__(self):
        return f"{self.nom} ({self.domaine.nom})"
    
    def get_full_path(self):
        """Retourne le chemin complet de la hiérarchie"""
        return (f"{self.domaine.sous_categorie.categorie.matiere.concours.nom} > "
                f"{self.domaine.sous_categorie.categorie.matiere.nom} > "
                f"{self.domaine.sous_categorie.categorie.nom} > "
                f"{self.domaine.sous_categorie.nom} > "
                f"{self.domaine.nom} > {self.nom}")


class QuestionFP(models.Model):
    """
    Question Fonction Publique
    Questions liées à une leçon dans la hiérarchie FP
    """
    TYPE_CHOICES = [
        ('choix_unique', 'Choix unique'),
        ('choix_multiple', 'Choix multiple'),
        ('vrai_faux', 'Vrai/Faux'),
        ('texte_court', 'Texte court'),
        ('texte_long', 'Texte long'),
    ]
    
    DIFFICULTE_CHOICES = [
        ('facile', 'Facile'),
        ('moyen', 'Moyen'),
        ('difficile', 'Difficile'),
    ]
    
    lecon = models.ForeignKey(LeconFP, on_delete=models.CASCADE, related_name='questions_fp',
                              help_text="Leçon parente")
    
    # Contenu de la question
    texte = models.TextField(help_text="Énoncé de la question")
    type_question = models.CharField(max_length=20, choices=TYPE_CHOICES, default='choix_unique')
    difficulte = models.CharField(max_length=10, choices=DIFFICULTE_CHOICES, default='moyen')
    
    # Choix pour QCM
    choix_a = models.TextField(null=True, blank=True, help_text="Choix A")
    choix_b = models.TextField(null=True, blank=True, help_text="Choix B")
    choix_c = models.TextField(null=True, blank=True, help_text="Choix C")
    choix_d = models.TextField(null=True, blank=True, help_text="Choix D")
    
    # Réponses
    bonne_reponse = models.CharField(max_length=20, null=True, blank=True, 
                                     help_text="Bonne réponse (A, B, C, D pour QCM; VRAI/FAUX)")
    reponse_attendue = models.TextField(null=True, blank=True, 
                                        help_text="Réponse attendue pour questions texte")
    
    # Explication et média
    explication = models.TextField(null=True, blank=True, help_text="Explication de la réponse")
    image_base64 = models.TextField(null=True, blank=True, help_text="Image en base64")
    
    # Métadonnées
    points = models.DecimalField(max_digits=4, decimal_places=2, default=1.0, help_text="Points pour cette question")
    temps_limite_secondes = models.PositiveIntegerField(default=60, help_text="Temps limite en secondes")
    
    ordre = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(default=timezone.now)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['ordre', 'id']
        verbose_name = "Question FP"
        verbose_name_plural = "Questions FP"
    
    def __str__(self):
        return f"Q{self.id}: {self.texte[:50]}... ({self.lecon.nom})"
    
    def get_full_path(self):
        """Retourne le chemin complet"""
        return self.lecon.get_full_path()
    
    def verifier_reponse(self, reponse_utilisateur):
        """Vérifie si la réponse est correcte"""
        if not reponse_utilisateur:
            return False
            
        reponse = reponse_utilisateur.strip().upper()
        
        if self.type_question in ['choix_unique', 'choix_multiple']:
            return self.bonne_reponse and self.bonne_reponse.upper() == reponse
        
        elif self.type_question == 'vrai_faux':
            return self.bonne_reponse and self.bonne_reponse.upper() == reponse
        
        elif self.type_question in ['texte_court', 'texte_long']:
            if self.reponse_attendue:
                mots_cles = [m.strip().lower() for m in self.reponse_attendue.split(',')]
                reponse_lower = reponse_utilisateur.lower()
                return any(mot in reponse_lower for mot in mots_cles if mot)
        
        return False


# Session de quiz Fonction Publique
class SessionQuizFP(models.Model):
    """Session de quiz pour Fonction Publique"""
    STATUT_CHOICES = [
        ('en_cours', 'En cours'),
        ('terminee', 'Terminée'),
        ('abandonnee', 'Abandonnée'),
    ]
    
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='sessions_quiz_fp')
    lecon = models.ForeignKey(LeconFP, on_delete=models.CASCADE, related_name='sessions_quiz')
    
    date_debut = models.DateTimeField(default=timezone.now)
    date_fin = models.DateTimeField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_cours')
    
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    nombre_bonnes_reponses = models.PositiveIntegerField(default=0)
    nombre_total_questions = models.PositiveIntegerField(default=0)
    temps_total_secondes = models.PositiveIntegerField(default=0)
    questions_ids = models.JSONField(default=list, blank=True, editable=False,
                                     help_text="Questions tirées au sort pour cette session, dans l'ordre")

    class Meta:
        ordering = ['-date_debut']
        verbose_name = "Session Quiz FP"
        verbose_name_plural = "Sessions Quiz FP"
    
    def __str__(self):
        return f"{self.utilisateur.nom_complet} - {self.lecon.nom} ({self.statut})"


class ReponseFP(models.Model):
    """Réponse utilisateur pour une question FP"""
    session = models.ForeignKey(SessionQuizFP, on_delete=models.CASCADE, related_name='reponses_fp')
    question = models.ForeignKey(QuestionFP, on_delete=models.CASCADE, related_name='reponses')
    
    reponse_donnee = models.TextField(null=True, blank=True)
    est_correcte = models.BooleanField(default=False)
    temps_reponse = models.PositiveIntegerField(default=0, help_text="Temps de réponse en secondes")
    
    date_reponse = models.DateTimeField(default=timezone.now)
    
    class Meta:
        unique_together = ('session', 'question')
        verbose_name = "Réponse FP"
        verbose_name_plural = "Réponses FP"
    
    def __str__(self):
        return f"Réponse Q{self.question.id} - {'✓' if self.est_correcte else '✗'}"


# ==================== COURS FONCTION PUBLIQUE (PDF/VIDEO) ====================

class MatiereCoursFP(models.Model):
    """
    Matière pour les cours Fonction Publique (PDF/Video)
    Ex: Droit Administratif, Culture Générale, etc.
    """
    nom = models.CharField(max_length=200, help_text="Nom de la matière")
    description = models.TextField(null=True, blank=True)
    icone = models.CharField(max_length=50, default='book', help_text="Nom de l'icône Ionicons")
    couleur = models.CharField(max_length=7, default='#27ae60', help_text="Couleur en hex")
    
    ordre = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['ordre', 'nom']
        verbose_name = "Matière Cours FP"
        verbose_name_plural = "Matières Cours FP"
    
    def __str__(self):
        return self.nom
    
    def get_nb_lecons(self):
        """Retourne le nombre de leçons actives"""
        return self.lecons_cours_fp.filter(active=True).count()


class LeconCoursFP(models.Model):
    """
    Leçon de cours Fonction Publique avec support PDF et vidéo
    """
    matiere = models.ForeignKey(MatiereCoursFP, on_delete=models.CASCADE, 
                                related_name='lecons_cours_fp', help_text="Matière parente")
    
    titre = models.CharField(max_length=300, help_text="Titre de la leçon")
    description = models.TextField(null=True, blank=True, help_text="Description de la leçon")
    
    # Contenu PDF
    pdf_url = models.URLField(null=True, blank=True, help_text="URL du fichier PDF")
    pdf_base64 = models.TextField(null=True, blank=True, help_text="PDF encodé en base64")
    
    # Contenu Vidéo
    video_url = models.URLField(null=True, blank=True, help_text="URL de la vidéo (YouTube, Vimeo, etc.)")
    video_embed_url = models.URLField(null=True, blank=True, help_text="URL d'intégration de la vidéo")
    duree_video_minutes = models.PositiveIntegerField(null=True, blank=True, help_text="Durée de la vidéo en minutes")
    
    # Métadonnées
    icone = models.CharField(max_length=50, default='document-text', help_text="Nom de l'icône Ionicons")
    ordre = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    gratuit = models.BooleanField(default=False, help_text="Leçon accessible gratuitement")
    date_creation = models.DateTimeField(default=timezone.now)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['ordre', 'titre']
        verbose_name = "Leçon Cours FP"
        verbose_name_plural = "Leçons Cours FP"
    
    def __str__(self):
        return f"{self.titre} ({self.matiere.nom})"
    
    def has_pdf(self):
        """Vérifie si la leçon a un PDF"""
        return bool(self.pdf_url or self.pdf_base64)
    
    def has_video(self):
        """Vérifie si la leçon a une vidéo"""
        return bool(self.video_url or self.video_embed_url)



class Notification(models.Model):
    """Message affiché par la cloche de l'application. Sans utilisateur : annonce à tous les candidats."""
    TYPES = [
        ('annonce', 'Annonce'), ('bienvenue', 'Bienvenue'), ('evaluation', 'Évaluation'),
        ('examen', 'Examen'), ('resultat', 'Résultat'), ('abonnement', 'Abonnement'),
    ]
    LIENS = [
        ('quiz', 'Quiz'), ('evaluation', 'Évaluations'), ('examen', 'Examens'),
        ('classement', 'Classement national'), ('abonnement', 'Abonnements'),
    ]

    utilisateur = models.ForeignKey(Utilisateur, null=True, blank=True, on_delete=models.CASCADE, related_name='notifications')
    cle = models.CharField(max_length=60, null=True, blank=True, editable=False, help_text="Évite d'envoyer deux fois un message automatique")
    type = models.CharField(max_length=20, choices=TYPES, default='annonce')
    titre = models.CharField(max_length=100)
    texte = models.TextField(max_length=1000)
    lien = models.CharField(max_length=20, choices=LIENS, blank=True, default='', help_text="Page ouverte par un clic")
    date_creation = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ['-date_creation', '-id']
        constraints = [models.UniqueConstraint(fields=['utilisateur', 'cle'], name='notification_unique')]

    def __str__(self):
        return self.titre
