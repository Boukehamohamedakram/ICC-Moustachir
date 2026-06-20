"""Module C — Relation client (NPS, délais, inactivité)."""

import pandas as pd

from app.data import source
from app.schemas.relation import ClientInactif, RelationClient


def relation_client() -> RelationClient:
    cl = source.clients()
    mask = cl["statut_client"].isin(["Inactif", "Perdu"]) | (cl["interactions_30j"] == 0)
    inactifs = [
        ClientInactif(
            client_id=str(r.client_id),
            full_name=str(r.full_name),
            statut=str(r.statut_client),
            interactions_30j=int(r.interactions_30j),
            delai_reponse_h=float(r.delai_reponse_h) if pd.notna(r.delai_reponse_h) else None,
        )
        for r in cl[mask].itertuples()
    ]
    return RelationClient(
        nps_moyen=round(float(cl["score_nps"].mean()), 2),
        delai_reponse_moyen_h=round(float(cl["delai_reponse_h"].mean()), 1),
        interactions_moyennes_30j=round(float(cl["interactions_30j"].mean()), 2),
        nb_inactifs=len(inactifs),
        clients_inactifs=inactifs,
    )
