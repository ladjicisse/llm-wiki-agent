import json
import os
import re
import tempfile
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from rich.console import Console

from app.core.config import settings
from app.core.models import WikiState
from app.tools.wiki_fs import WikiFileSystem

console = Console()

SUPPORTED_EXTENSIONS = {".md", ".markdown", ".txt", ".pdf"}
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
}


def load_document(state: WikiState) -> dict[str, Any]:
    """Extract text from a raw file or every supported file in a directory."""
    if not state.source_path:
        raise ValueError("source_path is required for ingestion")

    source = Path(state.source_path)
    if not source.exists():
        raise FileNotFoundError(f"Raw source not found: {source}")

    documents = []
    paths = _iter_source_documents(source)
    for path in paths:
        text = _extract_text(path)
        if not text.strip():
            continue
        documents.append(
            {
                "path": str(path),
                "name": path.name,
                "stem": path.stem,
                "extension": path.suffix.lower(),
                "text": text,
                "chars": len(text),
            }
        )

    if not documents:
        raise ValueError(f"No supported raw documents found in {source}")

    raw_text = "\n\n".join(doc["text"] for doc in documents)
    return {
        "documents": documents,
        "raw_text": raw_text,
        "result": {
            **state.result,
            "source_path": str(source),
            "documents_loaded": len(documents),
            "loaded_at": _utc_now(),
        },
    }


def summarize_document(state: WikiState) -> dict[str, Any]:
    """Summarize all loaded documents, using the configured LLM when available."""
    documents = []
    summaries = []

    for document in state.documents:
        summary = _llm_summary(document["text"]) or _extractive_summary(document["text"])
        document_with_summary = {**document, "summary": summary}
        documents.append(document_with_summary)
        summaries.append(f"## {document['name']}\n\n{summary}")

    combined_summary = "\n\n".join(summaries)
    return {
        "documents": documents,
        "summary": combined_summary,
        "result": {**state.result, "summaries_created": len(summaries)},
    }


def identify_concepts(state: WikiState) -> dict[str, Any]:
    """Identify concepts to use as target wiki pages."""
    concept_source = state.raw_text or state.summary or ""
    llm_concepts = _llm_concepts(concept_source)
    concepts = llm_concepts or _keyword_concepts(concept_source)
    target_pages = [_slugify(concept) + ".md" for concept in concepts]

    return {
        "concepts": concepts,
        "target_pages": target_pages,
        "result": {**state.result, "concepts_identified": len(concepts)},
    }


def update_wiki_page(state: WikiState) -> dict[str, Any]:
    """Create or append wiki pages for each identified concept."""
    wiki_fs = WikiFileSystem()
    patches = {}
    documents = state.documents or []
    concepts = _concepts_to_update(
        wiki_fs,
        documents,
        state.concepts or [_concept_from_source(state.source_path or "document")],
    )

    for concept in concepts:
        page = _slugify(concept) + ".md"
        current = _load_existing_page(wiki_fs, page)
        content = _render_wiki_update(concept, current, documents, concepts)
        wiki_fs.save_page(page, content)
        patches[page] = {
            "concept": concept,
            "previous_chars": len(current),
            "updated_chars": len(content),
        }

    return {
        "target_pages": list(patches.keys()),
        "patches": patches,
        "result": {**state.result, "wiki_pages_updated": len(patches)},
    }


def _concepts_to_update(
    wiki_fs: WikiFileSystem,
    documents: list[dict[str, Any]],
    concepts: list[str],
) -> list[str]:
    """Update new concepts plus existing concept pages that match the source."""
    selected = _dedupe_concepts(concepts)
    text = "\n\n".join(document["text"] for document in documents)

    for page in _existing_wiki_pages(wiki_fs):
        concept = _concept_from_page(page)
        if concept and _concept_excerpts(concept, text, max_sentences=1):
            selected.append(concept)

    return _dedupe_concepts(selected)


def _existing_wiki_pages(wiki_fs: WikiFileSystem) -> list[str]:
    try:
        return sorted(wiki_fs.list_pages(""))
    except FileNotFoundError:
        return []


