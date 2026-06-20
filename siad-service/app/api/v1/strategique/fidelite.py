from fastapi import APIRouter, Depends, HTTPException

from app.core.security import Role, require_roles
from app.schemas.fidelite import ClientFidelite, ClientFideliteDetail, ProgrammeFidelite
from app.services import fidelite as svc

router = APIRouter(prefix="/strategique/fidelite", tags=["Stratégique · Fidélité"])


@router.get("/programme", response_model=ProgrammeFidelite)
def programme(user=Depends(require_roles(Role.RESPONSABLE))):
    return svc.programme()


@router.get("/clients", response_model=list[ClientFidelite])
def clients(user=Depends(require_roles(Role.RESPONSABLE))):
    return svc.clients_fidelite()


@router.get("/clients/{client_id}", response_model=ClientFideliteDetail)
def client(client_id: str, user=Depends(require_roles(Role.RESPONSABLE))):
    c = svc.client_fidelite(client_id)
    if c is None:
        raise HTTPException(status_code=404, detail="Client introuvable")
    return c
