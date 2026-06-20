from pydantic import BaseModel


class PerfCommercial(BaseModel):
    salesman: str
    leads_total: int
    leads_en_cours: int
    signes: int
    taux_conversion_pct: float
    cycle_vente_moyen_jours: float | None
    ca_genere: float


class PerformanceCommerciaux(BaseModel):
    nb_commerciaux: int
    leads_total: int
    taux_conversion_global_pct: float
    commerciaux: list[PerfCommercial]
