from pydantic import BaseModel


class Synthese(BaseModel):
    periode: str
    points_cles: dict
    recommandations: list[str]
    source_reco: str   # "gemini" | "regles"


class Recommandations(BaseModel):
    recommandations: list[str]
    source: str   # "gemini" | "regles"
