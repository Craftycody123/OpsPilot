from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.tenant import Tenant
from app.models.user import User
from app.core.security import hash_password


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