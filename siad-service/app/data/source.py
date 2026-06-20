"""Couche d'accès aux données.

En mode SAMPLE (aucun DW branché), on lit les fichiers embarqués — ce sont les
vrais datasets de Moustachir. La même interface sera réimplémentée sur le Data
Warehouse en production : les services ne changent pas, seule cette couche change.

Le SIAD LIT uniquement : aucune écriture.
"""

from functools import lru_cache
from pathlib import Path

import pandas as pd

SAMPLES = Path(__file__).resolve().parent / "samples"
_PC = SAMPLES / "Prospection_Classique.xlsx"


@lru_cache
def clients() -> pd.DataFrame:
    return pd.read_excel(_PC, sheet_name="Clients")


@lru_cache
def rfm() -> pd.DataFrame:
    return pd.read_excel(_PC, sheet_name="RFM_Clients")


@lru_cache
def missions() -> pd.DataFrame:
    return pd.read_excel(_PC, sheet_name="Missions")


@lru_cache
def finance() -> pd.DataFrame:
    return pd.read_excel(_PC, sheet_name="Finance_Mensuelle").sort_values("periode")


@lru_cache
def leads_classique() -> pd.DataFrame:
    df = pd.read_excel(_PC, sheet_name="Leads_Classique")
    df["salesman"] = df["salesman"].astype(str).str.strip().str.title()
    return df


@lru_cache
def campagnes() -> pd.DataFrame:
    return pd.read_csv(SAMPLES / "Campagnes_Marketing.csv")


@lru_cache
def evenementiel() -> pd.DataFrame:
    return pd.read_excel(SAMPLES / "Prospection_Evenementielle.xlsx", sheet_name="liste finale")
