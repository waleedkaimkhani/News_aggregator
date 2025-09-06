from typing import List, Optional

from pydantic import BaseModel

from backend.schemas.articles import ArticleOut


class ClusterOut(BaseModel):
    id: str
    canonical_title: str
    canonical_summary: str
    articles: List[ArticleOut]
    category: Optional[str] = None

    class Config:
        from_attributes = True
