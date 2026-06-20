from fastapi import APIRouter, Depends

from app.core.security import Role, require_roles
from app.schemas.finances import FinancesKPIs
from app.services import finances as svc

router = APIRouter(prefix="/strategique/finances", tags=["Stratégique · Finances"])


@router.get("/kpis", response_model=FinancesKPIs)
def finances_kpis(user=Depends(require_roles(Role.CA, Role.RESPONSABLE))):
    # Module A — Santé financière : ouvert au CA (macro) et aux Responsables.
    return svc.finances_kpis()
