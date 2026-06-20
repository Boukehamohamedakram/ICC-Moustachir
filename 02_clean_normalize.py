"""
02_clean_normalize.py
=====================
RÔLE : Lire les CSV bruts (data/csv_export/) et produire des versions
       nettoyées et normalisées dans data/clean/.

CE QUE CE SCRIPT FAIT CONCRÈTEMENT :
  - Conversion des dates (str → datetime)
  - Conversion des montants (str → float, erreurs → NaN)
  - Normalisation des noms de vendeurs (casse incohérente)
  - Normalisation des statuts leads (harmonisation cross-sources)
  - Suppression des colonnes vides parasites
  - Calcul de colonnes dérivées : marge_brute, marge_pct, source_propre

COMMENT LANCER :
    python 02_clean_normalize.py
    (après avoir lancé 01_extract_to_csv.py)

SORTIE :
    data/clean/
    ├── leads_classique_clean.csv
    ├── evenementielle_clean.csv
    ├── campagnes_clean.csv
    ├── workshops_clean.csv
    ├── clients_clean.csv
    ├── missions_clean.csv
    ├── finance_clean.csv
    └── rfm_clean.csv
"""

import pandas as pd
import numpy as np
from pathlib import Path

SRC  = Path("data/csv_export")
OUT  = Path("data/clean")
OUT.mkdir(parents=True, exist_ok=True)


# ─────────────────────────────────────────────────────────────────────────────
# FONCTIONS UTILITAIRES
# ─────────────────────────────────────────────────────────────────────────────

def safe_numeric(series):
    """Convertit en float, les valeurs non-numériques deviennent NaN."""
    return pd.to_numeric(series, errors="coerce")

def normalize_salesman(name):
    """Uniformise les noms vendeurs : 'TOURI Maroua' = 'Touri maroua' = 'touri maroua'."""
    if pd.isna(name):
        return None
    name = str(name).strip().lower()
    # Corrections manuelles des variantes connues
    aliases = {
        "touri maroua":         "Touri Maroua",
        "touri":                "Touri Maroua",
        "maroua":               "Touri Maroua",
        "farid":                "Farid",
        "hadjira":              "Hadjira",
        "walid":                "Walid",
        "dalel moussaousaid":   "Dalel Moussaousaid",
        "dalel":                "Dalel Moussaousaid",
        "dalal":                "Dalel Moussaousaid",
        "lina":                 "Lina",
        "safir":                "Safir",
        "younes":               "Younes",
        "rival":                "Rival",
        "bahnas younes":        "Bahnas Younes",
        "semmar belkacem":      "Semmar Belkacem",
        "hadjer raissi":        "Raissi Hadjer",
        "raissi hadjer":        "Raissi Hadjer",
        "abdelbasset":          "Abdelbasset",
        "yacine":               "Yacine",
    }
    return aliases.get(name, name.title())

def normalize_statut_lead(statut):
    """Harmonise les libellés de statut entre les sources."""
    if pd.isna(statut):
        return None
    mapping = {
        # Prospection classique
        "lead":                 "Lead",
        "rdv réalisé":          "RDV réalisé",
        "rdv realise":          "RDV réalisé",
        "proposition envoyée":  "Proposition envoyée",
        "proposition envoyee":  "Proposition envoyée",
        "perdu":                "Perdu",
        "signé":                "Signé",
        "signe":                "Signé",
        # Événementiel
        "contacté":             "Contacté",
        "contacte":             "Contacté",
        "rdv planifié":         "RDV planifié",
        "rdv planifie":         "RDV planifié",
        "à contacter":          "À contacter",
        "a contacter":          "À contacter",
        # Campagnes
        "lead qualifié":        "Lead qualifié",
        "lead qualifie":        "Lead qualifié",
        "non qualifié":         "Non qualifié",
        "non qualifie":         "Non qualifié",
    }
    return mapping.get(str(statut).strip().lower(), statut)


