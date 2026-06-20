"""Module B — Santé client (Clients + RFM + scoring ML churn)."""

import pandas as pd

from app.data import source
from app.ml import churn
from app.schemas.clients import (
    ClientSante,
    SanteClientGlobal,
    SegmentCount,
    ZoneCount,
)

ZONE_MAP = {"Stable": "vert", "Fragile": "jaune", "À risque": "rouge"}


def _zone(h) -> str:
    return ZONE_MAP.get(str(h), "jaune")


def sante_clients() -> SanteClientGlobal:
    cl = source.clients().copy()
    rf = source.rfm().set_index("client_id")

    cl["proba_churn"] = churn.predict_proba(cl).values
    cl["zone"] = cl["health_zone"].map(_zone)

    clients = []
    for r in cl.itertuples():
        seg = rf.loc[r.client_id, "segment_rfm"] if r.client_id in rf.index else None
        ltv = rf.loc[r.client_id, "ltv_estime"] if r.client_id in rf.index else None
        clients.append(
            ClientSante(
                client_id=str(r.client_id),
                full_name=str(r.full_name),
                statut=str(r.statut_client),
                health_score=float(r.health_score),
                zone=str(r.zone),
                proba_churn=round(float(r.proba_churn), 3),
                segment_rfm=str(seg) if seg is not None else None,
                ltv_estime=float(ltv) if ltv is not None and pd.notna(ltv) else None,
            )
        )

    dist = cl["zone"].value_counts()
    distribution = [ZoneCount(zone=z, count=int(dist.get(z, 0))) for z in ["vert", "jaune", "rouge"]]
    seg_counts = rf["segment_rfm"].value_counts()
    segments = [SegmentCount(segment=str(s), count=int(c)) for s, c in seg_counts.items()]

    return SanteClientGlobal(
        nb_clients=len(cl),
        nb_a_risque=int((cl["zone"] != "vert").sum()),
        nb_churn_predit=int((cl["proba_churn"] >= 0.5).sum()),
        ltv_totale=float(rf["ltv_estime"].sum()),
        distribution_zones=distribution,
        segments_rfm=segments,
        clients=clients,
    )


def sante_client(client_id: str) -> ClientSante | None:
    for c in sante_clients().clients:
        if c.client_id == client_id:
            return c
    return None
