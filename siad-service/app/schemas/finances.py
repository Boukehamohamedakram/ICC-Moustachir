from pydantic import BaseModel, Field


class RevenueByBU(BaseModel):
    bu: str
    revenue: float
    share_pct: float


class SerieMois(BaseModel):
    periode: str
    ca: float
    marge: float


class FinancesKPIs(BaseModel):
    periode: str = Field(..., description="Dernier mois disponible")
    ca_mois: float
    ca_cumule: float
    croissance_mensuelle_pct: float
    cac: float = Field(..., description="Coût d'acquisition client")
    taux_marge_pct: float
    budget_marketing: float
    nouveaux_clients: int
    revenue_par_bu: list[RevenueByBU]
    serie_mensuelle: list[SerieMois]
