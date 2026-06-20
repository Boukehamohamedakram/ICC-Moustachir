from pydantic import BaseModel


class PerfCanal(BaseModel):
    canal: str
    leads: int
    signes: int
    taux_conversion_pct: float
    budget: float
    cpl: float | None         # coût par lead


class EvaluationCampagnes(BaseModel):
    leads_total: int
    budget_total: float
    cpl_moyen: float | None
    canaux: list[PerfCanal]
