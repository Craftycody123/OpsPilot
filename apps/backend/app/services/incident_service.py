from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.incident import Incident


def create_incident(
    db: Session,
    tenant_id,
    title: str,
    description: str | None,
) -> Incident:

    incident = Incident(
        tenant_id=tenant_id,
        title=title,
        description=description,
    )

    try:
        db.add(incident)
        db.commit()
        db.refresh(incident)
        return incident
    except Exception:
        db.rollback()
        raise

def get_incidents(db: Session, tenant_id):
    return db.scalars(
        select(Incident).where(
            Incident.tenant_id == tenant_id
        )
    ).all()

def get_incident_by_id(
    db: Session,
    incident_id: uuid.UUID,
    tenant_id: uuid.UUID,
) -> Incident | None:
    return db.scalar(
        select(Incident).where(
            Incident.id == incident_id,
            Incident.tenant_id == tenant_id,
        )
    )