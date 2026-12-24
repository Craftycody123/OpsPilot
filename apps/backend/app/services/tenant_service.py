from sqlalchemy.orm import Session

from app.models.tenant import Tenant
from app.models.user import User
import uuid

def create_tenant(
    db: Session,
    name: str,
    slug: str,
) -> Tenant:

    tenant = Tenant(
        name=name,
        slug=slug,
    )

    db.add(tenant)
    db.commit()
    db.refresh(tenant)

    return tenant


def create_user(
    db: Session,
    tenant: Tenant,
    email: str,
    password_hash: str,
    full_name: str,
) -> User:

    user = User(
        tenant=tenant,
        email=email,
        password_hash=password_hash,
        full_name=full_name,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def get_user(
    db: Session,
    user_id: uuid.UUID,
) -> User | None:

    return db.get(User, user_id)