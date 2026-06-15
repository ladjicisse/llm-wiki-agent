# Lint Pipeline

## Command

```bash
poetry run llm-wiki lint
```

The CLI command calls `lint_pipeline()` from `pipelines/lint_pipeline.py`.

## Checks

The lint pipeline loads all Markdown wiki pages and runs:

```text
load_wiki_pages
  -> check_broken_links
  -> find_duplicate_pages
  -> find_orphan_concepts
  -> find_contradictions
  -> render_markdown_report
```

## Broken Links

Markdown links are scanned with:

```markdown
[label](target)
```

External `http`, `https`, and `mailto` links are ignored. Local links are
resolved against `settings.wiki_dir`.

## Duplicate Pages

Pages are normalized by removing Markdown syntax and whitespace differences.
Identical normalized content is reported as a duplicate group.

## Orphan Concepts

The pipeline extracts candidate terms from headings and body text, then reports
terms that are mentioned repeatedly but do not have a matching wiki page.

## Contradictions

Pages with enough term overlap are compared by the configured LLM. If the model
indicates a contradiction, it is included in the report.

## Report

The report is written to:

```text
data/wiki_lint_report.md
```

It includes:

- broken links
- duplicates
- contradictions
- orphan concepts

## Notes

Contradiction detection depends on Ollama. If the LLM is unavailable, the
pipeline silently skips contradiction candidates and continues with the other
checks.

