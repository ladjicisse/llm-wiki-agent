# API Et Docker

## Vue D'Ensemble De L'API

L'application FastAPI est définie dans :

```text
app/api/main.py
```

Elle expose :

```text
GET  /health
POST /query
```

L'API lit les pages depuis `wiki/`, construit un prompt et appelle le modèle
Ollama configuré.

## Exécution Locale Avec Poetry

```bash
poetry run uvicorn app.api.main:app --host 0.0.0.0 --port 9010
```

Vérification de santé :

```bash
curl http://localhost:9010/health
```

Requête :

```bash
curl -X POST http://localhost:9010/query \
  -H "Content-Type: application/json" \
  -d '{"question":"Quelle est la différence entre LLM Wiki et RAG ?"}'
```

## Format De Réponse

```json
{
  "question": "Quelle est la différence entre LLM Wiki et RAG ?",
  "answer": "...",
  "source_pages": ["rag.md", "llm-wiki.md"],
  "error": null
}
```

Si l'appel au LLM échoue, l'API retourne une réponse vide, des `source_pages`
trouvées par correspondance de mots-clés et le message d'erreur.

## Dockerfile

L'image Docker de l'API est définie dans :

```text
docker/api.Dockerfile
```

Elle :

- démarre depuis `python:3.12-slim`
- installe Poetry
- installe les dépendances de production depuis `poetry.lock`
- copie `app/` et `pipelines/`
- crée `wiki`, `raw` et `data`
- expose le port `9010`
- lance `uvicorn app.api.main:app`

Construire manuellement :

```bash
docker build -f docker/api.Dockerfile -t llm-wiki-api:local .
```

Exécuter manuellement :

```bash
docker run --rm -p 9010:9010 \
  --env-file .env \
  -v "$PWD/wiki:/app/wiki" \
  -v "$PWD/raw:/app/raw" \
  -v "$PWD/data:/app/data" \
  llm-wiki-api:local
```

## Docker Compose

Fichier Compose :

```text
docker/docker-compose.yml
```

Démarrer :

```bash
docker compose -f docker/docker-compose.yml up --build
```

Arrêter :

```bash
docker compose -f docker/docker-compose.yml down
```

Le service Compose monte :

```text
../wiki -> /app/wiki
../raw  -> /app/raw
../data -> /app/data
```

Cela signifie que le conteneur utilise les mêmes fichiers wiki locaux que la
CLI.

## Vérification De Santé

La vérification de santé du Dockerfile appelle :

```text
http://127.0.0.1:9010/health
```

Réponse attendue :

```json
{"status":"ok"}
```
