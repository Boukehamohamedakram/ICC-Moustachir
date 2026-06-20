from pydantic import BaseModel


class Alerte(BaseModel):
    niveau: str        # rouge | jaune
    module: str        # client | relation | commerciaux | campagnes
    type: str
    message: str
    ref: str | None = None


class FluxAlertes(BaseModel):
    nb_total: int
    nb_rouge: int
    nb_jaune: int
    alertes: list[Alerte]
