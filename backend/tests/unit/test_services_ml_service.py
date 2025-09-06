from unittest.mock import MagicMock, patch

from backend.database import Article
from backend.services import ml_service


def test_compute_embeddings_and_bias():
    mock_db = MagicMock()
    mock_article = MagicMock(
        spec=Article,
        title="Test Article",
        snippet="Test Snippet",
        bias_score=None,
        embedding=None,
    )
    mock_db.query.return_value.all.return_value = [mock_article]

    with patch("requests.post") as mock_post:
        mock_post.side_effect = [
            MagicMock(json=lambda: {"embeddings": [[0.1, 0.2, 0.3]]}),
            MagicMock(
                json=lambda: {
                    "bias_scores": [{"left": 0.8, "center": 0.1, "right": 0.1}]
                }
            ),
        ]
        ml_service.compute_embeddings_and_bias(mock_db)

    assert mock_article.bias_score == {"left": 0.8, "center": 0.1, "right": 0.1}
    assert mock_article.embedding == [0.1, 0.2, 0.3]
    mock_db.commit.assert_called_once()


def test_categorize_articles():
    mock_db = MagicMock()
    mock_article = MagicMock(
        spec=Article, title="Test Article", snippet="Test Snippet", category=None
    )
    mock_db.query.return_value.all.return_value = [mock_article]

    with patch("requests.post") as mock_post:
        mock_post.return_value.json.return_value = {"categories": ["Politics"]}
        ml_service.categorize_articles(mock_db)

    assert mock_article.category == "Politics"
    mock_db.commit.assert_called_once()
