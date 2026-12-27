# Fiche de cadrage
**Persona** : analyste financier. **Douleur** : retrouver et vérifier un chiffre dans des 10-K de plus de cent pages.
**Données** : 5 rapports 10-K (AMD, American Express, Amcor, Boeing, PepsiCo) ; cible : tout FinanceBench.
**Métriques cibles** : Recall@10 ≥ 0,85 ; Faithfulness ≥ 0,85 ; Answer relevancy ≥ 0,80 ; TTFT < 800 ms.
**Risques** : tableaux mal extraits, erreurs de calcul du LLM, latence CPU du reranker.

## MoSCoW
- Must : ingestion, recherche hybride, reranking, SSE, citations, tests, CI.
- Should : évaluation Ragas, historique.
- Could : K8s, extraction fine des tableaux, cache Redis.
- Won’t : fine-tuning.

## Pitch (3 min)
Problème, puis architecture (README), puis métriques cibles et backlog.
