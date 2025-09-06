from typing import Optional

from sqlalchemy.orm import Session

from backend.database import Article


class ArticleRepository:
    def __init__(self, db_session: Session):
        self.db = db_session

    def find_by_url(self, url: str) -> Optional[Article]:
        return self.db.query(Article).filter_by(url=url).first()
