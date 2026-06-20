from pydantic import BaseModel


class NiveauRegle(BaseModel):
    niveau: str
    seuil_points_min: int
    avantages: list[str]


class NiveauCount(BaseModel):
    niveau: str
    count: int


class ClientFidelite(BaseModel):
    client_id: str
    full_name: str
    niveau: str
    points: float
    segment_rfm: str | None = None
    ltv_estime: float | None = None
    niveau_suivant: str | None = None
    points_vers_niveau_suivant: float | None = None


class ClientFideliteDetail(ClientFidelite):
    avantages: list[str]


class ProgrammeFidelite(BaseModel):
    nb_clients: int
    niveaux: list[NiveauRegle]
    distribution: list[NiveauCount]
