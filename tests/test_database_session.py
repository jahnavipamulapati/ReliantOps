
import pytest
from unittest.mock import Mock

import reliantops.database.session as database_session


def test_get_db_closes_session_after_use(monkeypatch):
    mock_db = Mock()

    monkeypatch.setattr(
        database_session,
        "SessionLocal",
        lambda: mock_db,
    )

    db_generator = database_session.get_db()

    yielded_db = next(db_generator)

    assert yielded_db is mock_db

    with pytest.raises(StopIteration):
        next(db_generator)

    mock_db.close.assert_called_once()
