#!/bin/bash
# ============================================================
#  BMO - Script d'installation Linux/macOS
# ============================================================
set -e

echo ""
echo " ============================"
echo "   INSTALLATION BMO v1.0"
echo " ============================"
echo ""

# Vérifier Python
if ! command -v python3 &>/dev/null; then
    echo "[ERREUR] python3 non trouvé. Installez Python 3.10+."
    exit 1
fi
echo "[OK] $(python3 --version)"

# Créer venv
if [ ! -d "venv" ]; then
    echo "[INFO] Création de l'environnement virtuel..."
    python3 -m venv venv
fi
source venv/bin/activate
echo "[OK] Environnement virtuel activé."

# Installer dépendances
echo "[INFO] Installation des dépendances..."
pip install -r requirements.txt -q
echo "[OK] Dépendances installées."

# .env
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "[OK] .env créé — pensez à configurer votre base PostgreSQL."
fi

# Migrations
echo "[INFO] Migrations Django..."
python manage.py migrate
echo "[OK] Migrations appliquées."

# Données initiales
echo "[INFO] Chargement des données initiales..."
python manage.py loaddata fixtures/initial_data.json
echo "[OK] Données chargées."

# Superuser
echo "[INFO] Création du superuser..."
python scripts/create_superuser.py

# Static
python manage.py collectstatic --noinput --clear >/dev/null 2>&1
echo "[OK] Fichiers statiques collectés."

echo ""
echo " ============================"
echo "   INSTALLATION TERMINÉE !"
echo " ============================"
echo ""
echo "  URL         : http://127.0.0.1:8000"
echo "  Admin Django: http://127.0.0.1:8000/admin"
echo ""
echo "  Comptes de test :"
echo "    admin    / admin123   (Administrateur)"
echo "    manager1 / demo1234   (Manager)"
echo "    direction1 / demo1234 (Direction)"
echo "    rh1      / demo1234   (Service RH)"
echo ""
read -p "Lancer le serveur maintenant ? (o/N) " LAUNCH
if [[ "$LAUNCH" =~ ^[oO]$ ]]; then
    python manage.py runserver
fi
