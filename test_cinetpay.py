#!/usr/bin/env python3
"""
Script de test pour vérifier la configuration CinetPay
"""
import os
import sys
import django

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.conf import settings
import requests
import json

def test_cinetpay_config():
    """Test la configuration CinetPay"""
    print("Test de la configuration CinetPay...")
    print(f"   API_KEY: {settings.CINETPAY_API_KEY[:10]}...")
    print(f"   SITE_ID: {settings.CINETPAY_SITE_ID}")
    print(f"   BASE_URL: https://api-checkout.cinetpay.com/v2")
    
    # Test simple pour vérifier si les clés sont valides
    test_data = {
        "apikey": settings.CINETPAY_API_KEY,
        "site_id": settings.CINETPAY_SITE_ID,
        "transaction_id": "TEST-123456789",
        "amount": 100,
        "currency": "XOF",
        "description": "Test configuration",
        "customer_name": "Test User",
        "customer_email": "test@example.com",
        "notify_url": "https://example.com/notify",
        "return_url": "https://example.com/return",
        "channels": "ALL"
    }
    
    try:
        response = requests.post(
            "https://api-checkout.cinetpay.com/v2/payment",
            json=test_data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('code') == '201':
                print("Configuration CinetPay valide!")
                return True
            else:
                print(f"Erreur CinetPay: {result.get('message', 'Erreur inconnue')}")
                return False
        else:
            print(f"Erreur HTTP: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"Exception: {str(e)}")
        return False

def check_database_plans():
    """Vérifie les plans d'abonnement dans la base"""
    try:
        from prepaconcours.models import Plan
        
        plans = Plan.objects.filter(est_actif=True)
        print(f"\nPlans d'abonnement actifs ({plans.count()}):")
        
        for plan in plans:
            print(f"   - {plan.nom} (ID: {plan.id}, Prix: {plan.prix} FCFA)")
        
        return plans.count() > 0
        
    except Exception as e:
        print(f"Erreur base de données: {str(e)}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("TEST DE CONFIGURATION CINETPAY")
    print("=" * 50)
    
    # Test configuration
    config_ok = test_cinetpay_config()
    
    # Test base de données
    print("\n" + "=" * 50)
    print("VERIFICATION BASE DE DONNEES")
    print("=" * 50)
    db_ok = check_database_plans()
    
    # Résumé
    print("\n" + "=" * 50)
    print("RESUME")
    print("=" * 50)
    print(f"Configuration CinetPay: {'OK' if config_ok else 'ERREUR'}")
    print(f"Base de données: {'OK' if db_ok else 'ERREUR'}")
    
    if config_ok and db_ok:
        print("\nTout est prêt pour utiliser CinetPay!")
    else:
        print("\nDes problèmes doivent être résolus avant de continuer.")
