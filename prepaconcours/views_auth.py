from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .models import Utilisateur
import json
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """
    Endpoint de connexion pour Ma Caisse
    Compatible avec le format attendu par le frontend
    """
    try:
        logger.warning(f"DEBUG LOGIN: Request received - method={request.method}")
        logger.warning(f"DEBUG LOGIN: Content-Type: {request.content_type}")
        
        # Utiliser request.data (DRF) au lieu de json.loads(request.body)
        # request.data est plus fiable avec gunicorn et gère automatiquement le parsing
        data = request.data
        
        logger.warning(f"DEBUG LOGIN: Parsed data keys: {list(data.keys()) if data else 'empty'}")
        
        # Support both email and username fields for compatibility
        email = data.get('email') or data.get('username')
        password = data.get('password')
        
        logger.warning(f"DEBUG LOGIN: Identifier='{email}', Password provided={bool(password)}")
        
        if not email or not password:
            return Response({
                'error': 'Email/Username et mot de passe requis'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Recherche de l'utilisateur par email ou téléphone
        user = None
        
        try:
            user = Utilisateur.objects.get(email=email)
        except Utilisateur.DoesNotExist:
            pass
        
        if not user:
            try:
                user = Utilisateur.objects.get(telephone=email)
            except Utilisateur.DoesNotExist:
                pass
        
        if not user:
            logger.warning(f"DEBUG LOGIN: No user found for identifier: {email}")
            return Response({
                'error': 'Utilisateur non trouvé'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        logger.warning(f"DEBUG LOGIN: Found user: {user.email}, is_active={user.is_active}")
        logger.warning(f"DEBUG LOGIN: Has usable password: {user.has_usable_password()}")
        
        password_valid = user.check_password(password)
        logger.warning(f"DEBUG LOGIN: Password valid: {password_valid}")
        
        if not password_valid:
            return Response({
                'error': 'Identifiants incorrects'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        if not user.is_active:
            return Response({
                'error': 'Ce compte est désactivé'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Générer les tokens JWT
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)
        
        # Format de réponse compatible avec le frontend
        user_data = {
            'id': str(user.id),
            'username': user.email.split('@')[0],
            'email': user.email,
            'first_name': user.nom_complet.split(' ')[0] if user.nom_complet else '',
            'last_name': ' '.join(user.nom_complet.split(' ')[1:]) if user.nom_complet else '',
            'phone': user.telephone or '',
            'role': 'CUSTOMER',
            'country_of_residence': None,
            'country_of_origin': None,
            'is_verified': True,
            'email_verified': False,
            'phone_verified': False,
            'created_at': user.date_inscription.isoformat() if hasattr(user, 'date_inscription') else '',
            'updated_at': user.date_inscription.isoformat() if hasattr(user, 'date_inscription') else ''
        }
        
        logger.warning(f"DEBUG LOGIN: Success for {user.email}")
        
        return Response({
            'access': access_token,
            'refresh': refresh_token,
            'tokens': {
                'access': access_token,
                'refresh': refresh_token
            },
            'user': user_data
        }, status=status.HTTP_200_OK)
            
    except Exception as e:
        logger.error(f"DEBUG LOGIN: Exception: {type(e).__name__}: {str(e)}", exc_info=True)
        return Response({
            'error': f'Erreur serveur: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def profile_view(request):
    """
    Endpoint pour récupérer le profil utilisateur
    """
    if not request.user.is_authenticated:
        return Response({
            'error': 'Non authentifié'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    user = request.user
    user_data = {
        'id': str(user.id),
        'username': user.email.split('@')[0],
        'email': user.email,
        'first_name': user.nom_complet.split(' ')[0] if user.nom_complet else '',
        'last_name': ' '.join(user.nom_complet.split(' ')[1:]) if user.nom_complet else '',
        'phone': user.telephone or '',
        'role': 'CUSTOMER',
        'country_of_residence': None,
        'country_of_origin': None,
        'is_verified': True,
        'email_verified': False,
        'phone_verified': False,
        'created_at': user.date_creation.isoformat() if hasattr(user, 'date_creation') else '',
        'updated_at': user.date_creation.isoformat() if hasattr(user, 'date_creation') else ''
    }
    
    return Response(user_data, status=status.HTTP_200_OK)
