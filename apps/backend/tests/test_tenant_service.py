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
from app.services.auth_service import register_tenant
from app.core.security import verify_password
from app.services.auth_service import authenticate_user
from fastapi.security import HTTPAuthorizationCredentials

from app.api.deps import get_current_user
from app.core.security import create_access_token
from fastapi import HTTPException
from app.models.incident import Incident
from app.services.incident_service import (
    create_incident,
    get_incidents,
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
def test_register_tenant_creates_admin(db_session):
    user = register_tenant(
        db=db_session,
        organization_name="OpsPilot Technologies",
        organization_slug="opspilot",
        full_name="Ishan",
        email="admin@opspilot.com",
        password="StrongPassword123!",
    )

    assert user.id is not None
    assert user.tenant_id is not None
    assert user.email == "admin@opspilot.com"
    assert user.full_name == "Ishan"
    assert user.role == "admin"
    assert user.tenant.name == "OpsPilot Technologies"

    assert verify_password(
        "StrongPassword123!",
        user.password_hash,
    )
def test_duplicate_organization_slug_is_rejected(db_session):
    register_tenant(
        db=db_session,
        organization_name="First Organization",
        organization_slug="duplicate",
        full_name="First Admin",
        email="first@example.com",
        password="StrongPassword123!",
    )

    with pytest.raises(IntegrityError):
        register_tenant(
            db=db_session,
            organization_name="Second Organization",
            organization_slug="duplicate",
            full_name="Second Admin",
            email="second@example.com",
            password="StrongPassword123!",
        )

    tenants = db_session.query(Tenant).all()

    assert len(tenants) == 1
    assert tenants[0].name == "First Organization"
def test_registration_rolls_back_if_user_creation_fails(
    db_session,
    monkeypatch,
):
    from app.services import auth_service

    def fail_hash_password(password):
        raise RuntimeError("Simulated password hashing failure")

    monkeypatch.setattr(
        auth_service,
        "hash_password",
        fail_hash_password,
    )

    with pytest.raises(RuntimeError):
        register_tenant(
            db=db_session,
            organization_name="Rollback Organization",
            organization_slug="rollback-org",
            full_name="Test Admin",
            email="admin@rollback.com",
            password="StrongPassword123!",
        )

    assert db_session.query(Tenant).count() == 0
    assert db_session.query(User).count() == 0
def test_registration_rolls_back_if_commit_fails(
    db_session,
    monkeypatch,
):
    original_commit = db_session.commit

    def fail_commit():
        raise RuntimeError("Simulated commit failure")

    monkeypatch.setattr(db_session, "commit", fail_commit)

    with pytest.raises(RuntimeError):
        register_tenant(
            db=db_session,
            organization_name="Rollback Organization",
            organization_slug="rollback-org",
            full_name="Test Admin",
            email="admin@rollback.com",
            password="StrongPassword123!",
        )

    assert db_session.query(Tenant).count() == 0
    assert db_session.query(User).count() == 0

    monkeypatch.setattr(db_session, "commit", original_commit)

def test_authenticate_user_successfully(db_session):
    register_tenant(
        db=db_session,
        organization_name="OpsPilot Technologies",
        organization_slug="opspilot",
        full_name="Admin User",
        email="admin@opspilot.com",
        password="StrongPassword123!",
    )

    result = authenticate_user(
        db=db_session,
        organization_slug="opspilot",
        email="admin@opspilot.com",
        password="StrongPassword123!",
    )

    assert result is not None
    assert result["user"].email == "admin@opspilot.com"
    assert result["user"].role == "admin"
    assert result["token_type"] == "bearer"
    assert result["access_token"] is not None


def test_authenticate_user_wrong_password(db_session):
    register_tenant(
        db=db_session,
        organization_name="OpsPilot Technologies",
        organization_slug="opspilot",
        full_name="Admin User",
        email="admin@opspilot.com",
        password="StrongPassword123!",
    )

    result = authenticate_user(
        db=db_session,
        organization_slug="opspilot",
        email="admin@opspilot.com",
        password="WrongPassword123!",
    )

    assert result is None


def test_authenticate_user_unknown_organization(db_session):
    result = authenticate_user(
        db=db_session,
        organization_slug="unknown",
        email="admin@opspilot.com",
        password="StrongPassword123!",
    )

    assert result is None


def test_authenticate_user_inactive_account(db_session):
    user = register_tenant(
        db=db_session,
        organization_name="OpsPilot Technologies",
        organization_slug="opspilot",
        full_name="Admin User",
        email="admin@opspilot.com",
        password="StrongPassword123!",
    )

    user.is_active = False
    db_session.commit()

    result = authenticate_user(
        db=db_session,
        organization_slug="opspilot",
        email="admin@opspilot.com",
        password="StrongPassword123!",
    )

    assert result is None

def test_get_current_user_successfully(db_session):
    user = register_tenant(
        db=db_session,
        organization_name="OpsPilot",
        organization_slug="opspilot",
        full_name="Admin",
        email="admin@example.com",
        password="StrongPassword123!",
    )

    token = create_access_token(
        user_id=str(user.id),
        tenant_id=str(user.tenant_id),
    )

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

    current_user = get_current_user(
        credentials=credentials,
        db=db_session,
    )

    assert current_user.id == user.id
    assert current_user.tenant_id == user.tenant_id
def test_get_current_user_rejects_invalid_token(db_session):
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="invalid.token.value",
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(
            credentials=credentials,
            db=db_session,
        )

    assert exc.value.status_code == 401

def test_get_current_user_rejects_inactive_user(db_session):
    user = register_tenant(
        db=db_session,
        organization_name="OpsPilot",
        organization_slug="opspilot",
        full_name="Admin",
        email="admin@example.com",
        password="StrongPassword123!",
    )

    token = create_access_token(
        user_id=str(user.id),
        tenant_id=str(user.tenant_id),
    )

    user.is_active = False
    db_session.commit()

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(credentials=credentials, db=db_session)

    assert exc.value.status_code == 401

def test_get_current_user_rejects_tenant_mismatch(db_session):
    user = register_tenant(
        db=db_session,
        organization_name="OpsPilot",
        organization_slug="opspilot",
        full_name="Admin",
        email="admin@example.com",
        password="StrongPassword123!",
    )

    token = create_access_token(
        user_id=str(user.id),
        tenant_id=str(uuid.uuid4()),
    )

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(credentials=credentials, db=db_session)

    assert exc.value.status_code == 401

def test_get_current_user_rejects_missing_credentials(db_session):
    with pytest.raises(HTTPException) as exc:
        get_current_user(
            credentials=None,
            db=db_session,
        )

    assert exc.value.status_code == 401

def test_incidents_are_isolated_between_tenants(db_session):
    # Create two organizations
    tenant_a = Tenant(
        name="Acme Corporation",
        slug="acme",
    )

    tenant_b = Tenant(
        name="Globex Corporation",
        slug="globex",
    )

    db_session.add_all([tenant_a, tenant_b])
    db_session.commit()

    # Create one incident for each organization
    incident_a = create_incident(
        db=db_session,
        tenant_id=tenant_a.id,
        title="Acme Database Failure",
        description="Database is unavailable",
    )

    create_incident(
        db=db_session,
        tenant_id=tenant_b.id,
        title="Globex Server Failure",
        description="Server is unavailable",
    )

    # Retrieve incidents belonging to Tenant A
    incidents = get_incidents(
        db=db_session,
        tenant_id=tenant_a.id,
    )

    # Tenant A must only see its own incident
    assert len(incidents) == 1
    assert incidents[0].id == incident_a.id
    assert incidents[0].tenant_id == tenant_a.id
    assert incidents[0].title == "Acme Database Failure"