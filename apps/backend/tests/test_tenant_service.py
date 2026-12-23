import uuid

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.db.base import Base
from app.models.tenant import Tenant
from app.models.user import User
from app.services.tenant_service import (
    create_tenant,
    create_user,
    get_user,
)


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


def test_create_tenant(db_session):
    tenant = create_tenant(
        db_session,
        name="Acme Corporation",
        slug="acme",
    )

    assert tenant.id is not None
    assert tenant.name == "Acme Corporation"
    assert tenant.slug == "acme"


def test_create_user_for_tenant(db_session):
    tenant = create_tenant(
        db_session,
        name="Acme Corporation",
        slug="acme",
    )

    user = create_user(
        db_session,
        tenant=tenant,
        email="admin@acme.com",
        password_hash="test_hash",
        full_name="Acme Admin",
    )

    assert user.id is not None
    assert user.tenant_id == tenant.id


def test_retrieve_user_and_tenant(db_session):
    tenant = create_tenant(
        db_session,
        name="Acme Corporation",
        slug="acme",
    )

    user = create_user(
        db_session,
        tenant=tenant,
        email="admin@acme.com",
        password_hash="test_hash",
        full_name="Acme Admin",
    )

    retrieved_user = get_user(db_session, user.id)

    assert retrieved_user is not None
    assert retrieved_user.email == "admin@acme.com"
    assert retrieved_user.tenant.name == "Acme Corporation"


def test_duplicate_email_within_tenant_is_rejected(db_session):
    tenant = create_tenant(
        db_session,
        name="Acme Corporation",
        slug="acme",
    )

    create_user(
        db_session,
        tenant=tenant,
        email="admin@acme.com",
        password_hash="test_hash",
        full_name="First Admin",
    )

    duplicate_user = User(
        tenant=tenant,
        email="admin@acme.com",
        password_hash="another_hash",
        full_name="Second Admin",
    )

    db_session.add(duplicate_user)

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()