import logging

from sqlalchemy.orm import Session

from backend.infrastructure.repositories.source_repository_impl import (
    SourceRepositoryImpl,
)

logger = logging.getLogger(__name__)


def get_all_sources(db: Session):
    source_repo = SourceRepositoryImpl(db)
    return source_repo.get_all()


def get_or_create_source(
    db: Session, source_name: str, source_website: str = None, feed_url: str = None
):
    source_repo = SourceRepositoryImpl(db)
    return source_repo.get_or_create(source_name, source_website, feed_url)
