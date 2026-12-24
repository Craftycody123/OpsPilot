from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.tenant import Tenant
from app.models.user import User

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)

def register_tenant(
    db: Session,
    organization_name: str,
    organization_slug: str,
    full_name: str,
    email: str,
    password: str,
) -> User:

    hashed_password = hash_password(password)

    tenant = Tenant(
        name=organization_name,
        slug=organization_slug,
    )

    user = User(
        tenant=tenant,
        email=email,
        password_hash=hashed_password,
        full_name=full_name,
        role="admin",
    )

    try:
        db.add(tenant)
        db.add(user)

        db.commit()
        db.refresh(user)

        return user

    except Exception:
        db.rollback()
        raise

def authenticate_user(
    db: Session,
    organization_slug: str,
    email: str,
    password: str,
) -> dict | None:

    tenant = db.scalar(
        select(Tenant).where(
            Tenant.slug == organization_slug
        )
    )

    if tenant is None:
        return None

    user = db.scalar(
        select(User).where(
            User.tenant_id == tenant.id,
            User.email == email,
        )
    )

    if user is None:
        return None

    if not verify_password(password, user.password_hash):
        return None

    if not user.is_active:
        return None

    access_token = create_access_token(
        user_id=str(user.id),
        tenant_id=str(user.tenant_id),
    )

    return {
        "user": user,
        "access_token": access_token,
        "token_type": "bearer",
    }