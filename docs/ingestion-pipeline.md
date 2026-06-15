# Ingestion Pipeline

## Command

```bash
poetry run llm-wiki ingest
```

The CLI command calls `ingestion_pipeline()` from
`pipelines/ingestion_pipeline.py`.

## Pipeline Definition

The ZenML pipeline has two steps:

```text
ingest_step
  -> log_result
```

`ingest_step` delegates the real work to:

```python
run_ingestion_graph(source_path=settings.raw_dir)
```

Caching is disabled so each command performs a fresh ingestion run and emits
fresh ZenML logs.

## Supported Raw Files

The ingestion graph supports:

- `.md`
- `.markdown`
- `.txt`
- `.pdf`

When `settings.raw_dir` points to a directory, the graph recursively scans for
supported files and skips paths containing `ingested`.

## Graph Steps

### 1. `load_document`

Reads raw documents and extracts text. PDF extraction uses `pypdf`.

Output includes:

- document path
- file name
- stem
- extension
- extracted text
- character count

### 2. `summarize_document`

Summarizes each document using Ollama through LangChain. If the LLM call fails,
it falls back to an extractive summary from the first sentences.

### 3. `identify_concepts`

Asks the LLM for 5 to 8 concept names. If the LLM call fails or returns invalid
JSON, it falls back to keyword extraction.

### 4. `update_wiki_page`

Creates or updates Markdown pages in `wiki/`.

The page update is concept-specific:

- It extracts source excerpts related to the target concept.
- It asks the LLM to write focused notes for that concept.
- It falls back to source excerpts if the LLM call fails.
- It updates existing matching wiki pages as well as newly identified concepts.
- It adds related concept links in Obsidian-style syntax.

The generated section looks like:

```markdown
## Ingestion 2026-06-15

### Source: source-file.md

- Concept-specific note.
- Another concept-specific note.

### Concepts liés

[[other-page|Other Page]], [[another-page|Another Page]]
```

Existing text before the generated `## Ingestion YYYY-MM-DD` section is
preserved. Generated ingestion sections are replaced on each run to avoid
duplicating stale content.

### 5. `snapshot_minio`

Writes an ingestion snapshot JSON and uploads it to MinIO:

```text
minio://<bucket>/ingestion/<timestamp>.json
```

The snapshot includes source path, summary, concepts, target pages, patches,
result metadata, and timestamp.

### 6. `track_mlflow`

Logs ingestion metadata to MLflow:

- `source_path`
- `documents_loaded`
- `concepts_identified`
- `wiki_pages_updated`
- `ingestion_snapshot.json`

## Common Output

The final result usually contains:

```text
source_path
documents_loaded
loaded_at
summaries_created
concepts_identified
wiki_pages_updated
snapshot_uri
snapshot_status
mlflow_status
mlflow_run_id
```

