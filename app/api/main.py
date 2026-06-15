from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.core.llm import get_llm
from app.utils.wiki_utils import load_wiki_pages


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    question: str
    answer: str
    source_pages: list[str] = []
    error: Optional[str] = None


app = FastAPI(
    title="LLM Wiki Query API",
    version="0.1.0",
    description="FastAPI service for querying the wiki knowledge base through the configured LLM.",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest) -> QueryResponse:
    pages = load_wiki_pages()
    if not pages:
        raise HTTPException(status_code=404, detail="No wiki pages available for query.")

    prompt = _build_prompt(request.question, pages)
    try:
        answer = _invoke_llm(request.question, pages, prompt)
        return QueryResponse(question=request.question, answer=answer, source_pages=list(pages.keys()))
    except Exception as exc:
        fallback_pages = _keyword_fallback(request.question, pages)
        return QueryResponse(
            question=request.question,
            answer="",
            source_pages=fallback_pages,
            error=str(exc),
        )


def _build_prompt(question: str, pages: dict[str, str]) -> str:
    combined = "\n\n".join(pages.values())
    max_chars = 4000
    if len(combined) > max_chars:
        combined = combined[:max_chars]

    return (
        "Voici le contenu des pages wiki (contexte):\n"
        f"{combined}\n\n"
        f"Question: {question}\n"
        "Réponds en français, de manière concise et précise, en citant la source si possible."
    )


def _invoke_llm(question: str, pages: dict[str, str], prompt: str) -> str:
    response = get_llm().invoke(prompt)
    content = getattr(response, "content", response)
    answer = str(content).strip()
    if not answer:
        raise ValueError("LLM returned an empty response.")
    return answer


def _keyword_fallback(question: str, pages: dict[str, str]) -> list[str]:
    keywords = [word.lower() for word in question.split() if len(word) > 3]
    results = []
    for name, text in pages.items():
        lc = text.lower()
        if any(keyword in lc for keyword in keywords):
            results.append(name)
    return results
