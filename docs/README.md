# LLM Wiki Agent Documentation

LLM Wiki Agent builds and maintains a Markdown knowledge base from raw documents.
It uses an LLM to summarize sources, identify concepts, update wiki pages, expose
query endpoints, and track pipeline runs through ZenML, MLflow, and MinIO.

## Documentation Map

- [Architecture](architecture.md): system components and data flow.
- [Setup](setup.md): local installation, configuration, and first commands.
- [Ingestion Pipeline](ingestion-pipeline.md): raw document to wiki update flow.
- [API and Docker](api-and-docker.md): FastAPI service, Dockerfile, and compose usage.
- [Lint Pipeline](lint-pipeline.md): wiki quality checks and report generation.
- [Observability](observability.md): ZenML, MLflow, and MinIO integration.
- [Troubleshooting](troubleshooting.md): common errors and fixes.

## Quick Start

Install dependencies:

```bash
poetry install
```

Configure `.env` from `.env.exemple`, then ingest raw documents:

```bash
poetry run llm-wiki ingest
```

Query the wiki:

```bash
poetry run llm-wiki query "Quelle est la différence entre LLM Wiki et RAG ?"
```

Run wiki lint:

```bash
poetry run llm-wiki lint
```

Start the API container:

```bash
docker compose -f docker/docker-compose.yml up --build
```

Check the API:

```bash
curl http://localhost:9010/health
```

## Main Directories

```text
app/        Python application code
pipelines/  ZenML pipelines
raw/        Raw source documents
wiki/       Generated Markdown wiki pages
data/       Generated reports and local artifacts
docker/     Dockerfile and compose definitions
docs/       Project documentation
```

