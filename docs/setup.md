# Configuration

## Prérequis

- Python `>=3.12,<3.13`
- Poetry
- Docker, si vous exécutez le conteneur API
- Accès aux services configurés Ollama, ZenML, MLflow et MinIO

## Installer Les Dépendances

```bash
poetry install
```

Vérifier l'environnement Poetry :

```bash
poetry env info
poetry run python --version
```

## Configurer L'Environnement

Copier le fichier d'environnement d'exemple :

```bash
cp .env.exemple .env
```

Puis définir les valeurs adaptées à votre environnement :

```text
APP_ENV=local

OLLAMA_BASE_URL=https://ollama.home.lab
OLLAMA_MODEL=qwen3:8b
OLLAMA_MODEL_TEMPERATURE=0.7
OLLAMA_VERIFY_SSL=false

ZENML_SERVER_URL=https://zenml.home.lab

MLFLOW_TRACKING_URI=https://mlflow.home.lab
MLFLOW_EXPERIMENT_NAME=llm-wiki-agent

QDRANT_URL=https://qdrant.home.lab
QDRANT_COLLECTION=llm_wiki_baseline

MINIO_ENDPOINT=s3.home.lab
MINIO_ACCESS_KEY=...
MINIO_SECRET_KEY=...
MINIO_SECURE=true
MINIO_BUCKET=llm-wiki-artifacts

WIKI_DIR=wiki
RAW_DIR=raw
DATA_DIR=data
```

Ne commitez pas `.env`. Il contient des identifiants.

## Connexion ZenML

Se connecter au serveur ZenML :

```bash
poetry run zenml login https://zenml.home.lab
```

Vérifier la stack active :

```bash
poetry run zenml stack list
poetry run zenml stack describe homelab-stack
```

La stack attendue pour le workflow complet contient :

```text
artifact_store: minio-store
experiment_tracker: mlflow-tracker
orchestrator: local-orchestrator
```

## Première Ingestion

Placer des fichiers Markdown, texte ou PDF sous `raw/`, par exemple :

```text
raw/articles/example.md
```

Exécuter :

```bash
poetry run llm-wiki ingest
```

Résultat attendu :

- Les pages Markdown sont créées ou mises à jour dans `wiki/`.
- Un run ZenML apparaît pour `ingestion_pipeline`.
- Un snapshot est envoyé vers MinIO.
- Un run MLflow est journalisé.

## Requête

```bash
poetry run llm-wiki query "Quelle est la différence entre LLM Wiki et RAG ?"
```

## Lint

```bash
poetry run llm-wiki lint
```

Le rapport de lint est écrit dans :

```text
data/wiki_lint_report.md
```

