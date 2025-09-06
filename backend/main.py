import logging
from contextlib import asynccontextmanager
from typing import Dict, List, Optional

from asgi_correlation_id import CorrelationIdMiddleware
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.config.settings import AppSettings
from backend.database import get_db, init_db
from backend.domain.services.news_service import NewsService
from backend.infrastructure.repositories.article_repository_impl import (
    ArticleRepositoryImpl,
)
from backend.infrastructure.repositories.cluster_repository_impl import (
    ClusterRepositoryImpl,
)
from backend.logging_config import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Config
settings = AppSettings()


class SourceOut(BaseModel):
    name: str
    website: Optional[str] = None

    class Config:
        from_attributes = True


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


class ClusterOut(BaseModel):
    id: str
    canonical_title: str
    canonical_summary: str
    articles: List[ArticleOut]


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("Application startup sequence finished.")
    yield


app = FastAPI(title="News Aggregator - Full Demo", lifespan=lifespan)


app.add_middleware(
    CorrelationIdMiddleware,
    header_name="X-Request-ID",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/clusters")
def get_clusters(db: Session = Depends(get_db)):
    logger.info("Fetching clusters...")
    try:
        article_repo = ArticleRepositoryImpl(db)
        cluster_repo = ClusterRepositoryImpl(db)
        news_service = NewsService(
            cluster_repo, article_repo, ml_service=None
        )  # ml_service will be injected later

        response_clusters = news_service.get_clustered_news()

        logger.info(f"Returning {len(response_clusters)} clusters.")
        return response_clusters
    except SQLAlchemyError as e:
        logger.error(f"Database error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Database error")
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal Server Error")


@app.get("/health")
def health():
    return {"status": "ok"}
