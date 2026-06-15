# Setup

## Requirements

- Python `>=3.12,<3.13`
- Poetry
- Docker, if running the API container
- Access to the configured Ollama, ZenML, MLflow, and MinIO services

## Install Dependencies

```bash
poetry install
```

Confirm the Poetry environment:

```bash
poetry env info
poetry run python --version
```

## Configure Environment

Copy the example environment file:

```bash
cp .env.exemple .env
```

Then set values for your environment:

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

Do not commit `.env`. It contains credentials.

## ZenML Login

Login to your ZenML server:

```bash
poetry run zenml login https://zenml.home.lab
```

Check the active stack:

```bash
poetry run zenml stack list
poetry run zenml stack describe homelab-stack
```

The expected stack for the full workflow has:

```text
artifact_store: minio-store
experiment_tracker: mlflow-tracker
orchestrator: local-orchestrator
```

## First Ingestion

Place Markdown, text, or PDF files under `raw/`, for example:

```text
raw/articles/example.md
```

Run:

```bash
poetry run llm-wiki ingest
```

Expected result:

- Markdown pages are created or updated in `wiki/`.
- A ZenML run appears for `ingestion_pipeline`.
- A snapshot is uploaded to MinIO.
- An MLflow run is logged.

## Query

```bash
poetry run llm-wiki query "Quelle est la différence entre LLM Wiki et RAG ?"
```

## Lint

```bash
poetry run llm-wiki lint
```

The lint report is written to:

```text
data/wiki_lint_report.md
```

