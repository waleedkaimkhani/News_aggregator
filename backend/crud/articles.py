import logging

from sqlalchemy.orm import Session

from backend.database import Article
from backend.infrastructure.repositories.article_repository_impl import (
    ArticleRepositoryImpl,
)

logger = logging.getLogger(__name__)


def get_unprocessed_articles(db: Session):
    """Fetch articles that have not yet been processed (no embedding or category)."""
    article_repo = ArticleRepositoryImpl(db)
    return article_repo.get_unprocessed_articles()


def remove_all_articles(db: Session):
    """Remove all articles from the DB."""
    logger.info("Removing all articles from the database...")
    try:
        num_deleted = db.query(Article).delete()
        db.commit()
        logger.info(f"Removed {num_deleted} articles from the database.")
    except Exception as e:
        db.rollback()
        logger.error(f"Error removing all articles: {e}", exc_info=True)


def remove_articles_without_source_and_link(db: Session):
    """Remove articles from the DB that have no source and no link."""
    logger.info("Removing articles without source and link...")
    try:
        articles_to_remove = (
            db.query(Article)
            .filter(
                (Article.source_id is None)
                & ((Article.url is None) | (Article.url == ""))
            )
            .all()
        )
        count = len(articles_to_remove)
        for article in articles_to_remove:
            db.delete(article)
        db.commit()
        logger.info(f"Removed {count} articles without source and link.")
    except Exception as e:
        db.rollback()
        logger.error(f"Error removing articles: {e}", exc_info=True)
