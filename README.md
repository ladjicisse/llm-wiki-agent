# LLM Wiki Agent

A pattern for building personal knowledge bases using LLMs.

https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f

## Setup
```bash
python -m app ingest raw/articles/ladjicisse.md
python -m app query "Quelle est la différence entre LLM Wiki et RAG ?"
python -m app lint
```

## Pipelines

### 1. ingest_pipeline

But : transformer une source brute en connaissance structurée.
```txt
raw document
→ extraction texte
→ résumé
→ identification des concepts
→ mise à jour wiki
→ snapshot MinIO
→ tracking MLflow
```

### 2. lint_pipeline

But : maintenir la qualité du wiki.
```text
wiki markdown
→ liens cassés
→ doublons
→ contradictions
→ concepts orphelins
→ rapport markdown
```

### 3. eval_pipeline

But : mesurer la qualité des réponses.
```text
questions de test
→ réponse agent
→ jugement LLM-as-a-judge
→ score factualité / complétude / citations
→ log MLflow
```

### 4. rag_baseline_pipeline

But : comparer ton approche sans embeddings avec Qdrant.
```text
documents
→ chunks
→ embeddings
→ Qdrant
→ réponses RAG
→ comparaison avec LLM Wiki
```

## Flow complet
1. Tu ajoutes un article dans raw/articles/
2. ZenML lance ingest_pipeline
3. LangGraph analyse l’article
4. Le wiki markdown est mis à jour
5. MinIO stocke les artifacts
6. MLflow trace le run
7. FastAPI sert le Query Agent
8. OpenWebUI ou une UI custom interroge l’API


## Déploiement k3s

Services à ajouter :
```text
llm-wiki-api
llm-wiki-worker
llm-wiki-cron-ingest
```

Ingress:
```text
https://wiki-agent.ton-domaine.local
```
## MVP
```text
Phase 1
- LangGraph ingestion agent
- Markdown wiki local
- Ollama
- FastAPI query endpoint

Phase 2
- ZenML pipeline pour ingestion
- MinIO artifact store
- MLflow tracking

Phase 3
- Qdrant baseline
- évaluation comparative

Phase 4
- déploiement complet sur k3s
- vidéo YouTube / article technique
```