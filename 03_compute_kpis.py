"""
03_compute_kpis.py
==================
RÔLE : Calculer tous les KPIs métier à partir des données propres,
       et exporter des tableaux d'analyse prêts à visualiser.

KPIs CALCULÉS :
  Funnel commercial global
  Taux de conversion par canal (prospection classique)
  Performance par vendeur
  Ticket moyen et marge par service
  Cycle de vente moyen
  Performance par événement
  CPL (coût par lead) et conversion campagnes Meta
  Analyse financière mensuelle (CA, marge, croissance)
  Health score clients (répartition)

COMMENT LANCER :
    python 03_compute_kpis.py
    (après 01 et 02)

SORTIE :
    outputs/
    ├── kpi_funnel_global.csv
    ├── kpi_conversion_par_canal.csv
    ├── kpi_performance_vendeur.csv
    ├── kpi_performance_service.csv
    ├── kpi_performance_evenement.csv
    ├── kpi_campagnes_meta.csv
    ├── kpi_finance_mensuelle.csv
    └── kpi_clients_health.csv
"""

import pandas as pd
import numpy as np
from pathlib import Path

SRC = Path("data/clean")
OUT = Path("outputs")
OUT.mkdir(parents=True, exist_ok=True)


# ─────────────────────────────────────────────────────────────────────────────
# CHARGEMENT
# ─────────────────────────────────────────────────────────────────────────────
df_cl   = pd.read_csv(SRC / "leads_classique_clean.csv", parse_dates=["date_premier_contact", "date_rdv", "date_signature"])
df_ev   = pd.read_csv(SRC / "evenementielle_clean.csv",  parse_dates=["date_evenement"])
df_camp = pd.read_csv(SRC / "campagnes_clean.csv",       parse_dates=["date_lead", "created_time"])
df_cli  = pd.read_csv(SRC / "clients_clean.csv",         parse_dates=["date_signature"])
df_fin  = pd.read_csv(SRC / "finance_clean.csv",         parse_dates=["periode"])
df_rfm  = pd.read_csv(SRC / "rfm_clean.csv")
df_mis  = pd.read_csv(SRC / "missions_clean.csv")


# ─────────────────────────────────────────────────────────────────────────────
# 1. FUNNEL GLOBAL (toutes sources)
# ─────────────────────────────────────────────────────────────────────────────
print("📊 Calcul funnel global ...")

# Statuts par source → niveaux funnel
FUNNEL_CLASSIQUE = {
    "Lead":                  1,
    "RDV réalisé":           2,
    "Proposition envoyée":   3,
    "Perdu":                 None,
    "Signé":                 4,
}
FUNNEL_EVENE = {
    "À contacter":   1,
    "Contacté":      1,
    "RDV planifié":  2,
    "RDV réalisé":   2,
    "Perdu":         None,
    "Signé":         4,
}
FUNNEL_CAMP = {
    "Non qualifié":    None,
    "Lead qualifié":   1,
    "Signé":           4,
}

funnel_rows = [
    # source, étape, nb
    {"source": "Prospection classique",    "etape": "Leads totaux",    "nb": len(df_cl)},
    {"source": "Prospection classique",    "etape": "RDV réalisés",    "nb": len(df_cl[df_cl["rdv_realise"]==1])},
    {"source": "Prospection classique",    "etape": "Propositions",    "nb": len(df_cl[df_cl["statut_lead"]=="Proposition envoyée"])},
    {"source": "Prospection classique",    "etape": "Signés",          "nb": df_cl["is_signe"].sum()},
    
    {"source": "Prospection événementielle", "etape": "Leads totaux",  "nb": len(df_ev)},
    {"source": "Prospection événementielle", "etape": "RDV (planifié+réalisé)", "nb": len(df_ev[df_ev["statut_suivi"].isin(["RDV planifié","RDV réalisé"])])},
    {"source": "Prospection événementielle", "etape": "Signés",        "nb": df_ev["is_signe"].sum()},
    
    {"source": "Campagnes Meta",           "etape": "Leads totaux",    "nb": len(df_camp)},
    {"source": "Campagnes Meta",           "etape": "Leads qualifiés", "nb": df_camp["is_qualifie"].sum()},
    {"source": "Campagnes Meta",           "etape": "Signés",          "nb": df_camp["is_signe"].sum()},
]

df_funnel = pd.DataFrame(funnel_rows)
# Taux de conversion : signés / total par source
totaux = {
    "Prospection classique":       len(df_cl),
    "Prospection événementielle":  len(df_ev),
    "Campagnes Meta":              len(df_camp),
}
signés = {
    "Prospection classique":       df_cl["is_signe"].sum(),
    "Prospection événementielle":  df_ev["is_signe"].sum(),
    "Campagnes Meta":              df_camp["is_signe"].sum(),
}
df_funnel["taux_conversion_pct"] = df_funnel["source"].map(
    {s: round(signés[s] / totaux[s] * 100, 1) for s in totaux}
)

df_funnel.to_csv(OUT / "kpi_funnel_global.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ kpi_funnel_global.csv")
print(df_funnel.to_string(index=False))


