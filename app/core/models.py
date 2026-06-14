from typing import Any, Optional

from pydantic import BaseModel, Field


class WikiState(BaseModel):
    source_path: Optional[str] = None
    raw_text: Optional[str] = None
    summary: Optional[str] = None
    documents: list[dict[str, Any]] = Field(default_factory=list)
    concepts: list[str] = Field(default_factory=list)
    target_pages: Optional[list[str]] = None    
    patches: dict[str, Any] = Field(default_factory=dict)
    result: dict[str, Any] = Field(default_factory=dict)

class WikiPage(BaseModel):
    title: str
    summary: str
    content: str
    url: str
    tags: list[str] = []
    links: list[str] = []
    last_modified: Optional[str] = None
    
class IngestionResult(BaseModel):
    success: bool
    message: str
    created_pages: Optional[list[WikiPage]] = None
    updated_pages: Optional[list[WikiPage]] = None
