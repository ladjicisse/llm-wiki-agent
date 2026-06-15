# Architecture

## Objectif

Le projet implémente un wiki persistant maintenu par un LLM. Au lieu de
répondre directement depuis les fichiers bruts à chaque requête, le pipeline
d'ingestion compile les documents bruts en pages Markdown durables. Ces pages
deviennent ensuite la surface de connaissance utilisée par la CLI et par
l'endpoint FastAPI de requête.

## Composants

```text
documents bruts
  -> étapes d'ingestion LangGraph
  -> pages wiki Markdown
  -> snapshot d'ingestion MinIO
  -> run de tracking MLflow
  -> run de pipeline ZenML
  -> surface de requête CLI et FastAPI
```

## Organisation Du Code Source

```text
app/agents/wiki_graph.py        Graphe d'ingestion et logique de mise à jour du wiki
app/api/main.py                 Application FastAPI
app/cli.py                      CLI Typer
app/core/config.py              Paramètres alimentés par l'environnement
app/core/llm.py                 Client Ollama LangChain
app/core/models.py              Modèles de données Pydantic
app/tools/wiki_fs.py            Helper de lecture/écriture des fichiers wiki
app/utils/wiki_utils.py         Helper de chargement des pages wiki
pipelines/ingestion_pipeline.py Pipeline ZenML d'ingestion
pipelines/lint_pipeline.py      Pipeline ZenML de lint du wiki
docker/api.Dockerfile           Image conteneur de l'API
docker/docker-compose.yml       Définition du service API local
```

## Dépendances D'Exécution

L'application attend des services externes pour le workflow complet :

- Ollama : inférence LLM.
- ZenML : orchestration des pipelines et métadonnées des runs.
- MLflow : tracking des expériences.
- MinIO : stockage objet pour les snapshots et artifacts.
- Qdrant : configuré pour de futurs travaux de baseline RAG.

L'API actuelle n'a pas besoin de ZenML pour répondre aux requêtes ; elle lit les
fichiers Markdown depuis `wiki/` et appelle le modèle Ollama configuré.

## Flux D'Ingestion

Le flux d'ingestion est implémenté dans `app/agents/wiki_graph.py` et encapsulé
par `pipelines/ingestion_pipeline.py`.

```text
load_document
  -> summarize_document
  -> identify_concepts
  -> update_wiki_page
  -> snapshot_minio
  -> track_mlflow
```

`run_ingestion_graph()` utilise LangGraph lorsqu'il est disponible. Si LangGraph
n'est pas installé, il bascule sur une exécution séquentielle.

## Flux De Requête

La requête CLI et la requête API utilisent le même schéma de base :

```text
charger les pages wiki
  -> construire le prompt depuis le contenu des pages
  -> invoquer Ollama
  -> retourner la réponse
```

L'implémentation actuelle de la requête est simple : elle lit toutes les pages
wiki dans un contexte unique tronqué. Elle n'utilise pas encore Qdrant ni de
récupération au niveau des pages.

