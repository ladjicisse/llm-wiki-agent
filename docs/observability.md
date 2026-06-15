# Observability

## ZenML

ZenML tracks pipeline runs for:

- `ingestion_pipeline`
- `lint_pipeline`

Useful commands:

```bash
poetry run zenml status
poetry run zenml stack list
poetry run zenml pipeline list
poetry run zenml pipeline runs list --pipeline_name contains:ingestion_pipeline --sort_by desc:created
```

The expected active stack is:

```text
homelab-stack
  artifact_store: minio-store
  experiment_tracker: mlflow-tracker
  orchestrator: local-orchestrator
```

## ZenML Logs

Pipeline and step logs are explicitly enabled in the current pipelines:

```python
@step(enable_cache=False, enable_step_logs=True)
@pipeline(enable_cache=False, enable_pipeline_logs=True)
```

If the dashboard shows `Unable to locate credentials`, the ZenML server cannot
read artifacts from the S3/MinIO artifact store. Attach credentials to the
artifact store through a ZenML secret or service connector.

## MLflow

The ingestion graph logs a run named:

```text
ingest-wiki-document
```

It logs:

- source path
- number of loaded documents
- number of identified concepts
- number of updated wiki pages
- ingestion snapshot JSON

The tracking URI comes from:

```text
MLFLOW_TRACKING_URI
```

## MinIO

The ingestion snapshot is uploaded to:

```text
minio://<MINIO_BUCKET>/ingestion/<timestamp>.json
```

The app uses:

```text
MINIO_ENDPOINT
MINIO_ACCESS_KEY
MINIO_SECRET_KEY
MINIO_SECURE
MINIO_BUCKET
```

For S3-compatible MinIO deployments, the endpoint should be the S3 API endpoint,
not the browser console endpoint.

## Ollama

LLM calls use `langchain-ollama`:

```text
OLLAMA_BASE_URL
OLLAMA_MODEL
OLLAMA_MODEL_TEMPERATURE
OLLAMA_VERIFY_SSL
```

Set `OLLAMA_VERIFY_SSL=false` for local home-lab HTTPS endpoints with custom or
self-signed certificates.