# ─────────────────────────────────────────────────────────────────────────────
# 1. LEADS CLASSIQUE
# ─────────────────────────────────────────────────────────────────────────────
print("🧹 Nettoyage leads_classique ...")

df = pd.read_csv(SRC / "leads_classique.csv")

# Dates
df["date_premier_contact"] = pd.to_datetime(df["date_premier_contact"], errors="coerce")
df["date_rdv"]             = pd.to_datetime(df["date_rdv"], errors="coerce")
df["date_signature"]       = pd.to_datetime(df["date_signature"], errors="coerce")

# Numériques
df["montant_signe_dzd"]  = safe_numeric(df["montant_signe_dzd"])
df["cout_direct_dzd"]    = safe_numeric(df["cout_direct_dzd"])
df["cycle_vente_jours"]  = safe_numeric(df["cycle_vente_jours"])
df["rdv_realise"]        = safe_numeric(df["rdv_realise"]).fillna(0).astype(int)

# Colonnes dérivées
df["marge_brute_dzd"] = df["montant_signe_dzd"] - df["cout_direct_dzd"]
df["marge_pct"]       = (df["marge_brute_dzd"] / df["montant_signe_dzd"] * 100).round(1)

# Normalisation
df["salesman"]     = df["salesman"].apply(normalize_salesman)
df["statut_lead"]  = df["statut_lead"].apply(normalize_statut_lead)

# Flag : deal signé (booléen)
df["is_signe"] = (df["statut_lead"] == "Signé").astype(int)

# Source propre : extraire le canal principal
df["canal_source"] = df["canal_source"].str.strip()

df.to_csv(OUT / "leads_classique_clean.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ {len(df)} lignes → leads_classique_clean.csv")
print(f"     Deals signés : {df['is_signe'].sum()}")
print(f"     Marge brute totale : {df['marge_brute_dzd'].sum():,.0f} DZD")


# ─────────────────────────────────────────────────────────────────────────────
# 2. PROSPECTION ÉVÉNEMENTIELLE
# ─────────────────────────────────────────────────────────────────────────────
print("\n🧹 Nettoyage événementielle ...")

df_ev = pd.read_csv(SRC / "prospection_evenementielle.csv")

df_ev["date_evenement"] = pd.to_datetime(df_ev["date_evenement"], errors="coerce")
df_ev["statut_suivi"]   = df_ev["statut_suivi"].apply(normalize_statut_lead)

# Flag signé
df_ev["is_signe"] = (df_ev["statut_suivi"] == "Signé").astype(int)

# Stage mapping (pour les rapports)
stage_order = {"idea_only": 1, "founding": 2, "seeking_funding": 3, "existing": 4}
df_ev["project_stage_order"] = df_ev["project_stage"].map(stage_order)

df_ev.to_csv(OUT / "evenementielle_clean.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ {len(df_ev)} lignes → evenementielle_clean.csv")
print(f"     Signés : {df_ev['is_signe'].sum()}")


# ─────────────────────────────────────────────────────────────────────────────
# 3. CAMPAGNES MARKETING
# ─────────────────────────────────────────────────────────────────────────────
print("\n🧹 Nettoyage campagnes marketing ...")

df_camp = pd.read_csv(SRC / "campagnes_marketing.csv")

df_camp["date_lead"]    = pd.to_datetime(df_camp["date_lead"], errors="coerce")
df_camp["created_time"] = pd.to_datetime(df_camp["created_time"], errors="coerce", utc=True)
df_camp["statut_lead"]  = df_camp["statut_lead"].apply(normalize_statut_lead)

# Flag
df_camp["is_signe"]     = (df_camp["statut_lead"] == "Signé").astype(int)
df_camp["is_qualifie"]  = (df_camp["statut_lead"] == "Lead qualifié").astype(int)

# Extraction heure de soumission (utile pour analytics)
df_camp["heure_soumission"] = df_camp["created_time"].dt.hour

