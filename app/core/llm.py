from langchain_ollama import ChatOllama

from app.core.config import settings


def get_llm() -> ChatOllama:
    """
    Get the LLM instance.

    Returns:
        ChatOllama: The LLM instance.
    """
    return ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=settings.ollama_model_temperature,
        client_kwargs={"verify": settings.ollama_verify_ssl},
        verbose=True
    )
