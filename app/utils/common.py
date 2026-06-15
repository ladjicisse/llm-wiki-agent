"""Shared constants and utilities used across multiple modules."""

import re
from collections import Counter

# Shared stopwords for text analysis (French and English)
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
    "with",
    "not",
    "have",
    "has",
    "would",
    "could",
    "should",
}

# Regex patterns for text processing
LINK_PATTERN = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
HEADING_PATTERN = re.compile(r"^\s*#+\s*(.+)$", re.MULTILINE)
WORD_PATTERN = re.compile(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9-]{3,}")


def slugify(value: str) -> str:
    """Convert a string into a URL-friendly slug."""
    cleaned = re.sub(r"[^a-zA-Z0-9À-ÿ]+", "-", value).strip("-_").lower()
    return cleaned


def extract_candidate_terms(text: str, max_results: int = 20) -> list[str]:
    """Extract candidate terms from text, prioritizing headings."""
    headings = HEADING_PATTERN.findall(text)
    candidates: Counter[str] = Counter()
    
    # Prioritize terms from headings
    for heading in headings:
        for term in WORD_PATTERN.findall(heading):
            normalized = term.lower()
            if normalized not in STOPWORDS:
                candidates[normalized] += 2

    # Then add terms from body
    for term in WORD_PATTERN.findall(text):
        normalized = term.lower()
        if normalized not in STOPWORDS:
            candidates[normalized] += 1

    return [term.title() for term, _ in candidates.most_common(max_results)]


def normalize_text(text: str) -> str:
    """Normalize text for comparison by removing markdown and special characters."""
    text = LINK_PATTERN.sub("", text)
    text = HEADING_PATTERN.sub("", text)
    text = re.sub(r"[`*_>#+\-]{1,}", " ", text)
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text


def term_overlap(text_a: str, text_b: str) -> int:
    """Count overlapping terms between two texts."""
    terms_a = {
        term
        for term in WORD_PATTERN.findall(text_a.lower())
        if term not in STOPWORDS
    }
    terms_b = {
        term
        for term in WORD_PATTERN.findall(text_b.lower())
        if term not in STOPWORDS
    }
    return len(terms_a & terms_b)
