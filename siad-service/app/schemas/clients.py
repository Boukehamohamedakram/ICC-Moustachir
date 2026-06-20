from pydantic import BaseModel


class ZoneCount(BaseModel):
    zone: str        # vert | jaune | rouge
    count: int


class SegmentCount(BaseModel):
    segment: str
    count: int


class ClientSante(BaseModel):
    client_id: str
    full_name: str
    statut: str
    health_score: float
    zone: str                 # vert | jaune | rouge
    proba_churn: float        # score du modèle ML (0..1)
    segment_rfm: str | None = None
    ltv_estime: float | None = None


class SanteClientGlobal(BaseModel):
    nb_clients: int
    nb_a_risque: int
    nb_churn_predit: int
    ltv_totale: float
    distribution_zones: list[ZoneCount]
    segments_rfm: list[SegmentCount]
    clients: list[ClientSante]