# ─────────────────────────────────────────────────────────────────────────────
# 2. CONVERSION PAR CANAL (prospection classique)
# ─────────────────────────────────────────────────────────────────────────────
print("\n📊 Taux de conversion par canal ...")

grp = df_cl.groupby("canal_source")
canal_stats = pd.DataFrame({
    "nb_leads":         grp.size(),
    "nb_rdv":           grp["rdv_realise"].sum(),
    "nb_signes":        grp["is_signe"].sum(),
    "montant_total":    grp["montant_signe_dzd"].sum(),
    "ticket_moyen":     grp["montant_signe_dzd"].mean().round(0),
}).reset_index()

canal_stats["taux_rdv_pct"]    = (canal_stats["nb_rdv"]    / canal_stats["nb_leads"] * 100).round(1)
canal_stats["taux_signe_pct"]  = (canal_stats["nb_signes"] / canal_stats["nb_leads"] * 100).round(1)
canal_stats = canal_stats.sort_values("taux_signe_pct", ascending=False)

canal_stats.to_csv(OUT / "kpi_conversion_par_canal.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ kpi_conversion_par_canal.csv")
print(canal_stats[["canal_source","nb_leads","nb_signes","taux_signe_pct","ticket_moyen"]].to_string(index=False))


# ─────────────────────────────────────────────────────────────────────────────
# 3. PERFORMANCE PAR VENDEUR
# ─────────────────────────────────────────────────────────────────────────────
print("\n📊 Performance par vendeur ...")

df_signed = df_cl[df_cl["is_signe"] == 1].copy()
vendeur_stats = df_signed.groupby("salesman").agg(
    nb_signes         = ("is_signe",           "sum"),
    ca_total          = ("montant_signe_dzd",   "sum"),
    ticket_moyen      = ("montant_signe_dzd",   "mean"),
    cycle_moyen_jours = ("cycle_vente_jours",   "mean"),
    marge_pct_moy     = ("marge_pct",           "mean"),
).reset_index()

vendeur_stats["ticket_moyen"]      = vendeur_stats["ticket_moyen"].round(0)
vendeur_stats["cycle_moyen_jours"] = vendeur_stats["cycle_moyen_jours"].round(1)
vendeur_stats["marge_pct_moy"]     = vendeur_stats["marge_pct_moy"].round(1)
vendeur_stats = vendeur_stats.sort_values("ca_total", ascending=False)

vendeur_stats.to_csv(OUT / "kpi_performance_vendeur.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ kpi_performance_vendeur.csv")
print(vendeur_stats.to_string(index=False))


# ─────────────────────────────────────────────────────────────────────────────
# 4. PERFORMANCE PAR SERVICE
# ─────────────────────────────────────────────────────────────────────────────
print("\n📊 Performance par service ...")

service_stats = df_cl.groupby("desired_service").agg(
    nb_leads     = ("desired_service",   "count"),
    nb_signes    = ("is_signe",          "sum"),
    ca_total     = ("montant_signe_dzd", "sum"),
    ticket_moyen = ("montant_signe_dzd", "mean"),
    marge_pct    = ("marge_pct",         "mean"),
    cycle_jours  = ("cycle_vente_jours", "mean"),
).reset_index()

service_stats["taux_signe_pct"] = (service_stats["nb_signes"] / service_stats["nb_leads"] * 100).round(1)
service_stats["ticket_moyen"]   = service_stats["ticket_moyen"].round(0)
service_stats["marge_pct"]      = service_stats["marge_pct"].round(1)
service_stats["cycle_jours"]    = service_stats["cycle_jours"].round(1)
service_stats = service_stats.sort_values("ca_total", ascending=False)

service_stats.to_csv(OUT / "kpi_performance_service.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ kpi_performance_service.csv")
print(service_stats.to_string(index=False))


# ─────────────────────────────────────────────────────────────────────────────
# 5. PERFORMANCE PAR ÉVÉNEMENT
# ─────────────────────────────────────────────────────────────────────────────
print("\n📊 Performance par événement ...")

ev_stats = df_ev.groupby("nom_evenement").agg(
    nb_prospects    = ("nom_evenement",   "count"),
    nb_signes       = ("is_signe",        "sum"),
    nb_rdv          = pd.NamedAgg("statut_suivi", lambda x: x.isin(["RDV réalisé","RDV planifié"]).sum()),
    nb_perdus       = pd.NamedAgg("statut_suivi", lambda x: (x == "Perdu").sum()),
    date_evenement  = ("date_evenement",  "first"),
).reset_index()

ev_stats["taux_signe_pct"] = (ev_stats["nb_signes"]  / ev_stats["nb_prospects"] * 100).round(1)
ev_stats["taux_rdv_pct"]   = (ev_stats["nb_rdv"]     / ev_stats["nb_prospects"] * 100).round(1)
ev_stats["taux_perdu_pct"] = (ev_stats["nb_perdus"]  / ev_stats["nb_prospects"] * 100).round(1)
ev_stats = ev_stats.sort_values("nb_signes", ascending=False)

