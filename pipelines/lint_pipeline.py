import json
import os
import re
import textwrap
from collections import Counter
from itertools import combinations
from pathlib import Path
from typing import Any

from zenml import pipeline, step

from app.core.config import settings
from app.core.llm import get_llm
from app.tools.wiki_fs import WikiFileSystem

STOPWORDS = {
    "avec",
    "dans",
    "des",
    "du",
    "elle",
    "est",
    "les",
    "leur",
    "mais",
    "mes",
    "par",
    "pas",
    "plus",
    "pour",
    "que",
    "qui",
    "sur",
    "the",
    "and",
    "for",
    "from",
    "this",
    "that",
    "une",
    "vous",
    "une",
    "with",
    "not",
    "have",
    "has",
    "would",
    "could",
    "should",
}

LINK_PATTERN = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
HEADING_PATTERN = re.compile(r"^\s*#+\s*(.+)$", re.MULTILINE)
WORD_PATTERN = re.compile(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9-]{3,}")


@step(enable_cache=False, enable_step_logs=True)
def load_wiki_pages() -> dict[str, str]:
    wiki_fs = WikiFileSystem()
    pages: dict[str, str] = {}

    for page in wiki_fs.list_pages(""):
        pages[page] = wiki_fs.load_page(page)

    return pages


@step(enable_cache=False, enable_step_logs=True)
def check_broken_links(pages: dict[str, str]) -> dict[str, Any]:
    broken_links: dict[str, list[str]] = {}

    for page, content in pages.items():
        for link in LINK_PATTERN.findall(content):
            normalized_link = link.strip()
            if not normalized_link or normalized_link.startswith("#"):
                continue
            if normalized_link.startswith("http://") or normalized_link.startswith("https://") or normalized_link.startswith("mailto:"):
                continue

            target = normalized_link.split("#", 1)[0]
            if not target:
                continue

            if target.endswith(".md"):
                candidate = os.path.normpath(os.path.join(settings.wiki_dir, target))
            else:
                candidate = os.path.normpath(os.path.join(settings.wiki_dir, f"{target}.md"))
            if not os.path.exists(candidate):
                broken_links.setdefault(page, []).append(link)

    return {"broken_links": broken_links}


@step(enable_cache=False, enable_step_logs=True)
def find_duplicate_pages(pages: dict[str, str]) -> dict[str, Any]:
    groups: dict[str, list[str]] = {}
    for page, content in pages.items():
        norm = _normalize_text(content)
        groups.setdefault(norm, []).append(page)

    duplicates = [files for files in groups.values() if len(files) > 1]
    return {"duplicates": duplicates}


@step(enable_cache=False, enable_step_logs=True)
def find_orphan_concepts(pages: dict[str, str]) -> dict[str, Any]:
    existing_slugs = { _slugify(Path(page).stem) for page in pages }
    mention_counts: Counter[str] = Counter()
    display_names: dict[str, str] = {}

    for content in pages.values():
        candidates = _extract_candidate_terms(content)
        for term in candidates:
            slug = _slugify(term)
            if slug and slug not in existing_slugs:
                mention_counts[slug] += 1
                display_names[slug] = term

    orphan_slugs = [slug for slug, count in mention_counts.items() if count > 1]
    orphans = [display_names[slug] for slug in sorted(orphan_slugs, key=lambda s: (-mention_counts[s], s))]

    return {"orphan_concepts": orphans, "orphan_counts": {slug: mention_counts[slug] for slug in orphan_slugs}}


@step(enable_cache=False, enable_step_logs=True)
def find_contradictions(pages: dict[str, str]) -> dict[str, Any]:
    if len(pages) < 2:
        return {"contradictions": []}

    page_items = list(pages.items())
    candidates: list[tuple[str, str, str]] = []

    for (page_a, content_a), (page_b, content_b) in combinations(page_items, 2):
        overlap = _term_overlap(content_a, content_b)
        if overlap >= 6:
            candidates.append((page_a, content_a, page_b))

    contradictions: list[dict[str, str]] = []
    for page_a, content_a, page_b in candidates[:5]:
        prompt = _build_contradiction_prompt(page_a, pages[page_a], page_b, pages[page_b])
        try:
            response = get_llm().invoke(prompt)
            content = getattr(response, "content", response)
            result_text = _strip_code_fences(str(content)).strip()
            truth = _contradiction_detected(result_text)
            if truth:
                contradictions.append({
                    "pages": [page_a, page_b],
                    "reason": result_text,
                })
        except Exception:
            continue

    return {"contradictions": contradictions}


