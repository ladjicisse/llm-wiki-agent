# API and Docker

## API Overview

The FastAPI application is defined in:

```text
app/api/main.py
```

It exposes:

```text
GET  /health
POST /query
```

The API reads pages from `wiki/`, builds a prompt, and calls the configured
Ollama model.

## Run Locally With Poetry

```bash
poetry run uvicorn app.api.main:app --host 0.0.0.0 --port 9010
```

Health check:

```bash
curl http://localhost:9010/health
```

Query:

```bash
curl -X POST http://localhost:9010/query \
  -H "Content-Type: application/json" \
  -d '{"question":"Quelle est la différence entre LLM Wiki et RAG ?"}'
```

## Response Shape

```json
{
  "question": "Quelle est la différence entre LLM Wiki et RAG ?",
  "answer": "...",
  "source_pages": ["rag.md", "llm-wiki.md"],
  "error": null
}
```

If the LLM call fails, the API returns an empty answer, keyword-matched
`source_pages`, and the error message.

## Dockerfile

The API Docker image is defined in:

```text
docker/api.Dockerfile
```

It:

- starts from `python:3.12-slim`
- installs Poetry
- installs production dependencies from `poetry.lock`
- copies `app/` and `pipelines/`
- creates `wiki`, `raw`, and `data`
- exposes port `9010`
- runs `uvicorn app.api.main:app`

Build manually:

```bash
docker build -f docker/api.Dockerfile -t llm-wiki-api:local .
```

Run manually:

```bash
docker run --rm -p 9010:9010 \
  --env-file .env \
  -v "$PWD/wiki:/app/wiki" \
  -v "$PWD/raw:/app/raw" \
  -v "$PWD/data:/app/data" \
  llm-wiki-api:local
```

## Docker Compose

Compose file:

```text
docker/docker-compose.yml
```

Start:

```bash
docker compose -f docker/docker-compose.yml up --build
```

Stop:

```bash
docker compose -f docker/docker-compose.yml down
```

The compose service mounts:

```text
../wiki -> /app/wiki
../raw  -> /app/raw
../data -> /app/data
```

This means the container uses the same local wiki files as the CLI.

## Healthcheck

The Dockerfile healthcheck calls:

```text
http://127.0.0.1:9010/health
```

Expected response:

```json
{"status":"ok"}
```

