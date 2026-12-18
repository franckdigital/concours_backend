"""Vérifie la clé et le mot de passe CinetPay du fichier .env : python test_cinetpay.py (aucun paiement n'est créé)"""
import os

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

if __name__ == '__main__':
    django.setup()
    from prepaconcours import cinetpay
    try:
        cinetpay.obtenir_jeton()
        print('Connexion CinetPay OK - mode', 'RÉEL' if cinetpay.mode_reel() else 'TEST (paiements fictifs)')
    except cinetpay.ErreurPaiement:
        print('ÉCHEC : vérifiez CINETPAY_API_KEY et CINETPAY_API_PASSWORD dans .env (détail ci-dessus)')
