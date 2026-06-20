from pydantic import BaseModel


class ClientInactif(BaseModel):
    client_id: str
    full_name: str
    statut: str
    interactions_30j: int
    delai_reponse_h: float | None = None


class RelationClient(BaseModel):
    nps_moyen: float
    delai_reponse_moyen_h: float
    interactions_moyennes_30j: float
    nb_inactifs: int
    clients_inactifs: list[ClientInactif]
