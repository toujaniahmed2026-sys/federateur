@echo off
setlocal enabledelayedexpansion
cd /d %~dp0

echo ========================================
echo  FinSight - lancement complet (tout-en-un)
echo ========================================

:: ------------------------------------------------------------------
:: 1. Environnement (.env)
:: ------------------------------------------------------------------
echo [1/6] Verification de l'environnement...
if not exist .env (
    echo .env absent -> creation a partir de .env.example
    copy .env.example .env >nul
    echo.
    echo ATTENTION : editez .env et renseignez OPENAI_API_KEY, puis relancez ce script.
    pause
    exit /b
)
echo .env OK

:: ------------------------------------------------------------------
:: 2. Dependes Python
:: ------------------------------------------------------------------
echo [2/6] Installation des dependances Python (requirements.txt)...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERREUR : echec de l'installation des dependances Python.
    pause
    exit /b
)
echo Dependes Python OK

:: ------------------------------------------------------------------
:: 3. Services infra (Qdrant + PostgreSQL) via Docker
:: ------------------------------------------------------------------
echo [3/6] Demarrage de Qdrant et PostgreSQL (Docker Compose)...
docker compose up -d --build qdrant db
if errorlevel 1 (
    echo ERREUR : echec du demarrage des services Docker. Verifiez que Docker Desktop est lance.
    pause
    exit /b
)
echo Services infra OK

:: ------------------------------------------------------------------
:: 4. Ingestion des documents (indexation Qdrant)
:: ------------------------------------------------------------------
echo [4/6] Indexation des rapports 10-K dans Qdrant...
docker compose run --rm --user root api python -m backend.app.ingest
if errorlevel 1 (
    echo ERREUR : echec de l'indexation.
    pause
    exit /b
)
echo Indexation OK

:: ------------------------------------------------------------------
:: 5. Lancement de la pile complète (API + frontend)
:: ------------------------------------------------------------------
echo [5/6] Lancement de l'API (port 8000) et du frontend (port 3000)...
docker compose up -d
if errorlevel 1 (
    echo ERREUR : echec du lancement de la pile.
    pause
    exit /b
)

:: ------------------------------------------------------------------
:: 6. Termine
:: ------------------------------------------------------------------
echo ========================================
echo  FinSight est lance !
echo  - API        : http://localhost:8000
echo  - Frontend   : http://localhost:3000
echo  - Documentation: http://localhost:8000/docs
echo ========================================
pause
