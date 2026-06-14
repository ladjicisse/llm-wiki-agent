from zenml import pipeline, step

from app.agents.wiki_graph import run_ingestion_graph
from app.core.config import settings


@step
def ingest_step() -> dict:
    final_state = run_ingestion_graph(source_path=settings.raw_dir)
    return final_state.model_dump()
    
@step
def log_result(result: dict) -> None:
    print(result.get("result", result))

@pipeline
def ingestion_pipeline():
    result = ingest_step()
    log_result(result)
