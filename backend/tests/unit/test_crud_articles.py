from unittest.mock import MagicMock

from backend.crud import articles as crud_articles
from backend.database import Article


def test_remove_all_articles():
    mock_db = MagicMock()
    mock_db.query.return_value.delete.return_value = 5
    crud_articles.remove_all_articles(mock_db)
    mock_db.query.return_value.delete.assert_called_once()
    mock_db.commit.assert_called_once()


def test_remove_articles_without_source_and_link():
    mock_db = MagicMock()
    mock_article1 = MagicMock(spec=Article, source_id=None, url="")
    mock_db.query.return_value.filter.return_value.all.return_value = [mock_article1]
    crud_articles.remove_articles_without_source_and_link(mock_db)
    mock_db.delete.assert_called_once_with(mock_article1)
    mock_db.commit.assert_called_once()
