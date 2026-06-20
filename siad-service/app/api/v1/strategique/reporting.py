from fastapi import APIRouter, Depends

from app.core.security import Role, require_roles
from app.schemas.reporting import Synthese
from app.services import reporting as svc

router = APIRouter(prefix="/strategique/reporting", tags=["Stratégique · Reporting"])


@router.get("/synthese", response_model=Synthese)
def synthese(user=Depends(require_roles(Role.CA, Role.RESPONSABLE))):
    return svc.synthese(user.role)
