from unittest.mock import MagicMock

from backend.crud import clusters as crud_clusters
from backend.database import Article, Cluster, Source


def test_get_all_clusters():
    mock_db = MagicMock()
    mock_source = MagicMock(spec=Source, name="Test Source", website="http://test.com")
    mock_article = MagicMock(
        spec=Article,
        id="article_id",
        title="Test Article",
        snippet="Snippet",
        published_at="2025-01-01",
        url="http://article.com",
        bias_score=None,
        category=None,
        source_id="source_id",
    )
    mock_cluster = MagicMock(
        spec=Cluster,
        id="cluster_id",
        canonical_title="Canonical Title",
        canonical_summary="Canonical Summary",
    )

    mock_db.query.return_value.all.return_value = [mock_cluster]
    mock_db.query.return_value.filter.return_value.all.return_value = [mock_article]
    mock_db.query.return_value.filter.return_value.first.return_value = mock_source

    clusters = crud_clusters.get_all_clusters(mock_db)

    assert len(clusters) == 1
    assert clusters[0].id == "cluster_id"
    assert len(clusters[0].articles) == 1
    assert clusters[0].articles[0].id == "article_id"
