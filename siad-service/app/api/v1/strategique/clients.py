from fastapi import APIRouter, Depends, HTTPException

from app.core.security import Role, require_roles
from app.schemas.clients import ClientSante, SanteClientGlobal
from app.services import clients as svc

router = APIRouter(prefix="/strategique/clients", tags=["Stratégique · Santé client"])


@router.get("/sante", response_model=SanteClientGlobal)
def sante(user=Depends(require_roles(Role.RESPONSABLE))):
    return svc.sante_clients()


@router.get("/{client_id}/sante", response_model=ClientSante)
def sante_one(client_id: str, user=Depends(require_roles(Role.RESPONSABLE))):
    c = svc.sante_client(client_id)
    if c is None:
        raise HTTPException(status_code=404, detail="Client introuvable")
    return c
