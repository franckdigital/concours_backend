"""Connexion par nom d'utilisateur, email ou téléphone, avec mot de passe ou code PIN."""
import re
from datetime import timedelta

from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .models import Utilisateur

NOM_UTILISATEUR = re.compile(r'[A-Za-z0-9._-]{3,30}')
CODE_PIN = re.compile(r'[0-9]{4}')
ESSAIS_PIN = 5
BLOCAGE_PIN = timedelta(minutes=15)
BLOCAGE_PIN_MAX = timedelta(hours=24)


class ConnexionRefusee(Exception):
    def __init__(self, message, statut=401):
        super().__init__(message)
        self.statut = statut


def normaliser_telephone(valeur):
    """« +225 07 12 34 56 78 » et « 07.12.34.56.78 » donnent 0712345678 ; un numéro étranger garde son indicatif."""
    chiffres = re.sub(r'[^0-9]', '', str(valeur or ''))
    if chiffres.startswith('00'):
        chiffres = chiffres[2:]
    if len(chiffres) == 13 and chiffres.startswith('225'):
        chiffres = chiffres[3:]
    return chiffres


def comptes_du_telephone(valeur):
    numero = normaliser_telephone(valeur)
    if len(numero) < 8:
        return []
    # Les anciens numéros sont enregistrés tels qu'ils ont été saisis, avec ou sans espaces.
    candidats = Utilisateur.objects.filter(telephone__endswith=numero[-1])
    trouves = [pk for pk, tel in candidats.values_list('pk', 'telephone') if normaliser_telephone(tel) == numero]
    return list(Utilisateur.objects.filter(pk__in=trouves))


def trouver_comptes(identifiant):
    """Un seul compte, sauf si un ancien numéro de téléphone est partagé par plusieurs."""
    identifiant = str(identifiant or '').strip()
    if not identifiant:
        return []
    comptes = list(Utilisateur.objects.filter(Q(email__iexact=identifiant) | Q(username__iexact=identifiant)))
    return comptes or comptes_du_telephone(identifiant)


def erreur_nom_utilisateur(nom, sauf=None):
    if not NOM_UTILISATEUR.fullmatch(nom):
        return "3 à 30 caractères : lettres sans accent, chiffres, point, tiret ou souligné."
    if nom.isdigit():
        return "Le nom d'utilisateur doit contenir au moins une lettre."
    if Utilisateur.objects.filter(username__iexact=nom).exclude(pk=sauf).exists():
        return "Ce nom d'utilisateur est déjà pris."
    return None


def erreur_code_pin(pin):
    if not CODE_PIN.fullmatch(pin):
        return 'Le code PIN doit contenir exactement 4 chiffres.'
    if len(set(pin)) == 1 or pin in '0123456789' or pin in '9876543210':
        return 'Ce code est trop facile à deviner (chiffres identiques ou qui se suivent).'
    return None


def definir_code_pin(user, pin):
    user.code_pin = make_password(pin)
    user.pin_echecs = 0
    user.pin_bloque_jusqua = None


def connecter_par_mot_de_passe(identifiant, mot_de_passe):
    comptes = [c for c in trouver_comptes(identifiant) if c.check_password(mot_de_passe)]
    if not comptes:
        raise ConnexionRefusee('Identifiant ou mot de passe incorrect.')
    if len(comptes) > 1:
        raise ConnexionRefusee('Ce numéro est lié à plusieurs comptes : connectez-vous avec votre email.')
    user = comptes[0]
    if not user.is_active:
        raise ConnexionRefusee('Ce compte est désactivé.', 403)
    if user.pin_echecs:
        user.pin_echecs, user.pin_bloque_jusqua = 0, None
        user.save(update_fields=['pin_echecs', 'pin_bloque_jusqua'])
    return user


def connecter_par_code_pin(identifiant, pin):
    """4 chiffres se devinent vite : tous les 5 échecs, le code est bloqué 15 min, puis 30, 60… jusqu'à 24 h."""
    comptes = trouver_comptes(identifiant)
    if len(comptes) > 1:
        raise ConnexionRefusee('Ce numéro est lié à plusieurs comptes : connectez-vous avec votre email.')
    refus = ConnexionRefusee(
        "Identifiant ou code PIN incorrect. Si vous n'avez pas encore de code PIN, utilisez votre mot de passe.")
    # Un administrateur se connecte uniquement avec son mot de passe.
    if not comptes or not comptes[0].code_pin or comptes[0].is_admin or comptes[0].is_superuser:
        raise refus

    with transaction.atomic():
        user = Utilisateur.objects.select_for_update().get(pk=comptes[0].pk)
        maintenant = timezone.now()
        if user.pin_bloque_jusqua and user.pin_bloque_jusqua > maintenant:
            minutes = int((user.pin_bloque_jusqua - maintenant).total_seconds() // 60) + 1
            raise ConnexionRefusee(
                f'Trop de codes incorrects. Réessayez dans {minutes} min ou utilisez votre mot de passe.', 429)
        valide = check_password(pin, user.code_pin)
        if valide:
            user.pin_echecs, user.pin_bloque_jusqua = 0, None
        else:
            user.pin_echecs += 1
            if user.pin_echecs % ESSAIS_PIN == 0:
                palier = min(user.pin_echecs // ESSAIS_PIN - 1, 7)
                user.pin_bloque_jusqua = maintenant + min(BLOCAGE_PIN * 2 ** palier, BLOCAGE_PIN_MAX)
        user.save(update_fields=['pin_echecs', 'pin_bloque_jusqua'])
    if not valide:
        raise refus
    if not user.is_active:
        raise ConnexionRefusee('Ce compte est désactivé.', 403)
    return user
