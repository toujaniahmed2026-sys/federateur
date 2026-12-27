@echo off
cd /d %~dp0
if not exist .env (copy .env.example .env & echo Remplissez .env puis relancez. & pause & exit /b)
docker compose up -d --build qdrant db
docker compose build
docker compose run --rm --user root api python -m backend.app.ingest
docker compose up -d
echo http://localhost:3000
pause
