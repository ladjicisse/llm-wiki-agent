from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = "local"
    
    ollama_base_url: str
    ollama_model: str = "qwen3:8b"
    ollama_model_temperature: float = 0.7
    ollama_verify_ssl: bool = True
    ollama_verify_ssl: bool = True
    
    zenml_server_url: str
    
    mlflow_tracking_uri: str
    mlflow_experiment_name: str = "llm-wiki-agent"
    
    qdrant_url: str
    qdrant_collection: str = "llm_wiki_baseline"
    
    minio_endpoint: str
    minio_access_key: str
    minio_secret_key: str
    minio_secure: bool = True
    minio_bucket: str = "llm-wiki-artifacts"
    
    wiki_dir: str = "wiki"
    raw_dir: str = "raw"
    raw_ingested_dir: str = "raw/ingested"
    data_dir: str = "data"

    model_config = ConfigDict(env_file=".env")
    
settings = Settings()
