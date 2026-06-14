import typer
from rich.console import Console

from pipelines.ingestion_pipeline import run_ingestion_graph
from app.core.config import settings
from app.tools.wiki_fs import WikiFileSystem

app = typer.Typer()
console = Console()



@app.command()
def ingest(path: str):
    """
    Ingest data from the specified path.

    Args:
        path (str): The path to ingest data from.
    """
    console.print(f"[bold green]Ingesting:[/bold green] {path}...")
    
    final_state = run_ingestion_graph(path)
    console.print(final_state.result)

@app.command()
def query(question: str):
    """
    Query the data.

    Args:
        question (str): The question string.
    """
    console.print(f"[bold blue]Question:[/bold blue] {question}...")
    # Add your querying logic here
    pass

@app.command()
def lint():
    """
    Lint the codebase.
    """
    console.print("[bold yellow]Linting:[/bold yellow] the codebase...")
    # Add your linting logic here
    pass
    

if __name__ == "__main__":
    app()