def _concept_from_page(page: str) -> str:
    return Path(page).stem.replace("-", " ").replace("_", " ").title()


def _dedupe_concepts(concepts: list[str]) -> list[str]:
    deduped = []
    seen = set()
    for concept in concepts:
        key = _slugify(concept)
        if key and key not in seen:
            deduped.append(concept)
            seen.add(key)
    return deduped


def snapshot_minio(state: WikiState) -> dict[str, Any]:
    """Upload an ingestion snapshot to MinIO when configured and reachable."""
    snapshot = _state_snapshot(state)
    object_name = f"ingestion/{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}.json"

    try:
        from minio import Minio
        from urllib3 import PoolManager, Timeout

        client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
            http_client=PoolManager(
                timeout=Timeout(connect=2.0, read=2.0),
                retries=False,
            ),
        )
        if not client.bucket_exists(settings.minio_bucket):
            client.make_bucket(settings.minio_bucket)

        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".json", delete=False) as fp:
            json.dump(snapshot, fp, ensure_ascii=False, indent=2)
            temp_path = fp.name

        client.fput_object(
            settings.minio_bucket,
            object_name,
            temp_path,
            content_type="application/json",
        )
        os.unlink(temp_path)
        snapshot_uri = f"minio://{settings.minio_bucket}/{object_name}"
        result = {**state.result, "snapshot_uri": snapshot_uri, "snapshot_status": "uploaded"}
    except Exception as exc:
        result = {
            **state.result,
            "snapshot_status": "skipped",
            "snapshot_error": str(exc),
        }

    return {"result": result}


def track_mlflow(state: WikiState) -> dict[str, Any]:
    """Track ingestion metadata and artifacts in MLflow when available."""
    try:
        os.environ.setdefault("MLFLOW_HTTP_REQUEST_TIMEOUT", "2")
        os.environ.setdefault("MLFLOW_HTTP_REQUEST_MAX_RETRIES", "0")

        import mlflow

        if settings.mlflow_tracking_uri:
            mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
        mlflow.set_experiment(settings.mlflow_experiment_name)

        with mlflow.start_run(run_name="ingest-wiki-document") as run:
            mlflow.log_param("source_path", state.source_path)
            mlflow.log_metric("documents_loaded", len(state.documents))
            mlflow.log_metric("concepts_identified", len(state.concepts))
            mlflow.log_metric("wiki_pages_updated", len(state.patches))
            mlflow.log_dict(_state_snapshot(state), "ingestion_snapshot.json")
            run_id = run.info.run_id

        result = {**state.result, "mlflow_status": "logged", "mlflow_run_id": run_id}
    except Exception as exc:
        result = {
            **state.result,
            "mlflow_status": "skipped",
            "mlflow_error": str(exc),
        }

    return {"result": result}


def run_ingestion_graph(source_path: str) -> WikiState:
    """Run raw document ingestion through LangGraph, with a sequential fallback."""
    initial_state = WikiState(source_path=source_path)
    try:
        from langgraph.graph import END, START, StateGraph

        graph = StateGraph(WikiState)
        graph.add_node("load_document", load_document)
        graph.add_node("summarize_document", summarize_document)
        graph.add_node("identify_concepts", identify_concepts)
        graph.add_node("update_wiki_page", update_wiki_page)
        graph.add_node("snapshot_minio", snapshot_minio)
        graph.add_node("track_mlflow", track_mlflow)

        graph.add_edge(START, "load_document")
        graph.add_edge("load_document", "summarize_document")
        graph.add_edge("summarize_document", "identify_concepts")
        graph.add_edge("identify_concepts", "update_wiki_page")
        graph.add_edge("update_wiki_page", "snapshot_minio")
        graph.add_edge("snapshot_minio", "track_mlflow")
        graph.add_edge("track_mlflow", END)

        final_state = graph.compile().invoke(initial_state)
        return final_state if isinstance(final_state, WikiState) else WikiState(**final_state)
    except ImportError:
        console.print("[yellow]LangGraph is not installed; running ingestion sequentially.[/yellow]")
        return _run_sequential(initial_state)


