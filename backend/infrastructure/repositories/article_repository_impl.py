from typing import List, Optional

from sqlalchemy.orm import Session

from backend.database import Article
from backend.domain.repositories.base_repository import BaseRepository


class ArticleRepositoryImpl(BaseRepository[Article]):
    def __init__(self, db_session: Session):
        super().__init__(db_session, Article)

    def find_by_url(self, url: str) -> Optional[Article]:
        return self.db.query(Article).filter_by(url=url).first()

    def get_unprocessed_articles(self) -> List[Article]:
        from sqlalchemy import or_

        return (
            self.db.query(Article)
            .filter(or_(Article.embedding is None, Article.category is None))
            .all()
        )
