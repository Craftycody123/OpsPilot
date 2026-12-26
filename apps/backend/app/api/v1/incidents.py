from fastapi import APIRouter, Depends, HTTPException, statusfrom sqlalchemy.orm import Session
import uuid
from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.incident import IncidentCreate, IncidentResponse
from app.services.incident_service import (
    create_incident as create_incident_service,
    get_incidents,
)
from app.services.incident_service import (
    create_incident as create_incident_service,
    get_incidents,
    get_incident_by_id,
)

router = APIRouter(
    prefix="/incidents",
    tags=["Incidents"],
)
@router.post(
    "",
    response_model=IncidentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_incident_endpoint(
    request: IncidentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_incident_service(
        db=db,
        tenant_id=current_user.tenant_id,
        title=request.title,
        description=request.description,
    )

@router.get(
    "",
    response_model=list[IncidentResponse],
)
def list_incidents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_incidents(
        db=db,
        tenant_id=current_user.tenant_id,
    )

@router.get(
    "/{incident_id}",
    response_model=IncidentResponse,
)
def retrieve_incident(
    incident_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    incident = get_incident_by_id(
        db=db,
        incident_id=incident_id,
        tenant_id=current_user.tenant_id,
    )

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )

    return incident