def _run_sequential(state: WikiState) -> WikiState:
    for step in (
        load_document,
        summarize_document,
        identify_concepts,
        update_wiki_page,
        snapshot_minio,
        track_mlflow,
    ):
        state = state.model_copy(update=step(state))
    return state


def _iter_source_documents(source: Path) -> list[Path]:
    if source.is_file():
        return [source] if source.suffix.lower() in SUPPORTED_EXTENSIONS else []
    return sorted(
        path
        for path in source.rglob("*")
        if path.is_file()
        and path.suffix.lower() in SUPPORTED_EXTENSIONS
        and "ingested" not in path.parts
    )


def _extract_text(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        return _extract_pdf_text(path)
    return path.read_text(encoding="utf-8")


def _extract_pdf_text(path: Path) -> str:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(page.strip() for page in pages if page.strip())


def _llm_summary(text: str) -> str | None:
    prompt = (
        "Résume ce document en français en 5 à 8 phrases. "
        "Conserve les faits, les acteurs, les technologies et les enjeux clés.\n\n"
        f"{_truncate(text)}"
    )
    return _invoke_llm(prompt)


def _llm_concepts(text: str) -> list[str]:
    prompt = (
        "Identifie 5 à 8 concepts wiki à partir du texte suivant. "
        "Réponds uniquement avec une liste JSON de chaînes courtes, sans markdown.\n\n"
        f"{_truncate(text)}"
    )
    response = _invoke_llm(prompt)
    if not response:
        return []

    try:
        parsed = json.loads(_strip_code_fences(response))
        if isinstance(parsed, list):
            return _clean_concepts(parsed)
    except json.JSONDecodeError:
        pass

    return _clean_concepts(re.split(r"[\n,;]+", response))


def _invoke_llm(prompt: str) -> str | None:
    try:
        from app.core.llm import get_llm

        response = get_llm().invoke(prompt)
        content = getattr(response, "content", response)
        return str(content).strip() or None
    except Exception as exc:
        console.print(f"[yellow]LLM step skipped:[/yellow] {exc}")
        return None


def _extractive_summary(text: str, max_sentences: int = 6) -> str:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    useful = [sentence.strip() for sentence in sentences if sentence.strip()]
    if not useful:
        return ""
    return " ".join(useful[:max_sentences])


def _keyword_concepts(text: str, limit: int = 8) -> list[str]:
    words = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ0-9-]{2,}", text.lower())
    counts = Counter(word for word in words if word not in STOPWORDS)
    concepts = [word.title() for word, _ in counts.most_common(limit)]
    return concepts or ["Document"]


def _clean_concepts(values: list[Any]) -> list[str]:
    concepts = []
    seen = set()
    for value in values:
        concept = re.sub(r"^[\s\-*\d.]+", "", str(value)).strip(" \t\r\n\"'")
        if not concept:
            continue
        key = concept.casefold()
        if key not in seen:
            concepts.append(concept)
            seen.add(key)
    return concepts[:8]


def _render_wiki_update(
    concept: str,
    current: str,
    documents: list[dict[str, Any]],
    concepts: list[str] | None = None,
) -> str:
    base_content = _base_page_content(concept, current)

    update_lines = [
        "",
        f"## Ingestion {datetime.now(UTC).strftime('%Y-%m-%d')}",
        "",
    ]
    for document in documents:
        note = _concept_note(concept, document)
        update_lines.extend(
            [
                f"### Source: {document['name']}",
                "",
                note,
                "",
            ]
        )

    related = _related_concepts(concept, concepts or [])
    if related:
        update_lines.extend(["### Concepts liés", "", ", ".join(related), ""])

    return base_content.rstrip() + "\n\n" + "\n".join(update_lines).rstrip() + "\n"


def _base_page_content(concept: str, current: str) -> str:
    """Keep curated page text, but replace generated ingestion sections."""
    existing = current.strip()
    if not existing:
        return f"# {concept}\n"

    if not existing.startswith("#"):
        existing = f"# {concept}\n\n{existing}"

    return re.split(r"\n## Ingestion \d{4}-\d{2}-\d{2}\b", existing, maxsplit=1)[0]


