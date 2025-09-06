from unittest.mock import MagicMock, patch

from backend.database import Article
from backend.services import clustering


def test_cluster_articles():
    mock_db = MagicMock()
    mock_article1 = MagicMock(
        spec=Article, embedding=[0.1, 0.2, 0.3], title="Article 1", snippet="Snippet 1"
    )
    mock_article2 = MagicMock(
        spec=Article,
        embedding=[0.15, 0.25, 0.35],
        title="Article 2",
        snippet="Snippet 2",
    )
    mock_db.query.return_value.filter.return_value.all.return_value = [
        mock_article1,
        mock_article2,
    ]

    with patch("backend.services.clustering.uuid.uuid4", side_effect=["cluster_id"]):
        clustering.cluster_articles(mock_db)

    mock_db.add.assert_called_once()
    mock_db.flush.assert_called_once()
    mock_db.commit.assert_called_once()
    assert mock_article1.cluster_id == "cluster_id"
    assert mock_article2.cluster_id == "cluster_id"
