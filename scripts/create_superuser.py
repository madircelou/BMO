#!/usr/bin/env python
"""
Script de création du superuser de test BMO.
Usage : python scripts/create_superuser.py
"""
import os
import sys
import django

# Ajoute le répertoire racine au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bmo.settings')
django.setup()

from accounts.models import User

USERNAME = 'admin'
PASSWORD = 'admin123'
EMAIL    = 'admin@bmo.local'

if User.objects.filter(username=USERNAME).exists():
    print(f"[OK] Le superuser '{USERNAME}' existe déjà.")
else:
    User.objects.create_superuser(
        username=USERNAME,
        email=EMAIL,
        password=PASSWORD,
        first_name='Admin',
        last_name='BMO',
        role='ADMIN',
        actif=True,
    )
    print(f"[OK] Superuser créé : {USERNAME} / {PASSWORD}")

# Créer aussi des utilisateurs de démonstration
DEMO_USERS = [
    {'username': 'manager1', 'password': 'demo1234', 'email': 'manager1@bmo.local',
     'first_name': 'Jean', 'last_name': 'Dupont', 'role': 'MANAGER', 'service': 'Opérations'},
    {'username': 'direction1', 'password': 'demo1234', 'email': 'direction@bmo.local',
     'first_name': 'Marie', 'last_name': 'Martin', 'role': 'DIRECTION', 'service': 'Direction générale'},
    {'username': 'rh1', 'password': 'demo1234', 'email': 'rh@bmo.local',
     'first_name': 'Sophie', 'last_name': 'Bernard', 'role': 'RH', 'service': 'Ressources Humaines'},
]

for u in DEMO_USERS:
    if not User.objects.filter(username=u['username']).exists():
        User.objects.create_user(**u, actif=True)
        print(f"[OK] Utilisateur démo créé : {u['username']} / {u['password']}")
    else:
        print(f"[OK] Utilisateur '{u['username']}' existe déjà.")

print("\n✅ Configuration terminée !")
print("   Accès : http://127.0.0.1:8000")
print("   Admin Django : http://127.0.0.1:8000/admin")