def _concept_note(concept: str, document: dict[str, Any]) -> str:
    excerpts = _concept_excerpts(concept, document["text"])
    fallback = _fallback_concept_note(concept, excerpts)
    llm_note = _llm_concept_note(concept, document, excerpts)
    return llm_note or fallback


def _llm_concept_note(
    concept: str,
    document: dict[str, Any],
    excerpts: list[str],
) -> str | None:
    if not excerpts:
        return None

    prompt = (
        "Tu mets à jour une page wiki dédiée à un seul concept.\n"
        f"Concept: {concept}\n"
        f"Source: {document['name']}\n\n"
        "À partir des extraits ci-dessous, écris en français 3 à 5 puces Markdown "
        "spécifiques à ce concept. N'inclus pas de titre. Ne résume pas tout le document. "
        "Si les extraits ne contiennent rien de substantiel sur ce concept, réponds exactement: "
        "Aucune information spécifique.\n\n"
        + "\n".join(f"- {excerpt}" for excerpt in excerpts)
    )
    response = _invoke_llm(prompt)
    if not response:
        return None

    note = _strip_code_fences(response).strip()
    if not note or "aucune information spécifique" in note.casefold():
        return None
    return note


def _fallback_concept_note(concept: str, excerpts: list[str]) -> str:
    if not excerpts:
        return (
            f"Aucune information spécifique sur **{concept}** n'a été trouvée dans cette source."
        )
    return "\n".join(f"- {excerpt}" for excerpt in excerpts)


def _concept_excerpts(concept: str, text: str, max_sentences: int = 5) -> list[str]:
    terms = _concept_terms(concept)
    if not terms:
        return []

    sentences = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+|\n{2,}", text.strip())
        if sentence.strip()
    ]
    scored = []
    concept_phrase = concept.casefold().replace("-", " ")
    for index, sentence in enumerate(sentences):
        normalized = re.sub(r"[^a-zA-Z0-9À-ÖØ-öø-ÿ]+", " ", sentence.casefold())
        score = sum(1 for term in terms if term in normalized)
        if concept_phrase in normalized:
            score += 3
        if score:
            scored.append((score, index, sentence))

    scored.sort(key=lambda item: (-item[0], item[1]))
    selected = sorted(scored[:max_sentences], key=lambda item: item[1])
    return [_trim_sentence(sentence) for _, _, sentence in selected]


def _concept_terms(concept: str) -> set[str]:
    raw_terms = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ0-9]{2,}", concept.casefold())
    terms = {term for term in raw_terms if term not in STOPWORDS}
    expanded = set(terms)
    for term in terms:
        if term.endswith("ing") and len(term) > 5:
            expanded.add(term[:-3])
        if term.endswith("s") and len(term) > 4:
            expanded.add(term[:-1])
    return expanded


def _trim_sentence(sentence: str, max_chars: int = 500) -> str:
    sentence = re.sub(r"\s+", " ", sentence).strip()
    if len(sentence) <= max_chars:
        return sentence
    return sentence[: max_chars - 1].rstrip() + "…"


def _related_concepts(concept: str, concepts: list[str]) -> list[str]:
    links = []
    concept_key = concept.casefold()
    for other in concepts:
        if other.casefold() == concept_key:
            continue
        links.append(f"[[{_slugify(other)}|{other}]]")
    return links[:5]


def _load_existing_page(wiki_fs: WikiFileSystem, page: str) -> str:
    try:
        return wiki_fs.load_page(page)
    except FileNotFoundError:
        return ""


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9À-ÖØ-öø-ÿ]+", "-", value.strip().lower())
    return slug.strip("-") or "document"


def _concept_from_source(source_path: str) -> str:
    return Path(source_path).stem.replace("-", " ").replace("_", " ").title()


def _truncate(text: str, max_chars: int = 12000) -> str:
    return text[:max_chars]


def _strip_code_fences(text: str) -> str:
    return re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()


def _state_snapshot(state: WikiState) -> dict[str, Any]:
    return {
        "source_path": state.source_path,
        "summary": state.summary,
        "concepts": state.concepts,
        "target_pages": state.target_pages,
        "patches": state.patches,
        "result": state.result,
        "created_at": _utc_now(),
    }


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()
