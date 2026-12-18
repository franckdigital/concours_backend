import logging

from django.db import IntegrityError
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .identification import (
    ConnexionRefusee, connecter_par_code_pin, connecter_par_mot_de_passe,
    definir_code_pin, erreur_code_pin, erreur_nom_utilisateur,
)

logger = logging.getLogger(__name__)


def donnees_compte(user):
    """Format attendu par l'application mobile et l'administration"""
    prenom, _, nom = (user.nom_complet or '').partition(' ')
    inscription = user.date_inscription.isoformat() if user.date_inscription else ''
    return {
        'id': str(user.id),
        'username': user.username or user.email.split('@')[0],
        'email': user.email,
        'first_name': prenom,
        'last_name': nom,
        'phone': user.telephone or '',
        'a_code_pin': bool(user.code_pin),
        'role': 'CUSTOMER',
        'country_of_residence': None,
        'country_of_origin': None,
        'is_verified': True,
        'email_verified': False,
        'phone_verified': False,
        'created_at': inscription,
        'updated_at': inscription,
    }


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """Identifiant (nom d'utilisateur, email ou téléphone) avec « password » ou « code_pin »"""
    identifiant = str(request.data.get('email') or request.data.get('username') or '')
    mot_de_passe = request.data.get('password')
    code_pin = request.data.get('code_pin')
    if not identifiant.strip() or not (mot_de_passe or code_pin):
        return Response({'error': 'Identifiant et mot de passe (ou code PIN) requis'},
                        status=status.HTTP_400_BAD_REQUEST)
    try:
        if mot_de_passe:
            user = connecter_par_mot_de_passe(identifiant, str(mot_de_passe))
        else:
            user = connecter_par_code_pin(identifiant, str(code_pin))
    except ConnexionRefusee as refus:
        return Response({'error': str(refus)}, status=refus.statut)
    except Exception:
        logger.exception('Erreur pendant la connexion')
        return Response({'error': 'Erreur du serveur, réessayez dans un instant.'},
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    refresh = RefreshToken.for_user(user)
    jetons = {'access': str(refresh.access_token), 'refresh': str(refresh)}
    return Response({**jetons, 'tokens': jetons, 'user': donnees_compte(user)})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def code_pin_view(request):
    """Définit ou change le code PIN (et le nom d'utilisateur) ; le mot de passe est exigé"""
    user = request.user
    pin = str(request.data.get('code_pin') or '')
    nom = str(request.data.get('username') or '').strip()
    erreurs = {}
    if not user.check_password(str(request.data.get('password') or '')):
        erreurs['password'] = ['Mot de passe incorrect.']
    if erreur := erreur_code_pin(pin):
        erreurs['code_pin'] = [erreur]
    if nom and (erreur := erreur_nom_utilisateur(nom, sauf=user.pk)):
        erreurs['username'] = [erreur]
    if erreurs:
        return Response(erreurs, status=status.HTTP_400_BAD_REQUEST)
    definir_code_pin(user, pin)
    if nom:
        user.username = nom
    try:
        user.save(update_fields=['code_pin', 'pin_echecs', 'pin_bloque_jusqua', 'username'])
    except IntegrityError:
        return Response({'username': ["Ce nom d'utilisateur est déjà pris."]}, status=status.HTTP_400_BAD_REQUEST)
    return Response({'detail': 'Votre code PIN est enregistré.', 'user': donnees_compte(user)})


@api_view(['GET'])
def profile_view(request):
    """Endpoint pour récupérer le profil utilisateur"""
    if not request.user.is_authenticated:
        return Response({'error': 'Non authentifié'}, status=status.HTTP_401_UNAUTHORIZED)
    return Response(donnees_compte(request.user))
