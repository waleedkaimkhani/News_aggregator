from typing import List, Optional

from sqlalchemy.orm import Session, selectinload

from backend.database import Article, Cluster
from backend.domain.repositories.base_repository import BaseRepository


class ClusterRepositoryImpl(BaseRepository[Cluster]):
    def __init__(self, db_session: Session):
        super().__init__(db_session, Cluster)

    def get_clusters_with_filters(
        self, category: Optional[str] = None, limit: int = 50
    ) -> List[Cluster]:
        query = self.db.query(Cluster).options(
            selectinload(Cluster.articles).selectinload(Article.source)
        )
        if category:
            query = query.join(Cluster.articles).filter(Article.category == category)

        # Ensure distinct clusters if filtering by article category
        if category:
            query = query.distinct()

        return query.limit(limit).all()
