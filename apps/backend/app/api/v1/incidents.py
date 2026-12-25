from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.incident import IncidentCreate, IncidentResponse
from app.services.incident_service import (
    create_incident as create_incident_service,
    get_incidents,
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