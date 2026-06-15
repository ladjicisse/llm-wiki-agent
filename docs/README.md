# Documentation LLM Wiki Agent

LLM Wiki Agent construit et maintient une base de connaissances Markdown à
partir de documents bruts. Il utilise un LLM pour résumer les sources,
identifier les concepts, mettre à jour les pages wiki, exposer des endpoints de
requête et tracer les exécutions de pipeline avec ZenML, MLflow et MinIO.

## Carte De La Documentation

- [Architecture](architecture.md) : composants du système et flux de données.
- [Configuration](setup.md) : installation locale, configuration et premières commandes.
- [Pipeline D'Ingestion](ingestion-pipeline.md) : transformation d'un document brut en mise à jour wiki.
- [API Et Docker](api-and-docker.md) : service FastAPI, Dockerfile et usage de Docker Compose.
- [Pipeline De Lint](lint-pipeline.md) : contrôles qualité du wiki et génération du rapport.
- [Observabilité](observability.md) : intégration ZenML, MLflow et MinIO.
- [Dépannage](troubleshooting.md) : erreurs fréquentes et corrections.

## Démarrage Rapide

Installer les dépendances :

```bash
poetry install
```

Configurer `.env` à partir de `.env.exemple`, puis ingérer les documents bruts :

```bash
poetry run llm-wiki ingest
```

Interroger le wiki :

```bash
poetry run llm-wiki query "Quelle est la différence entre LLM Wiki et RAG ?"
```

Lancer le lint du wiki :

```bash
poetry run llm-wiki lint
```

Démarrer le conteneur API :

```bash
docker compose -f docker/docker-compose.yml up --build
```

Vérifier l'API :

```bash
curl http://localhost:9010/health
```

## Répertoires Principaux

```text
app/        Code applicatif Python
pipelines/  Pipelines ZenML
raw/        Documents sources bruts
wiki/       Pages wiki Markdown générées
data/       Rapports générés et artifacts locaux
docker/     Dockerfile et définitions Compose
docs/       Documentation du projet
```

