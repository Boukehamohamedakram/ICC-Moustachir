from fastapi import APIRouter, Depends

from app.core.security import Role, require_roles
from app.schemas.alertes import FluxAlertes
from app.services import alertes as svc

router = APIRouter(tags=["Alertes"])


@router.get("/alertes", response_model=FluxAlertes)
def alertes(user=Depends(require_roles(Role.CA, Role.RESPONSABLE))):
    return svc.flux_alertes(user.role)
