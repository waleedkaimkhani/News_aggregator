from typing import Optional

from sqlalchemy.orm import Session

from backend.database import Source
from backend.domain.repositories.base_repository import BaseRepository


class SourceRepositoryImpl(BaseRepository[Source]):
    def __init__(self, db_session: Session):
        super().__init__(db_session, Source)

    def get_by_name(self, name: str) -> Optional[Source]:
        return self.db.query(Source).filter_by(name=name).first()

    def get_or_create(
        self, source_name: str, source_website: str = None, feed_url: str = None
    ) -> Source:
        source = self.get_by_name(source_name)
        if not source:
            source = Source(name=source_name, website=source_website, feed_url=feed_url)
            self.db.add(source)
            self.db.flush()
        elif not source.feed_url and feed_url:
            source.feed_url = feed_url
            self.db.add(source)
            self.db.flush()
        return source
