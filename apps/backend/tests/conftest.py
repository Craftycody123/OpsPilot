import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.db.base import Base
from app.db.session import get_db
from app.main import app

# Import all models so SQLAlchemy registers their tables
from app.models import tenant, user, incident  # noqa: F401


@pytest.fixture
def db_session():
    schema = f"test_{uuid.uuid4().hex}"

    engine = create_engine(settings.DATABASE_URL)

    with engine.begin() as connection:
        connection.exec_driver_sql(
            f'CREATE SCHEMA "{schema}"'
        )

    test_engine = create_engine(
        settings.DATABASE_URL,
        connect_args={
            "options": f"-csearch_path={schema}"
        },
    )

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(test_engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        test_engine.dispose()

        with engine.begin() as connection:
            connection.exec_driver_sql(
                f'DROP SCHEMA "{schema}" CASCADE'
            )

        engine.dispose()


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()