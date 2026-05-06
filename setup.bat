@echo off
title Installation BMO

echo.
echo  ============================
echo    INSTALLATION BMO v1.0
echo  ============================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python n'est pas installe ou pas dans le PATH.
    pause & exit /b 1
)
echo [OK] Python detecte.

REM --- Supprimer l'ancien venv si present ---
if exist "venv" (
    echo [INFO] Suppression de l'ancien environnement virtuel...
    rmdir /s /q venv
)

echo [INFO] Creation de l'environnement virtuel...
python -m venv venv
echo [OK] Environnement virtuel cree.

call venv\Scripts\activate.bat

echo [INFO] Mise a jour de pip...
python -m pip install --upgrade pip --quiet

echo [INFO] Installation des dependances (peut prendre quelques minutes)...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERREUR] Echec de l'installation des dependances.
    pause & exit /b 1
)
echo [OK] Dependances installees.

if not exist ".env" (
    copy .env.example .env >nul
    echo [OK] Fichier .env cree depuis .env.example
    echo [ATTENTION] Editez .env pour configurer votre base de donnees PostgreSQL.
) else (
    echo [OK] Fichier .env deja present.
)

echo [INFO] Application des migrations Django...
python manage.py migrate
if errorlevel 1 (
    echo [ERREUR] Echec des migrations. Verifiez la configuration PostgreSQL dans .env
    pause & exit /b 1
)
echo [OK] Migrations appliquees.

echo [INFO] Chargement des donnees initiales...
python manage.py loaddata fixtures/initial_data.json
echo [OK] Donnees initiales chargees.

echo [INFO] Creation du superuser et des utilisateurs de demo...
python scripts/create_superuser.py

echo [INFO] Collecte des fichiers statiques...
python manage.py collectstatic --noinput --clear >nul 2>&1
echo [OK] Fichiers statiques collectes.

echo.
echo  ============================
echo    INSTALLATION TERMINEE !
echo  ============================
echo.
echo   URL         : http://127.0.0.1:8000
echo   Admin Django: http://127.0.0.1:8000/admin
echo.
echo   Comptes de test :
echo     admin    / admin123   (Administrateur)
echo     manager1 / demo1234   (Manager)
echo     direction1 / demo1234 (Direction)
echo     rh1      / demo1234   (Service RH)
echo.

set /p LAUNCH="Lancer le serveur maintenant ? (O/N) : "
if /i "%LAUNCH%"=="O" (
    start http://127.0.0.1:8000
    python manage.py runserver
)

pause
