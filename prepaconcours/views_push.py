from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from django.conf import settings
import requests

from .models_push import AppVersion, PushToken, PushNotification


class AppVersionCheckView(APIView):
    """API pour vérifier la version de l'application"""
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        app_version = request.headers.get('X-App-Version', '1.0.0')
        platform = request.headers.get('X-Platform', 'android')
        
        latest = AppVersion.get_latest()
        
        if not latest:
            return Response({
                'latest_version': '2.0.0',
                'minimum_version': '1.0.0',
                'update_required': False,
                'update_available': False,
                'release_notes': '',
                'ios_url': 'https://apps.apple.com/app/prepa-concours-ci/id123456789',
                'android_url': 'https://play.google.com/store/apps/details?id=com.prepaconcours.ci',
            })
        
        # Comparer les versions
        update_available = self._compare_versions(latest.version, app_version) > 0
        update_required = self._compare_versions(latest.minimum_version, app_version) > 0 or latest.force_update
        
        return Response({
            'latest_version': latest.version,
            'minimum_version': latest.minimum_version,
            'update_required': update_required,
            'update_available': update_available,
            'release_notes': latest.release_notes,
            'ios_url': latest.ios_url,
            'android_url': latest.android_url,
        })
    
    def _compare_versions(self, v1, v2):
        """Compare deux versions. Retourne 1 si v1 > v2, -1 si v1 < v2, 0 si égales"""
        parts1 = [int(x) for x in v1.split('.')]
        parts2 = [int(x) for x in v2.split('.')]
        
        for i in range(max(len(parts1), len(parts2))):
            p1 = parts1[i] if i < len(parts1) else 0
            p2 = parts2[i] if i < len(parts2) else 0
            if p1 > p2:
                return 1
            if p1 < p2:
                return -1
        return 0


class RegisterPushTokenView(APIView):
    """API pour enregistrer un token push"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        token = request.data.get('push_token')
        platform = request.data.get('platform', 'android')
        device_type = request.data.get('device_type', '')
        app_version = request.data.get('app_version', '')
        
        if not token:
            return Response(
                {'error': 'Token push requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Créer ou mettre à jour le token
        push_token, created = PushToken.objects.update_or_create(
            token=token,
            defaults={
                'user': request.user,
                'platform': platform,
                'device_type': device_type,
                'app_version': app_version,
                'is_active': True,
            }
        )
        
        return Response({
            'success': True,
            'message': 'Token enregistré avec succès',
            'created': created,
        })


class SendUpdateNotificationView(APIView):
    """API pour envoyer des notifications de mise à jour (admin only)"""
    permission_classes = [permissions.IsAdminUser]
    
    def post(self, request):
        version = request.data.get('version')
        title = request.data.get('title', '🚀 Nouvelle version disponible !')
        body = request.data.get('body')
        
        if not version:
            return Response(
                {'error': 'Version requise'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        latest = AppVersion.get_latest()
        
        if not body:
            body = f"La version {version} de Prépa Concours est disponible. Mettez à jour pour profiter des nouvelles fonctionnalités !"
        
        # Récupérer tous les tokens actifs
        tokens = PushToken.objects.filter(is_active=True).values_list('token', flat=True)
        
        if not tokens:
            return Response({
                'success': False,
                'message': 'Aucun token push actif',
                'sent_count': 0,
            })
        
        # Envoyer les notifications via Expo Push API
        sent_count = self._send_expo_notifications(
            list(tokens),
            title,
            body,
            {
                'type': 'app_update',
                'version': version,
                'ios_url': latest.ios_url if latest else '',
                'android_url': latest.android_url if latest else '',
            }
        )
        
        # Enregistrer la notification
        PushNotification.objects.create(
            title=title,
            body=body,
            notification_type='app_update',
            data={'version': version},
            sent_to_count=sent_count,
        )
        
        return Response({
            'success': True,
            'message': f'Notifications envoyées à {sent_count} appareils',
            'sent_count': sent_count,
        })
    
    def _send_expo_notifications(self, tokens, title, body, data):
        """Envoie des notifications push via l'API Expo"""
        EXPO_PUSH_URL = 'https://exp.host/--/api/v2/push/send'
        
        messages = []
        for token in tokens:
            if token.startswith('ExponentPushToken'):
                messages.append({
                    'to': token,
                    'sound': 'default',
                    'title': title,
                    'body': body,
                    'data': data,
                    'priority': 'high',
                })
        
        if not messages:
            return 0
        
        try:
            # Envoyer par lots de 100
            sent_count = 0
            for i in range(0, len(messages), 100):
                batch = messages[i:i+100]
                response = requests.post(
                    EXPO_PUSH_URL,
                    json=batch,
                    headers={
                        'Accept': 'application/json',
                        'Content-Type': 'application/json',
                    }
                )
                if response.status_code == 200:
                    sent_count += len(batch)
            
            return sent_count
        except Exception as e:
            print(f"Erreur envoi notifications: {e}")
            return 0
