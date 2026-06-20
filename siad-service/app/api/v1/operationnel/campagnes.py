from fastapi import APIRouter, Depends

from app.core.security import Role, require_roles
from app.schemas.campagnes import EvaluationCampagnes
from app.services import campagnes as svc

router = APIRouter(prefix="/operationnel/campagnes", tags=["Opérationnel · Campagnes"])


@router.get("/evaluation", response_model=EvaluationCampagnes)
def evaluation(user=Depends(require_roles(Role.RESPONSABLE))):
    return svc.evaluation_campagnes()
