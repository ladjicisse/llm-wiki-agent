# Observabilité

## ZenML

ZenML trace les runs de pipeline pour :

- `ingestion_pipeline`
- `lint_pipeline`

Commandes utiles :

```bash
poetry run zenml status
poetry run zenml stack list
poetry run zenml pipeline list
poetry run zenml pipeline runs list --pipeline_name contains:ingestion_pipeline --sort_by desc:created
```

La stack active attendue est :

```text
homelab-stack
  artifact_store: minio-store
  experiment_tracker: mlflow-tracker
  orchestrator: local-orchestrator
```

## Logs ZenML

Les logs de pipeline et d'étapes sont explicitement activés dans les pipelines
actuels :

```python
@step(enable_cache=False, enable_step_logs=True)
@pipeline(enable_cache=False, enable_pipeline_logs=True)
```

Si le dashboard affiche `Unable to locate credentials`, le serveur ZenML ne peut
pas lire les artifacts depuis l'artifact store S3/MinIO. Attachez des
identifiants à l'artifact store via un secret ZenML ou un service connector.

## MLflow

Le graphe d'ingestion journalise un run nommé :

```text
ingest-wiki-document
```

Il journalise :

- chemin source
- nombre de documents chargés
- nombre de concepts identifiés
- nombre de pages wiki mises à jour
- snapshot JSON d'ingestion

L'URI de tracking vient de :

```text
MLFLOW_TRACKING_URI
```

## MinIO

Le snapshot d'ingestion est envoyé vers :

```text
minio://<MINIO_BUCKET>/ingestion/<timestamp>.json
```

L'application utilise :

```text
MINIO_ENDPOINT
MINIO_ACCESS_KEY
MINIO_SECRET_KEY
MINIO_SECURE
MINIO_BUCKET
```

Pour les déploiements MinIO compatibles S3, l'endpoint doit être celui de l'API
S3, pas celui de la console web.

## Ollama

Les appels LLM utilisent `langchain-ollama` :

```text
OLLAMA_BASE_URL
OLLAMA_MODEL
OLLAMA_MODEL_TEMPERATURE
OLLAMA_VERIFY_SSL
```

Définissez `OLLAMA_VERIFY_SSL=false` pour les endpoints HTTPS de homelab qui
utilisent des certificats personnalisés ou auto-signés.

