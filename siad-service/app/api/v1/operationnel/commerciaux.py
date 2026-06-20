from fastapi import APIRouter, Depends

from app.core.security import Role, require_roles
from app.schemas.commerciaux import PerformanceCommerciaux
from app.services import commerciaux as svc

router = APIRouter(prefix="/operationnel/commerciaux", tags=["Opérationnel · Commerciaux"])


@router.get("/performance", response_model=PerformanceCommerciaux)
def performance(user=Depends(require_roles(Role.RESPONSABLE))):
    return svc.performance_commerciaux()
