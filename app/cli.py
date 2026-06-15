import os
import textwrap
from typing import Optional

import typer
from rich.console import Console

from app.core.config import settings
from app.core.llm import get_llm
from app.tools.wiki_fs import WikiFileSystem
from pipelines.ingestion_pipeline import ingestion_pipeline
from pipelines.lint_pipeline import lint_pipeline

app = typer.Typer()
console = Console()


@app.command()
def ingest():
    console.print(f"[bold green]Starting ingestion...[/bold green]")
    ingestion_pipeline()
    console.print(f"[bold green]Ingestion completed.[/bold green]")

@app.command()
def query(question: str):
    console.print(f"[bold blue]Question:[/bold blue] {question}...")
    pages = _load_wiki_pages()
    prompt = _build_prompt(question, pages)
    answer = _invoke_llm(question, pages, prompt)
    
@app.command()
def lint():
    """
    Lint the wiki content.
    """
    console.print("[bold yellow]Starting wiki lint...[/bold yellow]")
    lint_pipeline()
    
    # The report is written to disk by the pipeline
    report_path = os.path.join(settings.data_dir, "wiki_lint_report.md")
    if os.path.exists(report_path):
        console.print(f"[bold green]Lint report generated:[/bold green] {report_path}")
        # Optionally display the report content
        try:
            with open(report_path, "r", encoding="utf-8") as fp:
                console.print("\n" + fp.read())
        except Exception as e:
            console.print(f"[yellow]Could not display report:[/yellow] {e}")
    else:
        console.print("[red]Lint completed but no report file was generated.[/red]")

def _invoke_llm(question, pages, prompt) -> Optional[str]:
    try:
        response = get_llm().invoke(prompt)
        content = getattr(response, "content", response)
        answer = str(content).strip()
        console.print(f"[green]Réponse:[/green] {answer}")
        return answer
    except Exception as exc:
        console.print(f"[red]LLM error:[/red] {exc}")
        # Fallback: simple keyword search in pages
        keywords = [w.lower() for w in question.split() if len(w) > 3]
        results = []
        for name, text in pages.items():
            lc = text.lower()
            if any(k in lc for k in keywords):
                results.append(name)
        if results:
            console.print(f"[yellow]Pages matching keywords:[/yellow] {', '.join(results)}")
        else:
            console.print("[yellow]No relevant pages found.[/yellow]")

def _build_prompt(question, pages):
    combined = "\n\n".join(pages.values())
    max_chars = 4000
    if len(combined) > max_chars:
        combined = combined[:max_chars]

    prompt = textwrap.dedent(f"""
    Voici le contenu des pages wiki (contexte):
    {combined}
    Question: {question}
    Réponds en français, de manière concise et précise, en citant la source si possible.
    """)
    
    return prompt

def _load_wiki_pages():
    wiki_fs = WikiFileSystem()

    # Load all wiki markdown files
    try:
        pages = {}
        for page in wiki_fs.list_pages(""):
            try:
                pages[page] = wiki_fs.load_page(page)
            except FileNotFoundError:
                continue
    except FileNotFoundError:
        console.print("[red]No wiki pages found. Run ingest first.[/red]")
        raise typer.Exit(code=1)
    return pages
    

if __name__ == "__main__":
    app()
