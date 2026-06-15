from zenml import pipeline, step

from app.agents.wiki_graph import run_ingestion_graph
from app.core.config import settings
from app.utils.pipeline_utils import log_result


@step(enable_cache=False, enable_step_logs=True)
def ingest_step() -> dict:
    final_state = run_ingestion_graph(source_path=settings.raw_dir)
    return final_state.model_dump()


@pipeline(enable_cache=False, enable_pipeline_logs=True)
def ingestion_pipeline():
    result = ingest_step()
    log_result(result)
