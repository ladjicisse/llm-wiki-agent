# Pipeline De Lint

## Commande

```bash
poetry run llm-wiki lint
```

La commande CLI appelle `lint_pipeline()` depuis `pipelines/lint_pipeline.py`.

## Vérifications

Le pipeline de lint charge toutes les pages wiki Markdown et exécute :

```text
load_wiki_pages
  -> check_broken_links
  -> find_duplicate_pages
  -> find_orphan_concepts
  -> find_contradictions
  -> render_markdown_report
```

## Liens Cassés

Les liens Markdown sont analysés avec :

```markdown
[label](target)
```

Les liens externes `http`, `https` et `mailto` sont ignorés. Les liens locaux
sont résolus par rapport à `settings.wiki_dir`.

## Pages Dupliquées

Les pages sont normalisées en retirant la syntaxe Markdown et les différences
d'espaces. Les contenus normalisés identiques sont signalés comme groupe de
doublons.

## Concepts Orphelins

Le pipeline extrait des termes candidats depuis les titres et le corps du texte,
puis signale les termes mentionnés plusieurs fois mais sans page wiki
correspondante.

## Contradictions

Les pages avec suffisamment de termes en commun sont comparées par le LLM
configuré. Si le modèle indique une contradiction, elle est incluse dans le
rapport.

## Rapport

Le rapport est écrit dans :

```text
data/wiki_lint_report.md
```

Il inclut :

- liens cassés
- doublons
- contradictions
- concepts orphelins

## Notes

La détection des contradictions dépend d'Ollama. Si le LLM est indisponible, le
pipeline ignore silencieusement les candidats à contradiction et poursuit les
autres vérifications.

