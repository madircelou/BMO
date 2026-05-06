# BMO — Gestion des Besoins en Main d'Œuvre

Application web Django pour la gestion des besoins en recrutement dans le secteur du transport.

---

## Table des matières

1. [Présentation](#présentation)
2. [Fonctionnalités](#fonctionnalités)
3. [Stack technique](#stack-technique)
4. [Prérequis](#prérequis)
5. [Installation rapide (Windows)](#installation-rapide-windows)
6. [Installation manuelle](#installation-manuelle)
7. [Configuration](#configuration)
8. [Structure du projet](#structure-du-projet)
9. [Comptes de test](#comptes-de-test)
10. [Utilisation](#utilisation)
11. [Déploiement](#déploiement)

---

## Présentation

BMO digitalise le processus de saisie, validation et suivi des besoins en main d'œuvre (recrutement de conducteurs) pour les entreprises de transport. L'application centralise les demandes, trace les validations et génère automatiquement des fiches de poste professionnelles.

---

## Fonctionnalités

### Gestion des demandes
- Création de demandes de recrutement (CDD / CDI / Intérim)
- Champs dynamiques adaptés au type de contrat
- Workflow : Brouillon → En attente → Validée / Rejetée
- Historique complet de chaque demande
- Notifications email automatiques

### Rôles utilisateurs
| Rôle | Permissions |
|------|-------------|
| **Manager** | Créer, modifier, soumettre des demandes |
| **Direction** | Valider ou rejeter les demandes |
| **Administrateur** | Gestion complète + admin Django |
| **Service RH** | Consultation et export |

### Documents
- Génération de fiches de poste au format **Word** (.docx)
- Génération de fiches de poste au format **PDF**

### Tableau de bord
- KPIs en temps réel (total, en attente, validées, rejetées)
- Taux de validation, délai moyen de traitement
- **Analytics avancés** avec Chart.js :
  - Évolution temporelle des demandes
  - Répartition par société, type de contrat, statut
  - Analyse des délais de traitement

### Outils supplémentaires
- **Benchmark salaires** : scraping Indeed/HelloWork pour comparer les conditions du marché
- **API France Travail** : recherche de candidats correspondant aux postes validés

---

## Stack technique

| Composant | Technologie |
|-----------|-------------|
| Backend | Django 4.2 + Python 3.10+ |
| Base de données | PostgreSQL 14+ |
| Frontend | Bootstrap 5 + Chart.js + Bootstrap Icons |
| Génération docs | python-docx + ReportLab |
| Scraping | BeautifulSoup4 + Requests |
| Authentification | Django Auth System |

---

## Prérequis

- **Python 3.10+** — [python.org](https://www.python.org/downloads/)
- **PostgreSQL 14+** — [postgresql.org](https://www.postgresql.org/download/)
- Git (optionnel mais recommandé)

---

## Installation rapide (Windows)

1. Téléchargez / clonez le projet dans `C:\Users\HP\Desktop\BMO`
2. Créez la base de données PostgreSQL (voir section [Configuration](#configuration))
3. Double-cliquez sur **`setup.bat`**
4. Suivez les instructions à l'écran

---

## Installation manuelle

```bash
# 1. Cloner ou décompresser le projet
cd C:\Users\HP\Desktop\BMO      # Windows
# ou
cd ~/BMO                         # Linux/macOS

# 2. Créer un environnement virtuel
python -m venv venv

# 3. Activer le venv
venv\Scripts\activate            # Windows
source venv/bin/activate         # Linux/macOS

# 4. Installer les dépendances
pip install -r requirements.txt

# 5. Configurer l'environnement
copy .env.example .env           # Windows
cp .env.example .env             # Linux/macOS
# Editez .env avec vos paramètres PostgreSQL

# 6. Appliquer les migrations
python manage.py migrate

# 7. Charger les données initiales
python manage.py loaddata fixtures/initial_data.json

# 8. Créer les utilisateurs de test
python scripts/create_superuser.py

# 9. Collecter les fichiers statiques
python manage.py collectstatic --noinput

# 10. Lancer le serveur
python manage.py runserver
```

---

## Configuration

Copiez `.env.example` en `.env` et renseignez les valeurs :

```env
# Base de données PostgreSQL (OBLIGATOIRE)
DB_NAME=bmo_db
DB_USER=bmo_user
DB_PASSWORD=votre_mot_de_passe
DB_HOST=localhost
DB_PORT=5432

# Clé secrète Django (générez-en une avec : python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
SECRET_KEY=votre-cle-secrete-longue

# Email (optionnel, désactivez en production si non configuré)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=votre@email.com
EMAIL_HOST_PASSWORD=votre_mot_de_passe_app

# API France Travail (optionnel)
FRANCE_TRAVAIL_CLIENT_ID=
FRANCE_TRAVAIL_CLIENT_SECRET=
```

### Créer la base de données PostgreSQL

```sql
-- Dans psql ou pgAdmin :
CREATE DATABASE bmo_db;
CREATE USER bmo_user WITH PASSWORD 'votre_mot_de_passe';
GRANT ALL PRIVILEGES ON DATABASE bmo_db TO bmo_user;
```

---

## Structure du projet

```
BMO/
├── bmo/                    # Configuration Django
│   ├── settings.py
│   ├── urls.py
│   ├── context_processors.py
│   └── wsgi.py
├── accounts/               # Gestion utilisateurs & authentification
├── demandes/               # Module principal (CRUD demandes)
├── dashboard/              # Tableau de bord + analytics
├── documents/              # Génération Word/PDF
├── scraping/               # Benchmark salaires (Indeed/HelloWork)
├── france_travail/         # Intégration API France Travail
├── templates/              # Templates HTML (Bootstrap 5)
│   ├── base.html
│   ├── accounts/
│   ├── dashboard/
│   ├── demandes/
│   ├── scraping/
│   └── france_travail/
├── static/
│   ├── css/bmo.css
│   └── js/bmo.js
├── fixtures/
│   └── initial_data.json   # Données initiales (sociétés, véhicules…)
├── scripts/
│   └── create_superuser.py
├── requirements.txt
├── .env.example
├── setup.bat               # Installation Windows
├── setup.sh                # Installation Linux/macOS
└── README.md
```

---

## Comptes de test

Après installation, les comptes suivants sont disponibles :

| Identifiant | Mot de passe | Rôle |
|-------------|--------------|------|
| `admin` | `admin123` | Administrateur |
| `manager1` | `demo1234` | Manager |
| `direction1` | `demo1234` | Direction |
| `rh1` | `demo1234` | Service RH |

- Interface principale : **http://127.0.0.1:8000**
- Admin Django : **http://127.0.0.1:8000/admin**

---

## Utilisation

### Créer une demande (Manager)
1. Connectez-vous avec `manager1 / demo1234`
2. Cliquez sur **"+ Nouvelle demande"**
3. Remplissez les informations (société, lieu, type de contrat…)
4. **"Enregistrer brouillon"** pour sauvegarder
5. **"Soumettre"** pour envoyer à la Direction

### Valider une demande (Direction)
1. Connectez-vous avec `direction1 / demo1234`
2. Les demandes en attente apparaissent dans le tableau de bord
3. Cliquez sur une demande → **"Valider"** ou **"Rejeter"**

### Générer une fiche de poste
- Sur la page de détail d'une demande, cliquez sur **"Télécharger Word"** ou **"Télécharger PDF"**

### Benchmark salaires
- Menu latéral → **"Benchmark marché"**
- Entrez le métier et la localisation
- Les données sont récupérées depuis les sites d'emploi

---

## Déploiement

Pour un déploiement en production :

```bash
# 1. Mettre DEBUG=False dans .env
# 2. Configurer ALLOWED_HOSTS
# 3. Utiliser gunicorn + nginx
pip install gunicorn
gunicorn bmo.wsgi:application --bind 0.0.0.0:8000

# 4. Configurer les variables d'environnement
# 5. Utiliser un serveur SMTP réel pour les emails
# 6. Configurer les sauvegardes PostgreSQL
```

---

## Licence

Projet développé dans le cadre d'un projet interne de modernisation des processus RH.

---

*BMO v1.0 — Janvier 2026*
