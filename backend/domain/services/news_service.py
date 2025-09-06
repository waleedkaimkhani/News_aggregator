import logging
from typing import List, Optional

from backend.infrastructure.repositories.article_repository_impl import (
    ArticleRepositoryImpl,
)
from backend.infrastructure.repositories.cluster_repository_impl import (
    ClusterRepositoryImpl,
)
from backend.schemas.articles import ArticleOut
from backend.schemas.clusters import ClusterOut
from backend.schemas.sources import SourceOut

logger = logging.getLogger(__name__)


class NewsService:
    def __init__(
        self,
        cluster_repo: ClusterRepositoryImpl,
        article_repo: ArticleRepositoryImpl,
        ml_service,
    ):
        self.cluster_repo = cluster_repo
        self.article_repo = (
            article_repo  # Not directly used in get_clustered_news, but good to have
        )
        self.ml_service = ml_service

    def get_clustered_news(
        self, category: Optional[str] = None, limit: int = 50
    ) -> List[ClusterOut]:
        logger.info("Fetching clustered news from NewsService...")
        clusters = self.cluster_repo.get_clusters_with_filters(
            category=category, limit=limit
        )

        response_clusters = []
        for cluster in clusters:
            articles_in_cluster = cluster.articles

            cluster_category = None
            for article in articles_in_cluster:
                if article.category:
                    cluster_category = article.category
                    break

            response_articles = []
            for article in articles_in_cluster:
                source_obj = article.source
                response_articles.append(
                    ArticleOut(
                        id=str(article.id),
                        source=(
                            SourceOut(name=source_obj.name, website=source_obj.website)
                            if source_obj
                            else SourceOut(name="Unknown", website=None)
                        ),
                        title=article.title,
                        snippet=article.snippet,
                        published_at=str(article.published_at),
                        url=article.url,
                        bias_score=article.bias_score,
                        category=article.category,
                    )
                )
            response_clusters.append(
                ClusterOut(
                    id=str(cluster.id),
                    canonical_title=cluster.canonical_title,
                    canonical_summary=cluster.canonical_summary,
                    articles=response_articles,
                    category=cluster_category,
                )
            )
        logger.info(f"Returning {len(response_clusters)} clusters from NewsService.")
        return response_clusters
