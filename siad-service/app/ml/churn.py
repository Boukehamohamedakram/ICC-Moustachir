"""Scoring du risque de churn (départ client).

Modèle de classification entraîné sur le dataset Clients (cible flag_churn_risk).
Si l'artefact n'existe pas encore, on retombe proprement sur le flag fourni par
le DW — le service reste fonctionnel.
"""

from pathlib import Path

import joblib
import pandas as pd

FEATURES = [
    "score_nps",
    "interactions_30j",
    "anciennete_jours",
    "delai_reponse_h",
    "missions_12m",
]
ARTIFACT = Path(__file__).resolve().parent / "artifacts" / "churn_model.pkl"


def load_model():
    if ARTIFACT.exists():
        return joblib.load(ARTIFACT)
    return None


def predict_proba(df: pd.DataFrame) -> pd.Series:
    """Renvoie la probabilité de churn (0..1) pour chaque ligne de df."""
    model = load_model()
    if model is None:
        # Fallback : pas de modèle entraîné -> on utilise le flag du DW si présent.
        base = df.get("flag_churn_risk")
        if base is not None:
            return base.astype(float)
        return pd.Series(0.0, index=df.index)

    X = df[FEATURES].fillna(df[FEATURES].median(numeric_only=True))
    proba = model.predict_proba(X)[:, 1]
    return pd.Series(proba, index=df.index)
