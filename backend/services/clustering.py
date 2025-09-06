import logging
import uuid

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

from backend.config import settings
from backend.database import Article, Cluster

logger = logging.getLogger(__name__)


def cluster_articles(db: Session):
    logger.info("Clustering articles...")
    try:
        all_articles = (
            db.query(Article)
            .filter(Article.embedding is not None, Article.cluster_id is None)
            .all()
        )
        if len(all_articles) == 0:
            logger.info("No articles with embeddings to cluster.")
            return

        # Group articles by category
        articles_by_category = {}
        for article in all_articles:
            category = article.category if article.category else "Uncategorized"
            if category not in articles_by_category:
                articles_by_category[category] = []
            articles_by_category[category].append(article)

        total_clusters_built = 0
        for category, articles in articles_by_category.items():
            logger.info(
                f"Clustering articles for category: {category} "
                f"({len(articles)} articles)"
            )
            if len(articles) == 0:
                continue

            embs = [np.array(a.embedding) for a in articles]
            X = np.vstack(embs).astype("float32")
            X_norm = X / np.linalg.norm(X, axis=1, keepdims=True)
            sim = cosine_similarity(X_norm)

            n = sim.shape[0]
            assigned = [-1] * n
            cid = 0
            for i in range(n):
                if assigned[i] != -1:
                    continue

                new_cluster = Cluster(
                    id=uuid.uuid4(), canonical_title="", canonical_summary=""
                )
                db.add(new_cluster)
                db.flush()

                stack = [i]
                assigned[i] = cid
                members_indices = [i]

                while stack:
                    cur = stack.pop()
                    neighbors = np.where(sim[cur] >= settings.SIMILARITY_THRESHOLD)[0]
                    for nb in neighbors:
                        if assigned[nb] == -1:
                            assigned[nb] = cid
                            stack.append(nb)
                            members_indices.append(int(nb))

                sub_sim = sim[np.ix_(members_indices, members_indices)]
                sums = sub_sim.sum(axis=1)
                central_idx_in_members = int(np.argmax(sums))
                central_article_idx = members_indices[central_idx_in_members]
                central_article = articles[central_article_idx]

                new_cluster.canonical_title = central_article.title
                new_cluster.canonical_summary = (central_article.snippet or "")[:300]

                for member_idx in members_indices:
                    articles[member_idx].cluster_id = new_cluster.id

                cid += 1
            total_clusters_built += cid

        db.commit()
        logger.info(
            f"Built {total_clusters_built} total clusters across all categories."
        )

    except Exception as e:
        db.rollback()
        logger.error(f"Error clustering articles: {e}", exc_info=True)