ev_stats.to_csv(OUT / "kpi_performance_evenement.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ kpi_performance_evenement.csv")
print(ev_stats[["nom_evenement","nb_prospects","nb_signes","taux_signe_pct","taux_rdv_pct"]].to_string(index=False))


# ─────────────────────────────────────────────────────────────────────────────
# 6. CAMPAGNES META ADS
# ─────────────────────────────────────────────────────────────────────────────
print("\n📊 Analyse campagnes Meta ...")

camp_stats = df_camp.groupby("budget_campagne_dzd").agg(
    nb_leads      = ("statut_lead",                "count"),
    nb_qualifies  = ("is_qualifie",                "sum"),
    nb_signes     = ("is_signe",                   "sum"),
).reset_index()

camp_stats["taux_qualification_pct"] = (camp_stats["nb_qualifies"] / camp_stats["nb_leads"] * 100).round(1)
camp_stats["taux_signe_pct"]         = (camp_stats["nb_signes"]    / camp_stats["nb_leads"] * 100).round(1)
camp_stats["cpl_dzd"]                = (camp_stats["budget_campagne_dzd"] / camp_stats["nb_leads"]).round(0)
camp_stats["cp_signe_dzd"]           = (camp_stats["budget_campagne_dzd"] / camp_stats["nb_signes"].replace(0, np.nan)).round(0)

# Par service
camp_service = df_camp.groupby("service_moustachir_com").agg(
    nb_leads     = ("statut_lead",  "count"),
    nb_signes    = ("is_signe",     "sum"),
).reset_index()
camp_service["taux_signe_pct"] = (camp_service["nb_signes"] / camp_service["nb_leads"] * 100).round(1)

camp_stats.to_csv(OUT / "kpi_campagnes_meta.csv", index=False, encoding="utf-8-sig")
camp_service.to_csv(OUT / "kpi_campagnes_meta_par_service.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ kpi_campagnes_meta.csv")
print(camp_stats.to_string(index=False))
print("\n  Par service :")
print(camp_service.to_string(index=False))


# ─────────────────────────────────────────────────────────────────────────────
# 7. FINANCE MENSUELLE
# ─────────────────────────────────────────────────────────────────────────────
print("\n📊 Analyse finance mensuelle ...")

df_fin["marge_pct"]         = (df_fin["marge_dzd"] / df_fin["ca_dzd"] * 100).round(1)
df_fin["taux_croissance_pct"] = df_fin["taux_croissance_pct"].round(1)

# CA total et marge par année
fin_annuel = df_fin.groupby("annee").agg(
    ca_total    = ("ca_dzd",       "sum"),
    marge_total = ("marge_dzd",    "sum"),
    nb_clients  = ("nouveaux_clients", "sum"),
    budget_mktg = ("budget_marketing_dzd", "sum"),
).reset_index()
fin_annuel["marge_pct"] = (fin_annuel["marge_total"] / fin_annuel["ca_total"] * 100).round(1)
fin_annuel["cac_moy"]   = (fin_annuel["budget_mktg"] / fin_annuel["nb_clients"]).round(0)

df_fin.to_csv(OUT / "kpi_finance_mensuelle.csv", index=False, encoding="utf-8-sig")
fin_annuel.to_csv(OUT / "kpi_finance_annuelle.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ kpi_finance_mensuelle.csv + kpi_finance_annuelle.csv")
print(fin_annuel.to_string(index=False))


# ─────────────────────────────────────────────────────────────────────────────
# 8. HEALTH SCORE CLIENTS + CHURN
# ─────────────────────────────────────────────────────────────────────────────
print("\n📊 Analyse clients health score ...")

health_dist = df_cli["health_zone"].value_counts().reset_index()
health_dist.columns = ["health_zone", "nb_clients"]
health_dist["pct"] = (health_dist["nb_clients"] / len(df_cli) * 100).round(1)

churn_risk = df_cli[df_cli["flag_churn_risk"] == 1][["full_name","company","health_score","health_zone","statut_client"]]

health_dist.to_csv(OUT / "kpi_clients_health.csv", index=False, encoding="utf-8-sig")
churn_risk.to_csv(OUT / "kpi_clients_churn_risk.csv", index=False, encoding="utf-8-sig")
print(f"  ✓ kpi_clients_health.csv")
print(health_dist.to_string(index=False))
print(f"\n  Clients à risque churn : {len(churn_risk)}")

# RFM segments
rfm_dist = df_rfm["segment_rfm"].value_counts().reset_index()
rfm_dist.columns = ["segment", "nb_clients"]
rfm_dist.to_csv(OUT / "kpi_rfm_segments.csv", index=False, encoding="utf-8-sig")
print(f"\n  Segments RFM:")
print(rfm_dist.to_string(index=False))


# ─────────────────────────────────────────────────────────────────────────────
print("\n✅ Tous les KPIs calculés.")
print(f"   Fichiers dans : {OUT.resolve()}/")
csv_files = list(OUT.glob("*.csv"))
for f in sorted(csv_files):
    df_tmp = pd.read_csv(f)
    print(f"   {f.name:<45} {len(df_tmp)} lignes")
