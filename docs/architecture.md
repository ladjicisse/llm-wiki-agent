# Architecture

## Purpose

The project implements a persistent LLM-maintained wiki. Instead of answering
directly from raw files every time, the ingestion pipeline compiles raw
documents into durable Markdown pages. Those pages then become the knowledge
surface used by the CLI and FastAPI query endpoint.

## Components

```text
raw documents
  -> LangGraph ingestion steps
  -> Markdown wiki pages
  -> MinIO ingestion snapshot
  -> MLflow tracking run
  -> ZenML pipeline run
  -> CLI and FastAPI query surface
```

## Source Code Layout

```text
app/agents/wiki_graph.py       Ingestion graph and wiki update logic
app/api/main.py                FastAPI app
app/cli.py                     Typer CLI
app/core/config.py             Environment-backed settings
app/core/llm.py                Ollama LangChain client
app/core/models.py             Pydantic data models
app/tools/wiki_fs.py           Wiki file read/write helper
app/utils/wiki_utils.py        Wiki page loading helper
pipelines/ingestion_pipeline.py ZenML ingestion pipeline
pipelines/lint_pipeline.py      ZenML wiki lint pipeline
docker/api.Dockerfile           API container image
docker/docker-compose.yml       Local API service definition
```

## Runtime Dependencies

The app expects external services for the full workflow:

- Ollama: LLM inference.
- ZenML: pipeline orchestration and run metadata.
- MLflow: experiment tracking.
- MinIO: object storage for snapshots and artifacts.
- Qdrant: configured for future RAG baseline work.

The current API does not require ZenML to answer queries; it reads Markdown files
from `wiki/` and calls the configured Ollama model.

## Ingestion Flow

The ingestion flow is implemented in `app/agents/wiki_graph.py` and wrapped by
`pipelines/ingestion_pipeline.py`.

```text
load_document
  -> summarize_document
  -> identify_concepts
  -> update_wiki_page
  -> snapshot_minio
  -> track_mlflow
```

`run_ingestion_graph()` uses LangGraph when available. If LangGraph is not
installed, it falls back to sequential execution.

## Query Flow

Both CLI query and API query use the same basic pattern:

```text
load wiki pages
  -> build prompt from page contents
  -> invoke Ollama
  -> return answer
```

The current query implementation is simple and reads all wiki pages into a
single truncated context. It does not yet use Qdrant or page-level retrieval.

