"""Entraîne le modèle de churn et l'enregistre dans app/ml/artifacts/churn_model.pkl

Usage (depuis le dossier siad-service) :
    python scripts/train_churn.py
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.data import source
from app.ml.churn import ARTIFACT, FEATURES


def main():
    df = source.clients()
    X = df[FEATURES].fillna(df[FEATURES].median(numeric_only=True))
    y = df["flag_churn_risk"].astype(int)

    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])

    auc = cross_val_score(pipe, X, y, cv=5, scoring="roc_auc").mean()
    acc = cross_val_score(pipe, X, y, cv=5, scoring="accuracy").mean()

    pipe.fit(X, y)
    ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipe, ARTIFACT)

    print(f"Churn entraine sur {len(df)} clients ({int(y.sum())} a risque).")
    print(f"  AUC (5-fold)      : {auc:.3f}")
    print(f"  Accuracy (5-fold) : {acc:.3f}")
    print(f"  Artefact          : {ARTIFACT}")


if __name__ == "__main__":
    main()
