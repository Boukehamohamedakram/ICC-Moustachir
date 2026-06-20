from fastapi import APIRouter

from app.api.v1 import alertes, recommandations
from app.api.v1.operationnel import campagnes, commerciaux
from app.api.v1.strategique import clients, fidelite, finances, relation, reporting

api_router = APIRouter(prefix="/v1")

# Volet stratégique
api_router.include_router(finances.router)
api_router.include_router(clients.router)
api_router.include_router(relation.router)
api_router.include_router(fidelite.router)
api_router.include_router(reporting.router)

# Volet opérationnel
api_router.include_router(commerciaux.router)
api_router.include_router(campagnes.router)

# Transverse
api_router.include_router(alertes.router)
api_router.include_router(recommandations.router)
