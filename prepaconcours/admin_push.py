from django.contrib import admin
from .models_push import AppVersion, PushToken, PushNotification


@admin.register(AppVersion)
class AppVersionAdmin(admin.ModelAdmin):
    list_display = ['version', 'minimum_version', 'is_active', 'force_update', 'created_at']
    list_filter = ['is_active', 'force_update']
    search_fields = ['version', 'release_notes']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Informations de version', {
            'fields': ('version', 'minimum_version', 'release_notes')
        }),
        ('URLs des stores', {
            'fields': ('ios_url', 'android_url')
        }),
        ('Options', {
            'fields': ('is_active', 'force_update')
        }),
    )


@admin.register(PushToken)
class PushTokenAdmin(admin.ModelAdmin):
    list_display = ['user', 'platform', 'device_type', 'app_version', 'is_active', 'updated_at']
    list_filter = ['platform', 'is_active', 'app_version']
    search_fields = ['user__email', 'token', 'device_type']
    ordering = ['-updated_at']
    readonly_fields = ['token', 'created_at', 'updated_at']


@admin.register(PushNotification)
class PushNotificationAdmin(admin.ModelAdmin):
    list_display = ['title', 'notification_type', 'sent_to_count', 'sent_at']
    list_filter = ['notification_type', 'sent_at']
    search_fields = ['title', 'body']
    ordering = ['-sent_at']
    readonly_fields = ['sent_at', 'sent_to_count']
