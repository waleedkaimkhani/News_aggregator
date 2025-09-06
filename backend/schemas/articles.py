from typing import Dict, Optional

from pydantic import BaseModel

from backend.schemas.sources import SourceOut


class ArticleOut(BaseModel):
    id: str
    source: SourceOut
    title: str
    snippet: str
    published_at: str
    url: str
    bias_score: Optional[Dict[str, float]] = None
    category: Optional[str] = None

    class Config:
        from_attributes = True
