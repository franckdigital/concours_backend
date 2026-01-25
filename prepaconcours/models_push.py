from django.db import models
from django.conf import settings


class AppVersion(models.Model):
    """Modèle pour gérer les versions de l'application mobile"""
    
    version = models.CharField(max_length=20, unique=True)
    minimum_version = models.CharField(max_length=20, help_text="Version minimum requise")
    release_notes = models.TextField(blank=True)
    ios_url = models.URLField(default='https://apps.apple.com/app/prepa-concours-ci/id123456789')
    android_url = models.URLField(default='https://play.google.com/store/apps/details?id=com.prepaconcours.ci')
    is_active = models.BooleanField(default=True)
    force_update = models.BooleanField(default=False, help_text="Forcer la mise à jour")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Version de l\'application'
        verbose_name_plural = 'Versions de l\'application'
    
    def __str__(self):
        return f"Version {self.version}"
    
    @classmethod
    def get_latest(cls):
        return cls.objects.filter(is_active=True).first()


class PushToken(models.Model):
    """Modèle pour stocker les tokens push des utilisateurs"""
    
    PLATFORM_CHOICES = [
        ('ios', 'iOS'),
        ('android', 'Android'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='push_tokens'
    )
    token = models.CharField(max_length=255, unique=True)
    platform = models.CharField(max_length=10, choices=PLATFORM_CHOICES)
    device_type = models.CharField(max_length=100, blank=True)
    app_version = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Token Push'
        verbose_name_plural = 'Tokens Push'
    
    def __str__(self):
        return f"{self.user.email} - {self.platform}"


class PushNotification(models.Model):
    """Modèle pour l'historique des notifications push envoyées"""
    
    TYPE_CHOICES = [
        ('app_update', 'Mise à jour application'),
        ('promo', 'Promotion'),
        ('reminder', 'Rappel'),
        ('announcement', 'Annonce'),
    ]
    
    title = models.CharField(max_length=200)
    body = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    data = models.JSONField(default=dict, blank=True)
    sent_to_count = models.IntegerField(default=0)
    sent_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-sent_at']
        verbose_name = 'Notification Push'
        verbose_name_plural = 'Notifications Push'
    
    def __str__(self):
        return f"{self.title} ({self.sent_at.strftime('%d/%m/%Y')})"