df_camp.to_csv(OUT / "campagnes_clean.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ {len(df_camp)} lignes → campagnes_clean.csv")
print(f"     Signés : {df_camp['is_signe'].sum()} / Qualifiés : {df_camp['is_qualifie'].sum()}")


# ─────────────────────────────────────────────────────────────────────────────
# 4. WORKSHOPS
# ─────────────────────────────────────────────────────────────────────────────
print("\n🧹 Nettoyage workshops ...")

df_ws = pd.read_csv(SRC / "workshops_all.csv")

# Nettoyage téléphones (enlever .0 résiduel, strip espaces)
df_ws["phone_number"] = (
    df_ws["phone_number"]
    .astype(str)
    .str.replace(r"\.0$", "", regex=True)
    .str.replace(r"^nan$", "", regex=True)
    .str.strip()
)
df_ws["email_address"] = df_ws["email_address"].str.strip().str.lower()
df_ws["full_name"]     = df_ws["full_name"].str.strip()

# Supprimer les lignes sans nom ET sans email
df_ws = df_ws.dropna(subset=["full_name"])
df_ws = df_ws[df_ws["full_name"] != ""]

df_ws.to_csv(OUT / "workshops_clean.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ {len(df_ws)} contacts → workshops_clean.csv")


# ─────────────────────────────────────────────────────────────────────────────
# 5. CLIENTS (avec health score)
# ─────────────────────────────────────────────────────────────────────────────
print("\n🧹 Nettoyage clients ...")

df_cli = pd.read_csv(SRC / "clients.csv")
df_cli["date_signature"] = pd.to_datetime(df_cli["date_signature"], errors="coerce")
df_cli["montant_signe_dzd"] = safe_numeric(df_cli["montant_signe_dzd"])
df_cli["marge_brute"] = df_cli["montant_signe_dzd"] - safe_numeric(df_cli["cout_direct_dzd"])

df_cli.to_csv(OUT / "clients_clean.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ {len(df_cli)} clients → clients_clean.csv")
print(f"     Churn risk : {df_cli['flag_churn_risk'].sum()} clients")


# ─────────────────────────────────────────────────────────────────────────────
# 6. MISSIONS
# ─────────────────────────────────────────────────────────────────────────────
print("\n🧹 Nettoyage missions ...")

df_mis = pd.read_csv(SRC / "missions.csv")
for col in ["date_demarrage", "date_livraison_prevue", "date_livraison_reelle"]:
    df_mis[col] = pd.to_datetime(df_mis[col], errors="coerce")

df_mis["retard_jours"] = (
    (df_mis["date_livraison_reelle"] - df_mis["date_livraison_prevue"])
    .dt.days
    .clip(lower=0)
)

df_mis.to_csv(OUT / "missions_clean.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ {len(df_mis)} missions → missions_clean.csv")


# ─────────────────────────────────────────────────────────────────────────────
# 7. FINANCE MENSUELLE
# ─────────────────────────────────────────────────────────────────────────────
print("\n🧹 Nettoyage finance mensuelle ...")

df_fin = pd.read_csv(SRC / "finance_mensuelle.csv")
df_fin["periode"] = pd.to_datetime(df_fin["periode"], errors="coerce")
df_fin["ca_dzd"] = safe_numeric(df_fin["ca_dzd"])

df_fin.to_csv(OUT / "finance_clean.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ {len(df_fin)} mois → finance_clean.csv")


# ─────────────────────────────────────────────────────────────────────────────
# 8. RFM
# ─────────────────────────────────────────────────────────────────────────────
print("\n🧹 Nettoyage RFM ...")

df_rfm = pd.read_csv(SRC / "rfm_clients.csv")
df_rfm.to_csv(OUT / "rfm_clean.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ {len(df_rfm)} clients RFM → rfm_clean.csv")


print("\n✅ Nettoyage terminé.")
print(f"   Fichiers dans : {OUT.resolve()}/")
