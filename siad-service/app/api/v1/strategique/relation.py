from fastapi import APIRouter, Depends

from app.core.security import Role, require_roles
from app.schemas.relation import RelationClient
from app.services import relation as svc

router = APIRouter(prefix="/strategique/relation", tags=["Stratégique · Relation client"])


@router.get("/interactions", response_model=RelationClient)
def interactions(user=Depends(require_roles(Role.RESPONSABLE))):
    return svc.relation_client()
