"""Système de fidélité (volet stratégique — Module B).

Attribue à chaque client un niveau (Bronze/Argent/Or/Platine) à partir d'un score
de fidélité calculé sur ses données réelles : contribution CA, fréquence des
missions, ancienneté, engagement et NPS. Chaque niveau débloque des récompenses.
"""

import pandas as pd

from app.data import source
from app.schemas.fidelite import (
    ClientFidelite,
    ClientFideliteDetail,
    NiveauCount,
    NiveauRegle,
    ProgrammeFidelite,
)

# Niveaux ordonnés du plus bas au plus haut (seuil = points minimum requis).
TIERS = [
    {
        "niveau": "Bronze",
        "seuil": 0,
        "avantages": [
            "Accès aux webinaires Moustachir Academy",
            "Newsletter stratégique mensuelle",
        ],
    },
    {
        "niveau": "Argent",
        "seuil": 35,
        "avantages": [
            "-5% sur les formations Academy",
            "1 audit express offert par an",
            "Support sous 48h",
        ],
    },
    {
        "niveau": "Or",
        "seuil": 55,
        "avantages": [
            "-10% sur tous les services",
            "Account manager dédié",
            "Support prioritaire sous 24h",
            "Invitation aux ateliers trimestriels",
        ],
    },
    {
        "niveau": "Platine",
        "seuil": 75,
        "avantages": [
            "-15% sur tous les services",
            "5h de consulting stratégique offertes / an",
            "Invitations aux événements VIP",
            "Accès anticipé aux nouvelles offres",
            "Account manager senior dédié",
        ],
    },
]

# Pondération du score de fidélité (colonnes normalisées 0..100 du dataset Clients).
_WEIGHTS = {
    "ca_contribution_norm": 0.30,
    "freq_missions_norm": 0.25,
    "fidelite_norm": 0.20,
    "engagement_norm": 0.15,
    "nps_norm": 0.10,
}


def _points(row) -> float:
    total = sum(w * float(row.get(c, 0) or 0) for c, w in _WEIGHTS.items())
    return round(total, 1)


def _tier_for(points: float) -> dict:
    chosen = TIERS[0]
    for t in TIERS:
        if points >= t["seuil"]:
            chosen = t
    return chosen


def _next_tier(points: float):
    for t in TIERS:
        if t["seuil"] > points:
            return t
    return None


def _enrich(cl: pd.DataFrame) -> pd.DataFrame:
    rf = source.rfm().set_index("client_id")
    df = cl.copy()
    df["points"] = df.apply(_points, axis=1)
    df["segment_rfm"] = df["client_id"].map(lambda i: rf.loc[i, "segment_rfm"] if i in rf.index else None)
    df["ltv_estime"] = df["client_id"].map(lambda i: rf.loc[i, "ltv_estime"] if i in rf.index else None)
    return df


def _to_client(row) -> ClientFidelite:
    tier = _tier_for(row["points"])
    nxt = _next_tier(row["points"])
    return ClientFidelite(
        client_id=str(row["client_id"]),
        full_name=str(row["full_name"]),
        niveau=tier["niveau"],
        points=row["points"],
        segment_rfm=str(row["segment_rfm"]) if pd.notna(row["segment_rfm"]) else None,
        ltv_estime=float(row["ltv_estime"]) if pd.notna(row["ltv_estime"]) else None,
        niveau_suivant=nxt["niveau"] if nxt else None,
        points_vers_niveau_suivant=round(nxt["seuil"] - row["points"], 1) if nxt else None,
    )


def programme() -> ProgrammeFidelite:
    df = _enrich(source.clients())
    df["niveau"] = df["points"].map(lambda p: _tier_for(p)["niveau"])
    counts = df["niveau"].value_counts()
    distribution = [NiveauCount(niveau=t["niveau"], count=int(counts.get(t["niveau"], 0))) for t in TIERS]
    niveaux = [NiveauRegle(niveau=t["niveau"], seuil_points_min=t["seuil"], avantages=t["avantages"]) for t in TIERS]
    return ProgrammeFidelite(nb_clients=len(df), niveaux=niveaux, distribution=distribution)


def clients_fidelite() -> list[ClientFidelite]:
    df = _enrich(source.clients())
    out = [_to_client(r) for _, r in df.iterrows()]
    out.sort(key=lambda c: c.points, reverse=True)
    return out


def client_fidelite(client_id: str) -> ClientFideliteDetail | None:
    df = _enrich(source.clients())
    match = df[df["client_id"] == client_id]
    if match.empty:
        return None
    base = _to_client(match.iloc[0])
    tier = _tier_for(base.points)
    return ClientFideliteDetail(**base.model_dump(), avantages=tier["avantages"])
