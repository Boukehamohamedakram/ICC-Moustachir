from fastapi import APIRouter, Depends

from app.core.security import Role, require_roles
from app.schemas.reporting import Recommandations
from app.services import reporting as svc

router = APIRouter(tags=["Recommandations IA"])


@router.get("/recommandations", response_model=Recommandations)
def recommandations(user=Depends(require_roles(Role.CA, Role.RESPONSABLE))):
    return svc.recommandations(user.role)
