"""
01_extract_to_csv.py
====================
RÔLE : Lire chaque fichier source (Excel multi-onglets + CSV) et exporter
       chaque onglet utile en CSV propre dans data/csv_export/.

POURQUOI CETTE ÉTAPE :
- Les fichiers Excel ont plusieurs onglets → pandas ne lit qu'un seul par défaut
- Les colonnes sont parfois dans le mauvais ordre (Workshop 2)
- Certains onglets ont des colonnes vides parasites (None, None, ...)
- Le CSV est le format universel : lisible par Power BI, Looker Studio, n'importe quel outil

COMMENT LANCER :
    python 01_extract_to_csv.py

SORTIE :
    data/csv_export/
    ├── workshops_all.csv              (1 510 lignes, tous les 4 ateliers fusionnés)
    ├── workshop_1_communication.csv
    ├── workshop_2_comptabilite.csv
    ├── workshop_3_leadership.csv
    ├── workshop_4_business.csv
    ├── prospection_evenementielle.csv (531 lignes, onglet "liste finale")
    ├── prospection_mailing.csv        (531 lignes, onglet "mailing liste finale")
    ├── campagnes_marketing.csv        (465 lignes, déjà CSV → copie propre)
    ├── leads_classique.csv            (210 lignes)
    ├── clients.csv                    (84 lignes avec health score + churn)
    ├── missions.csv                   (270 lignes)
    ├── finance_mensuelle.csv          (17 lignes)
    └── rfm_clients.csv                (84 lignes)
"""

import pandas as pd
from openpyxl import load_workbook
from pathlib import Path

# ── Chemins ──────────────────────────────────────────────────────────────────
RAW   = Path("data/raw")
OUT   = Path("data/csv_export")
OUT.mkdir(parents=True, exist_ok=True)

# Fichiers source (à placer dans data/raw/)
F_WEBSITE    = RAW / "website__1_.xlsx"
F_EVENE      = RAW / "Prospection_Evenementielle.xlsx"
F_CLASSIQUE  = RAW / "Prospection_Classique.xlsx"
F_CAMPAGNES  = RAW / "Campagnes_Marketing.csv"


# ─────────────────────────────────────────────────────────────────────────────
# 1. WEBSITE — 4 onglets workshops
# ─────────────────────────────────────────────────────────────────────────────
print("📂 Lecture website__1_.xlsx ...")

wb = load_workbook(F_WEBSITE, read_only=True)

# Mapping onglet → traitement spécifique
# Workshop 2 a les colonnes dans l'ordre : full_name | phone_number | email_address
# Workshop 3 n'a pas de colonne téléphone
WORKSHOP_CONFIG = {
    "Workshop1 Communication and Emo": {
        "cols": [0, 1, 2],
        "names": ["full_name", "email_address", "phone_number"],
        "label": "Communication & Émotions"
    },
    "Workshop 2 Comptabilité, Fiscal": {
        "cols": [0, 1, 2],
        "names": ["full_name", "phone_number", "email_address"],   # ordre inversé !
        "label": "Comptabilité & Fiscalité"
    },
    "workshop 3 Leadership et manage": {
        "cols": [0, 1],
        "names": ["full_name", "email_address"],                   # pas de tel
        "label": "Leadership & Management"
    },
    "Workshop 4 Business Management": {
        "cols": [0, 1, 2],
        "names": ["full_name", "email_address", "phone_number"],
        "label": "Business Management"
    },
}

all_workshops = []

for sheet_name, cfg in WORKSHOP_CONFIG.items():
    ws = wb[sheet_name]
    rows = list(ws.iter_rows(min_row=2, values_only=True))  # skip header row
    
    records = []
    for row in rows:
        # Ne garder que les colonnes utiles, ignorer les None parasites
        values = [row[i] if i < len(row) else None for i in cfg["cols"]]
        if any(v is not None for v in values):
            records.append(values)
    
    df = pd.DataFrame(records, columns=cfg["names"])
    
    # Normaliser les colonnes manquantes
    for col in ["full_name", "email_address", "phone_number"]:
        if col not in df.columns:
            df[col] = None
    
    df = df[["full_name", "email_address", "phone_number"]]  # ordre standard
    df["workshop"] = cfg["label"]
    df["phone_number"] = df["phone_number"].astype(str).str.replace(r"\.0$", "", regex=True)
    df = df.dropna(subset=["full_name"])  # supprimer les lignes vraiment vides
    
    # Export individuel
    slug = cfg["label"].lower().replace(" ", "_").replace("&", "et").replace(",", "")[:30]
    df.to_csv(OUT / f"workshop_{slug}.csv", index=False, encoding="utf-8-sig")
    print(f"  ✓ {sheet_name}: {len(df)} lignes → workshop_{slug}.csv")
    
    all_workshops.append(df)

# Export fusionné tous workshops
df_workshops = pd.concat(all_workshops, ignore_index=True)
df_workshops.to_csv(OUT / "workshops_all.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ FUSION : {len(df_workshops)} contacts totaux → workshops_all.csv")


# ─────────────────────────────────────────────────────────────────────────────
# 2. PROSPECTION ÉVÉNEMENTIELLE — 2 onglets
# ─────────────────────────────────────────────────────────────────────────────
print("\n📂 Lecture Prospection_Evenementielle.xlsx ...")

# Onglet principal
df_ev = pd.read_excel(F_EVENE, sheet_name="liste finale")
df_ev.to_csv(OUT / "prospection_evenementielle.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ liste finale: {len(df_ev)} lignes → prospection_evenementielle.csv")

# Onglet mailing (utile pour les campagnes email)
df_mail = pd.read_excel(F_EVENE, sheet_name="mailing liste finale")
df_mail.to_csv(OUT / "prospection_mailing.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ mailing liste: {len(df_mail)} lignes → prospection_mailing.csv")


# ─────────────────────────────────────────────────────────────────────────────
# 3. PROSPECTION CLASSIQUE — 5 onglets
# ─────────────────────────────────────────────────────────────────────────────
print("\n📂 Lecture Prospection_Classique.xlsx ...")

CLASSIQUE_SHEETS = {
    "Leads_Classique":   "leads_classique.csv",
    "Clients":           "clients.csv",
    "Missions":          "missions.csv",
    "Finance_Mensuelle": "finance_mensuelle.csv",
    "RFM_Clients":       "rfm_clients.csv",
}

for sheet, filename in CLASSIQUE_SHEETS.items():
    df = pd.read_excel(F_CLASSIQUE, sheet_name=sheet)
    df.to_csv(OUT / filename, index=False, encoding="utf-8-sig")
    print(f"  ✓ {sheet}: {len(df)} lignes → {filename}")


# ─────────────────────────────────────────────────────────────────────────────
# 4. CAMPAGNES MARKETING — déjà CSV, on le copie proprement
# ─────────────────────────────────────────────────────────────────────────────
print("\n📂 Lecture Campagnes_Marketing.csv ...")

df_camp = pd.read_csv(F_CAMPAGNES)
# Renommer la colonne avec tiret (problématique en Python)
df_camp = df_camp.rename(columns={"service-Moustachir Com": "service_moustachir_com"})
df_camp.to_csv(OUT / "campagnes_marketing.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ Campagnes: {len(df_camp)} lignes → campagnes_marketing.csv")


# ─────────────────────────────────────────────────────────────────────────────
print("\n✅ Extraction terminée.")
print(f"   Fichiers dans : {OUT.resolve()}/")
print(f"   Total CSV générés : {len(list(OUT.glob('*.csv')))}")
