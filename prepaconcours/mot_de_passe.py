"""Mot de passe oublié : un code à 6 chiffres envoyé par email, puis le nouveau mot de passe."""
import logging
import secrets
from datetime import timedelta
from html import escape

from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone, translation
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import CodeReinitialisation, Utilisateur
from .utils import send_email

logger = logging.getLogger(__name__)

VALIDITE = timedelta(minutes=30)
ESSAIS = 5
# Un code se devine d'autant mieux qu'on peut en demander beaucoup
ENTRE_DEUX_ENVOIS = timedelta(seconds=60)
ENVOIS_PAR_JOUR = 8

CODE_REFUSE = 'Code incorrect ou expiré. Vérifiez le dernier email reçu, ou demandez un nouveau code.'


def _compte(email):
    email = str(email or '').strip()
    return Utilisateur.objects.filter(email__iexact=email, is_active=True).first() if email else None


def _page(titre, nom, corps):
    """Email en tableaux et styles en ligne : les messageries ignorent le reste"""
    return f"""<!DOCTYPE html><html lang="fr"><body style="margin:0;padding:0;background:#F3F5F9;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F3F5F9;"><tr><td align="center" style="padding:24px 12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;background:#ffffff;border-radius:20px;overflow:hidden;font-family:Arial,Helvetica,sans-serif;">
<tr><td align="center" style="background:#ff6600;padding:28px 24px;color:#ffffff;">
<div style="font-size:15px;font-weight:bold;">Prépa Concours CI</div>
<div style="font-size:24px;line-height:31px;font-weight:bold;margin-top:6px;">{titre}</div></td></tr>
<tr><td style="padding:26px 24px 8px;color:#1F2937;font-size:16px;line-height:25px;">Bonjour {escape(nom)},{corps}</td></tr>
<tr><td align="center" style="padding:18px 24px 26px;color:#5B6577;font-size:13px;line-height:20px;">L'équipe Prépa Concours CI</td></tr>
</table></td></tr></table></body></html>"""


def _envoyer_code(user, code):
    minutes = int(VALIDITE.total_seconds() // 60)
    texte = f"""Bonjour {user.nom_complet},

Votre code pour choisir un nouveau mot de passe : {code}

Saisissez-le dans l'application Prépa Concours CI. Il est valable {minutes} minutes.

Ne donnez ce code à personne. Si vous n'avez rien demandé, ignorez cet email : votre mot de passe ne change pas.

L'équipe Prépa Concours CI"""
    corps = f"""
<p style="margin:14px 0;">Voici votre code pour choisir un nouveau mot de passe. Saisissez-le dans l'application.</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="background:#FFF1E6;border-radius:16px;padding:20px 10px;">
<div style="font-size:36px;line-height:44px;font-weight:bold;letter-spacing:8px;color:#B34700;">{code}</div>
<div style="font-size:14px;color:#5B6577;margin-top:4px;">Valable {minutes} minutes</div></td></tr></table>
<p style="margin:18px 0 0;font-size:14px;line-height:21px;color:#5B6577;">Ne donnez ce code à personne, même à notre équipe. Si vous n'avez rien demandé, ignorez cet email : votre mot de passe ne change pas.</p>"""
    send_email(f'{code} est votre code Prépa Concours CI', texte, [user.email],
               html_message=_page('Nouveau mot de passe', user.nom_complet, corps))


def _prevenir_du_changement(user):
    texte = f"""Bonjour {user.nom_complet},

Le mot de passe de votre compte Prépa Concours CI vient d'être changé.

Si ce n'est pas vous, choisissez tout de suite un nouveau mot de passe avec « Mot de passe oublié ? ».

L'équipe Prépa Concours CI"""
    corps = """
<p style="margin:14px 0;">Le mot de passe de votre compte vient d'être changé. Vous pouvez vous connecter avec le nouveau.</p>
<p style="margin:0;font-size:14px;line-height:21px;color:#5B6577;">Si ce n'est pas vous, choisissez tout de suite un nouveau mot de passe avec « Mot de passe oublié ? » dans l'application.</p>"""
    try:
        send_email('Votre mot de passe a été changé', texte, [user.email],
                   html_message=_page('Mot de passe changé', user.nom_complet, corps))
    except Exception:
        logger.exception('Email de confirmation non envoyé')  # le mot de passe, lui, est bien changé


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def demander_code(request):
    """{email} : envoie un code. La réponse est la même quand l'email n'a pas de compte."""
    email = str(request.data.get('email') or '').strip()
    if '@' not in email:
        return Response({'detail': 'Saisissez une adresse email valide.'}, status=status.HTTP_400_BAD_REQUEST)
    envoye = Response({'detail': 'Si un compte existe avec cet email, un code vient de lui être envoyé.'})
    user = _compte(email)
    if not user:
        return envoye

    maintenant = timezone.now()
    code = f'{secrets.randbelow(10 ** 6):06d}'
    with transaction.atomic():
        CodeReinitialisation.objects.get_or_create(utilisateur=user, defaults={'jour': maintenant})
        demande = CodeReinitialisation.objects.select_for_update().get(utilisateur=user)
        if demande.envoye_le and maintenant - demande.envoye_le < ENTRE_DEUX_ENVOIS:
            return envoye  # un code vient de partir, il reste valable
        if maintenant - demande.jour >= timedelta(days=1):
            demande.jour, demande.envois = maintenant, 0
        if demande.envois >= ENVOIS_PAR_JOUR:
            return Response({'detail': 'Trop de codes demandés. Réessayez demain ou écrivez au support.'},
                            status=status.HTTP_429_TOO_MANY_REQUESTS)
        demande.code, demande.essais = make_password(code), 0
        demande.envoye_le = maintenant
        demande.envois += 1
        demande.save()
    try:
        _envoyer_code(user, code)
    except Exception:
        logger.exception('Code de réinitialisation non envoyé')
        # Rien n'est parti : on peut redemander un code tout de suite
        CodeReinitialisation.objects.filter(pk=demande.pk).update(code='', envoye_le=None)
        return Response({'detail': "L'email n'a pas pu être envoyé. Réessayez dans quelques minutes."},
                        status=status.HTTP_503_SERVICE_UNAVAILABLE)
    return envoye


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def changer_mot_de_passe(request):
    """{email, code, new_password}"""
    refus = Response({'code': [CODE_REFUSE]}, status=status.HTTP_400_BAD_REQUEST)
    user = _compte(request.data.get('email'))
    if not user:
        return refus
    with transaction.atomic():
        demande = CodeReinitialisation.objects.select_for_update().filter(utilisateur=user).first()
        if (not demande or not demande.code or not demande.envoye_le or demande.essais >= ESSAIS
                or timezone.now() - demande.envoye_le > VALIDITE):
            return refus
        if not check_password(str(request.data.get('code') or '').strip(), demande.code):
            demande.essais += 1
            demande.save(update_fields=['essais'])
            return refus
        # Le code est bon : il reste valable si le mot de passe choisi est refusé
        nouveau = str(request.data.get('new_password') or '')
        with translation.override('fr'):
            try:
                validate_password(nouveau, user)
            except ValidationError as erreur:
                return Response({'new_password': [str(m) for m in erreur.messages]}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(nouveau)
        # La personne a prouvé son identité : un code PIN bloqué par trop d'essais est libéré
        user.pin_echecs, user.pin_bloque_jusqua = 0, None
        user.save(update_fields=['password', 'pin_echecs', 'pin_bloque_jusqua'])
        demande.code = ''
        demande.save(update_fields=['code'])
    _prevenir_du_changement(user)
    return Response({'detail': 'Votre mot de passe est changé.'})
