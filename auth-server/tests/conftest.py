import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import make_url

from app.config import settings
from app.db.base import Base

# Register models so SQLAlchemy knows their tables.
from app.models.clients import Client
from app.models.client_redirect_uri import ClientRedirectUri


@pytest.fixture
def db():
    # Reuse the configured database URL, but switch database name.
    test_url = make_url(settings.database_url).set(
        database="authforge_test"
    )

    engine = create_engine(test_url, pool_pre_ping=True)

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()