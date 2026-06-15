# Troubleshooting

## `zenml is not available`

Use Poetry:

```bash
poetry run zenml status
```

The system Python may not have ZenML installed. This project expects commands to
run through the Poetry environment.

## Python Version Warning

The project requires:

```text
>=3.12,<3.13
```

If Poetry says the active Python is unsupported, install Python 3.12 and let
Poetry select it:

```bash
poetry env use python3.12
poetry install
```

## ZenML Dashboard Shows No Logs

Possible causes:

- The run was cached and did not execute fresh steps.
- Step logs were disabled.
- The ZenML server cannot read the artifact store.

The current pipelines disable cache and enable logs. If the dashboard still
shows `Unable to locate credentials`, attach S3/MinIO credentials to the ZenML
artifact store.

## API Healthcheck Fails

Check the container:

```bash
docker compose -f docker/docker-compose.yml ps
docker compose -f docker/docker-compose.yml logs llm-wiki-api
```

Check that the service is listening on port `9010`:

```bash
curl http://localhost:9010/health
```

## API Query Returns `No wiki pages available`

The API reads from `WIKI_DIR`, which defaults to:

```text
wiki
```

If running in Docker, confirm the wiki directory is mounted:

```text
../wiki:/app/wiki
```

Then run ingestion:

```bash
poetry run llm-wiki ingest
```

## Ollama SSL Errors

For home-lab HTTPS with a custom certificate, set:

```text
OLLAMA_VERIFY_SSL=false
```

Then restart the API or rerun the CLI command.

## MinIO Snapshot Fails

Check:

```text
MINIO_ENDPOINT
MINIO_ACCESS_KEY
MINIO_SECRET_KEY
MINIO_SECURE
MINIO_BUCKET
```

The endpoint must point to the S3 API. If your MinIO browser console is
`https://minio.home.lab`, the S3 API may be a different host such as
`https://s3.home.lab`.

## Docker Build Fails at Poetry Install

The Dockerfile uses:

```bash
poetry install --only main --no-root --no-ansi
```

`--no-root` is intentional. The source is copied after dependency installation
so Docker can cache dependencies without needing the app package present during
the install layer.

## Generated Wiki Pages Look Too Similar

The ingestion renderer now writes concept-specific notes. If older pages still
look duplicated, rerun:

```bash
poetry run llm-wiki ingest
```

The current update step also repairs existing wiki pages that match source
concepts.