@step(enable_cache=False, enable_step_logs=True)
def render_markdown_report(
    broken_links: dict[str, Any],
    duplicates: dict[str, Any],
    orphan_concepts: dict[str, Any],
    contradictions: dict[str, Any],
) -> dict[str, Any]:
    report_lines: list[str] = ["# Wiki Lint Report", ""]

    broken = broken_links.get("broken_links", {})
    report_lines.append(f"## Liens cassés ({len(broken)})")
    if broken:
        for page, targets in broken.items():
            report_lines.append(f"- **{page}**")
            for link in targets:
                report_lines.append(f"  - {link}")
    else:
        report_lines.append("Aucun lien cassé détecté.")
    report_lines.append("")

    duplicates_list = duplicates.get("duplicates", [])
    report_lines.append(f"## Doublons ({len(duplicates_list)})")
    if duplicates_list:
        for group in duplicates_list:
            report_lines.append(f"- Groupe: {', '.join(group)}")
    else:
        report_lines.append("Aucun doublon détecté.")
    report_lines.append("")

    contradictions_list = contradictions.get("contradictions", [])
    report_lines.append(f"## Contradictions ({len(contradictions_list)})")
    if contradictions_list:
        for item in contradictions_list:
            report_lines.append(f"- Pages: {', '.join(item['pages'])}")
            report_lines.append(f"  - Raison: {item['reason']}")
    else:
        report_lines.append("Aucune contradiction détectée.")
    report_lines.append("")

    orphan_list = orphan_concepts.get("orphan_concepts", [])
    report_lines.append(f"## Concepts orphelins ({len(orphan_list)})")
    if orphan_list:
        for concept in orphan_list:
            report_lines.append(f"- {concept}")
    else:
        report_lines.append("Aucun concept orphelin détecté.")
    report_lines.append("")

    report_lines.append("## Rapport Markdown")
    report_lines.append("")
    report_lines.append("Ce rapport décrit les vérifications appliquées au wiki. Utilisez-le pour corriger les problèmes détectés.")

    report_path = os.path.join(settings.data_dir, "wiki_lint_report.md")
    os.makedirs(settings.data_dir, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(report_lines))

    return {"report_path": report_path, "report_lines": report_lines}


@step(enable_cache=False, enable_step_logs=True)
def log_result(result: dict[str, Any]) -> None:
    print(json.dumps(result, indent=2, ensure_ascii=False))


@pipeline(enable_cache=False, enable_pipeline_logs=True)
def lint_pipeline():
    pages = load_wiki_pages()
    broken = check_broken_links(pages)
    duplicates = find_duplicate_pages(pages)
    orphan_concepts = find_orphan_concepts(pages)
    contradictions = find_contradictions(pages)
    report = render_markdown_report(broken, duplicates, orphan_concepts, contradictions)
    log_result(report)
    return report


def _normalize_text(text: str) -> str:
    text = LINK_PATTERN.sub("", text)
    text = HEADING_PATTERN.sub("", text)
    text = re.sub(r"[`*_>#+\-]{1,}", " ", text)
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text


def _slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9À-ÿ]+", "-", value).strip("-_").lower()
    return cleaned


def _extract_candidate_terms(text: str) -> list[str]:
    headings = HEADING_PATTERN.findall(text)
    candidates: Counter[str] = Counter()
    for heading in headings:
        for term in WORD_PATTERN.findall(heading):
            normalized = term.lower()
            if normalized not in STOPWORDS:
                candidates[normalized] += 2

    for term in WORD_PATTERN.findall(text):
        normalized = term.lower()
        if normalized not in STOPWORDS:
            candidates[normalized] += 1

    return [term.title() for term, _ in candidates.most_common(20)]


def _term_overlap(a: str, b: str) -> int:
    terms_a = {term for term in WORD_PATTERN.findall(a.lower()) if term not in STOPWORDS}
    terms_b = {term for term in WORD_PATTERN.findall(b.lower()) if term not in STOPWORDS}
    return len(terms_a & terms_b)


def _build_contradiction_prompt(page_a: str, content_a: str, page_b: str, content_b: str) -> str:
    excerpt_a = _excerpt(content_a)
    excerpt_b = _excerpt(content_b)
    return textwrap.dedent(f"""
    Tu es un assistant qualité wiki.
    Compare ces deux pages wiki et dis si elles contiennent des informations contradictoires.

    Page A: {page_a}
    {excerpt_a}

    Page B: {page_b}
    {excerpt_b}

    Réponds en français et donne une réponse structurée. Si tu détectes une contradiction, indique "Oui" et explique en une phrase. Sinon, indique "Non".
    """)


def _excerpt(text: str, max_chars: int = 800) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    return clean[:max_chars] + ("..." if len(clean) > max_chars else "")


def _strip_code_fences(text: str) -> str:
    return re.sub(r"```[\s\S]*?```", "", text).strip()


def _contradiction_detected(text: str) -> bool:
    normalized = text.lower()
    return "oui" in normalized and "non" not in normalized or "contradic" in normalized
