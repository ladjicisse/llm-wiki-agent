# Pipeline D'Ingestion

## Commande

```bash
poetry run llm-wiki ingest
```

La commande CLI appelle `ingestion_pipeline()` depuis
`pipelines/ingestion_pipeline.py`.

## Définition Du Pipeline

Le pipeline ZenML contient deux étapes :

```text
ingest_step
  -> log_result
```

`ingest_step` délègue le vrai travail à :

```python
run_ingestion_graph(source_path=settings.raw_dir)
```

Le cache est désactivé afin que chaque commande effectue une nouvelle ingestion
et émette de nouveaux logs ZenML.

## Fichiers Bruts Pris En Charge

Le graphe d'ingestion prend en charge :

- `.md`
- `.markdown`
- `.txt`
- `.pdf`

Lorsque `settings.raw_dir` pointe vers un répertoire, le graphe recherche
récursivement les fichiers compatibles et ignore les chemins contenant
`ingested`.

## Étapes Du Graphe

### 1. `load_document`

Lit les documents bruts et extrait le texte. L'extraction PDF utilise `pypdf`.

La sortie inclut :

- chemin du document
- nom du fichier
- stem
- extension
- texte extrait
- nombre de caractères

### 2. `summarize_document`

Résume chaque document avec Ollama via LangChain. Si l'appel au LLM échoue,
l'étape bascule sur un résumé extractif basé sur les premières phrases.

### 3. `identify_concepts`

Demande au LLM 5 à 8 noms de concepts. Si l'appel au LLM échoue ou retourne un
JSON invalide, l'étape bascule sur une extraction par mots-clés.

### 4. `update_wiki_page`

Crée ou met à jour des pages Markdown dans `wiki/`.

La mise à jour des pages est spécifique à chaque concept :

- Elle extrait les passages source liés au concept cible.
- Elle demande au LLM d'écrire des notes ciblées pour ce concept.
- Elle bascule sur les extraits source si l'appel au LLM échoue.
- Elle met à jour les pages wiki existantes correspondantes ainsi que les nouveaux concepts identifiés.
- Elle ajoute des liens vers les concepts liés avec la syntaxe Obsidian.

La section générée ressemble à ceci :

```markdown
## Ingestion 2026-06-15

### Source: source-file.md

- Note spécifique au concept.
- Autre note spécifique au concept.

### Concepts liés

[[other-page|Other Page]], [[another-page|Another Page]]
```

Le texte existant avant la section générée `## Ingestion YYYY-MM-DD` est
préservé. Les sections d'ingestion générées sont remplacées à chaque exécution
afin d'éviter la duplication de contenu obsolète.

### 5. `snapshot_minio`

Écrit un snapshot d'ingestion JSON et l'envoie vers MinIO :

```text
minio://<bucket>/ingestion/<timestamp>.json
```

Le snapshot inclut le chemin source, le résumé, les concepts, les pages cibles,
les patches, les métadonnées de résultat et l'horodatage.

### 6. `track_mlflow`

Journalise les métadonnées d'ingestion dans MLflow :

- `source_path`
- `documents_loaded`
- `concepts_identified`
- `wiki_pages_updated`
- `ingestion_snapshot.json`

## Sortie Courante

Le résultat final contient généralement :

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

