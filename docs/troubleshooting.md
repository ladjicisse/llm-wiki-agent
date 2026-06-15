# Dépannage

## `zenml is not available`

Utiliser Poetry :

```bash
poetry run zenml status
```

Le Python système peut ne pas avoir ZenML installé. Ce projet attend que les
commandes soient exécutées via l'environnement Poetry.

## Avertissement De Version Python

Le projet exige :

```text
>=3.12,<3.13
```

Si Poetry indique que le Python actif n'est pas supporté, installez Python 3.12
et laissez Poetry le sélectionner :

```bash
poetry env use python3.12
poetry install
```

## Le Dashboard ZenML N'Affiche Aucun Log

Causes possibles :

- Le run était mis en cache et n'a pas exécuté de nouvelles étapes.
- Les logs d'étapes étaient désactivés.
- Le serveur ZenML ne peut pas lire l'artifact store.

Les pipelines actuels désactivent le cache et activent les logs. Si le
dashboard affiche encore `Unable to locate credentials`, attachez les
identifiants S3/MinIO à l'artifact store ZenML.

## La Vérification De Santé De L'API Échoue

Vérifier le conteneur :

```bash
docker compose -f docker/docker-compose.yml ps
docker compose -f docker/docker-compose.yml logs llm-wiki-api
```

Vérifier que le service écoute sur le port `9010` :

```bash
curl http://localhost:9010/health
```

## La Requête API Retourne `No wiki pages available`

L'API lit depuis `WIKI_DIR`, qui vaut par défaut :

```text
wiki
```

En cas d'exécution avec Docker, vérifiez que le répertoire wiki est monté :

```text
../wiki:/app/wiki
```

Puis lancez l'ingestion :

```bash
poetry run llm-wiki ingest
```

## Erreurs SSL Ollama

Pour un endpoint HTTPS de homelab avec certificat personnalisé, définir :

```text
OLLAMA_VERIFY_SSL=false
```

Puis redémarrer l'API ou relancer la commande CLI.

## Le Snapshot MinIO Échoue

Vérifier :

```text
MINIO_ENDPOINT
MINIO_ACCESS_KEY
MINIO_SECRET_KEY
MINIO_SECURE
MINIO_BUCKET
```

L'endpoint doit pointer vers l'API S3. Si la console web MinIO est
`https://minio.home.lab`, l'API S3 peut être sur un autre host, par exemple
`https://s3.home.lab`.

## Le Build Docker Échoue Pendant L'Installation Poetry

Le Dockerfile utilise :

```bash
poetry install --only main --no-root --no-ansi
```

`--no-root` est intentionnel. Le code source est copié après l'installation des
dépendances afin que Docker puisse mettre les dépendances en cache sans avoir
besoin du package applicatif pendant cette couche d'installation.

## Les Pages Wiki Générées Se Ressemblent Trop

Le renderer d'ingestion écrit maintenant des notes spécifiques à chaque concept.
Si d'anciennes pages semblent encore dupliquées, relancez :

```bash
poetry run llm-wiki ingest
```

L'étape de mise à jour actuelle répare aussi les pages wiki existantes qui
correspondent aux concepts de la source.
