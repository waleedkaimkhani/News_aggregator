from unittest.mock import MagicMock

from backend.crud import sources as crud_sources
from backend.database import Source


def test_get_or_create_source_exists():
    mock_db = MagicMock()
    existing_source = MagicMock(spec=Source, name="Test Source")
    mock_db.query.return_value.filter_by.return_value.first.return_value = (
        existing_source
    )
    source = crud_sources.get_or_create_source(mock_db, "Test Source")
    assert source == existing_source
    mock_db.add.assert_not_called()
    mock_db.flush.assert_not_called()


def test_get_or_create_source_new():
    mock_db = MagicMock()
    mock_db.query.return_value.filter_by.return_value.first.return_value = None
    source = crud_sources.get_or_create_source(mock_db, "New Source", "http://new.com")
    mock_db.add.assert_called_once()
    mock_db.flush.assert_called_once()
    assert source.name == "New Source"
    assert source.website == "http://new.com"
