# FinSight : RAG hybride sur rapports financiers réels
PDF → découpage (enfant 1200 caractères, parent = page) → Qdrant (all-MiniLM-L6-v2) + BM25 → RRF → reranker → LLM → SSE → Next.js

## Lancer
Prérequis : Docker Desktop, environ 10 Go libres. Copier `.env.example` vers `.env`, puis `lancer.bat`.
Le premier lancement télécharge les modèles ; l’indexation sur CPU est longue.

## Tester et évaluer
    pip install -r requirements-dev.txt
    python -m pytest -q
    python -m eval.evaluate   # après indexation, avec Qdrant et la clé LLM

## Données
FinanceBench (Patronus AI), https://github.com/patronus-ai/financebench, CC BY-NC 4.0. Usage non commercial.

## Reste à faire
Ingress et manifests Qdrant/PostgreSQL pour K8s ; mypy ; Langfuse ; rapport technique et diapositives à rédiger ; Docker, frontend et évaluation non testés ; aucune métrique n’est encore mesurée.
