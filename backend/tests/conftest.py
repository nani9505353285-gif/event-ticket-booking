
import pytest
from app import database


@pytest.fixture(autouse=True)
def test_database(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DATABASE_NAME",
        tmp_path / "test_events.db"
    )

    database.init_db()
