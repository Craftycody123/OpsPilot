import pytest
from pydantic import ValidationError
from pydantic import ValidationError
from app.schemas.auth import RegisterRequest
import uuid

from app.schemas.auth import UserResponse
from app.schemas.auth import LoginRequest
def test_valid_registration_request():
    data = RegisterRequest(
        organization_name="OpsPilot Technologies",
        organization_slug="opspilot",
        full_name="Test User",
        email="test@example.com",
        password="StrongPassword123!",
    )

    assert data.organization_name == "OpsPilot Technologies"
    assert data.email == "test@example.com"


def test_invalid_email_is_rejected():
    with pytest.raises(ValidationError):
        RegisterRequest(
            organization_name="OpsPilot",
            organization_slug="opspilot",
            full_name="Test User",
            email="invalid-email",
            password="StrongPassword123!",
        )


def test_short_password_is_rejected():
    with pytest.raises(ValidationError):
        RegisterRequest(
            organization_name="OpsPilot",
            organization_slug="opspilot",
            full_name="Test User",
            email="test@example.com",
            password="short",
        )
def test_user_response_excludes_password_hash():
    user_id = uuid.uuid4()
    tenant_id = uuid.uuid4()

    response = UserResponse(
        id=user_id,
        tenant_id=tenant_id,
        email="test@example.com",
        full_name="Test User",
        role="admin",
    )

    assert response.id == user_id
    assert response.role == "admin"
    assert not hasattr(response, "password_hash")

def test_valid_login_request():
    data = LoginRequest(
        organization_slug="opspilot",
        email="admin@opspilot.com",
        password="StrongPassword123!",
    )

    assert data.organization_slug == "opspilot"
    assert data.email == "admin@opspilot.com"
    assert data.password == "StrongPassword123!"


def test_login_request_rejects_invalid_email():
    with pytest.raises(ValidationError):
        LoginRequest(
            organization_slug="opspilot",
            email="invalid-email",
            password="StrongPassword123!",
        )


def test_login_request_rejects_empty_password():
    with pytest.raises(ValidationError):
        LoginRequest(
            organization_slug="opspilot",
            email="admin@opspilot.com",
            password="",
        )