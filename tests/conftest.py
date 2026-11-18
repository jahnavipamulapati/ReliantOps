import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from reliantops.database.base import Base
from reliantops.database.connection import engine
from reliantops.database.session import get_db
from reliantops.main import app
from reliantops.models import Service


# Build a separate engine for the test database.
test_database_url = engine.url.set(database="reliantops_test_db")

test_engine = create_engine(
    test_database_url,
    pool_pre_ping=True,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
)


@pytest.fixture(scope="session", autouse=True)
def create_test_database_tables():
    """Create test tables once and remove them after the test session."""
    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture
def test_db():
    """Provide a database session and clean test records afterwards."""
    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.query(Service).delete()
        db.commit()
        db.close()


@pytest.fixture
def test_client(test_db):
    """Provide an API client connected to the test database."""

    def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_db, None)
