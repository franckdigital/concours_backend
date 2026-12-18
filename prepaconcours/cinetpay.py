"""
Client CinetPay (API v1). L'ancienne adresse api-checkout.cinetpay.com (API v2) ne répond plus.

1. POST /v1/oauth/login {api_key, api_password} -> access_token
2. POST /v1/payment -> payment_url, ouverte dans le navigateur du candidat
3. GET /v1/payment/{merchant_transaction_id} -> statut

Le statut d'un paiement est toujours redemandé à CinetPay : ni le retour du
navigateur ni le contenu du webhook ne suffisent à activer un abonnement.
"""
import logging

import requests
from django.conf import settings
from django.core.cache import cache

from .identification import normaliser_telephone

logger = logging.getLogger(__name__)

URL_TEST = 'https://api.cinetpay.net'
URL_REEL = 'https://api.cinetpay.co'
CLE_JETON = 'cinetpay_jeton'
STATUTS_ECHEC = ('FAILED', 'INSUFFICIENT_BALANCE', 'EXPIRED', 'CANCELED', 'CANCELLED')


class ErreurPaiement(Exception):
    """Message affichable au candidat ; le détail technique est dans les journaux."""


def mode_reel():
    return settings.CINETPAY_API_KEY.startswith('sk_live_')


def _appeler(methode, chemin, jeton=None, corps=None):
    entetes = {'Authorization': f'Bearer {jeton}'} if jeton else {}
    url = (URL_REEL if mode_reel() else URL_TEST) + chemin
    try:
        reponse = requests.request(methode, url, json=corps, headers=entetes, timeout=30)
        donnees = reponse.json()
    except (requests.exceptions.RequestException, ValueError) as erreur:
        logger.error('[CINETPAY] %s %s : %s', methode, chemin, erreur)
        raise ErreurPaiement('Le service de paiement ne répond pas. Réessayez dans quelques minutes.')
    if not isinstance(donnees, dict):
        logger.error('[CINETPAY] %s %s : réponse inattendue (HTTP %s)', methode, chemin, reponse.status_code)
        raise ErreurPaiement('Le service de paiement ne répond pas. Réessayez dans quelques minutes.')
    return donnees


def _raison(donnees):
    """Explication donnée par CinetPay, pour les journaux (jamais la réponse entière : elle peut contenir un jeton)"""
    return {cle: donnees.get(cle) for cle in ('code', 'status', 'description', 'message', 'details')}


def obtenir_jeton():
    if not settings.CINETPAY_API_KEY or not settings.CINETPAY_API_PASSWORD:
        logger.error('[CINETPAY] CINETPAY_API_KEY ou CINETPAY_API_PASSWORD absent du fichier .env')
        raise ErreurPaiement("Le paiement n'est pas encore disponible. Réessayez plus tard.")
    jeton = cache.get(CLE_JETON)
    if jeton:
        return jeton
    donnees = _appeler('POST', '/v1/oauth/login', corps={
        'api_key': settings.CINETPAY_API_KEY, 'api_password': settings.CINETPAY_API_PASSWORD,
    })
    jeton = donnees.get('access_token')
    if donnees.get('code') != 200 or not jeton:
        logger.error('[CINETPAY] Connexion refusée : %s', _raison(donnees))
        raise ErreurPaiement("Le paiement n'est pas encore disponible. Réessayez plus tard.")
    cache.set(CLE_JETON, jeton, min(max(int(donnees.get('expires_in') or 240) - 30, 60), 240))
    return jeton


def creer_paiement(transaction, telephone):
    """Demande une page de paiement à CinetPay et renvoie sa réponse (avec `payment_url`)."""
    numero = normaliser_telephone(telephone)
    if len(numero) != 10 or not numero.startswith('0'):
        raise ErreurPaiement('Ajoutez un numéro de téléphone ivoirien à 10 chiffres dans Profil > Paramètres, puis réessayez.')
    utilisateur = transaction.utilisateur
    prenom, _, nom = (utilisateur.nom_complet or 'Candidat').strip().partition(' ')
    retour = f'{settings.CINETPAY_RETURN_URL}?transaction_id={transaction.transaction_id}'
    donnees = _appeler('POST', '/v1/payment', obtenir_jeton(), {
        'currency': transaction.devise,
        'merchant_transaction_id': transaction.transaction_id,
        'amount': transaction.montant,
        'lang': 'fr',
        'designation': f'Abonnement {transaction.plan.nom} - Prépa Concours'[:120],
        'client_email': utilisateur.email,
        'client_phone_number': f'+225{numero}',
        'client_first_name': prenom or 'Candidat',
        'client_last_name': nom or prenom or 'Candidat',
        'direct_pay': False,
        'success_url': retour,
        'failed_url': retour,
        'notify_url': settings.CINETPAY_NOTIFY_URL,
    })
    if donnees.get('code') != 200 or not donnees.get('payment_url'):
        logger.error('[CINETPAY] Paiement %s refusé : %s', transaction.transaction_id, _raison(donnees))
        raise ErreurPaiement("Le paiement n'a pas pu être lancé. Réessayez ou contactez le support.")
    return donnees


def lire_statut(transaction_id):
    """Renvoie ('success' | 'failed' | 'pending', réponse de CinetPay)."""
    donnees = _appeler('GET', f'/v1/payment/{transaction_id}', obtenir_jeton())
    statut = str(donnees.get('status') or '').upper()
    if statut == 'SUCCESS':
        return 'success', donnees
    if statut in STATUTS_ECHEC:
        return 'failed', donnees
    logger.info('[CINETPAY] Paiement %s en attente : %s', transaction_id, _raison(donnees))
    return 'pending', donnees
