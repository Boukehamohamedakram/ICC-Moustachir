"""
04_visualize.py
===============
RÔLE : Générer les graphiques d'analyse à partir des KPIs calculés.
       Tous les graphiques sont sauvegardés dans outputs/charts/.

GRAPHIQUES GÉNÉRÉS :
  1. Funnel de conversion (barh horizontal, toutes sources)
  2. Taux de conversion par canal (bar + annotation)
  3. Performance vendeurs (CA + ticket moyen)
  4. Répartition CA par service (bar horizontal)
  5. Évolution CA mensuel (ligne + barre marge)
  6. Performance par événement (grouped bar)
  7. Campagnes Meta : CPL et taux de conversion
  8. Health score clients (donut)
  9. Segments RFM (donut)

COMMENT LANCER :
    python 04_visualize.py
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from pathlib import Path

SRC  = Path("outputs")
OUT  = Path("outputs/charts")
OUT.mkdir(parents=True, exist_ok=True)

# Style global
plt.rcParams.update({
    "font.family":      "DejaVu Sans",
    "figure.facecolor": "white",
    "axes.facecolor":   "white",
    "axes.spines.top":  False,
    "axes.spines.right":False,
    "axes.grid":        True,
    "grid.alpha":       0.3,
    "grid.linestyle":   "--",
    "font.size":        11,
})

COLORS = {
    "teal":   "#1D9E75",
    "purple": "#7F77DD",
    "amber":  "#EF9F27",
    "coral":  "#D85A30",
    "blue":   "#378ADD",
    "gray":   "#888780",
}

def fmt_dzd(x, _):
    """Formatte les axes en millions DZD."""
    if x >= 1_000_000:
        return f"{x/1_000_000:.1f}M"
    elif x >= 1_000:
        return f"{x/1_000:.0f}K"
    return str(int(x))


# ─────────────────────────────────────────────────────────────────────────────
# 1. FUNNEL GLOBAL
# ─────────────────────────────────────────────────────────────────────────────
print("📈 Graphique 1 : Funnel global ...")

df = pd.read_csv(SRC / "kpi_funnel_global.csv")

fig, axes = plt.subplots(1, 3, figsize=(14, 5))
sources = df["source"].unique()
palette = [COLORS["teal"], COLORS["purple"], COLORS["amber"]]

for ax, src, color in zip(axes, sources, palette):
    sub = df[df["source"] == src].sort_values("nb", ascending=True)
    bars = ax.barh(sub["etape"], sub["nb"], color=color, alpha=0.85)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + max(sub["nb"]) * 0.02, bar.get_y() + bar.get_height()/2,
                f"{int(w)}", va="center", fontsize=10)
    ax.set_title(src, fontsize=11, fontweight="bold", pad=8)
    ax.set_xlabel("Nombre")
    ax.set_xlim(0, max(sub["nb"]) * 1.2)

fig.suptitle("Funnel de conversion — toutes sources", fontsize=13, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(OUT / "01_funnel_global.png", dpi=150, bbox_inches="tight")
plt.close()
print("  ✓ 01_funnel_global.png")


# ─────────────────────────────────────────────────────────────────────────────
# 2. CONVERSION PAR CANAL
# ─────────────────────────────────────────────────────────────────────────────
print("📈 Graphique 2 : Conversion par canal ...")

df = pd.read_csv(SRC / "kpi_conversion_par_canal.csv").sort_values("taux_signe_pct", ascending=False)

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(df["canal_source"], df["taux_signe_pct"], color=COLORS["teal"], alpha=0.85, zorder=3)

for bar, val in zip(bars, df["taux_signe_pct"]):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f"{val:.1f}%", ha="center", va="bottom", fontsize=10, fontweight="bold")

# Ligne moyenne
moy = df["taux_signe_pct"].mean()
ax.axhline(moy, color=COLORS["coral"], linestyle="--", linewidth=1.2, label=f"Moyenne : {moy:.1f}%")
ax.legend(fontsize=10)

ax.set_ylabel("Taux de conversion (%)")
ax.set_title("Taux de conversion (Signé) par canal — Prospection classique",
             fontsize=12, fontweight="bold", pad=10)
ax.set_ylim(0, df["taux_signe_pct"].max() * 1.3)

# Annotation volumes
for i, (_, row) in enumerate(df.iterrows()):
    ax.text(i, -2.5, f"n={int(row['nb_leads'])}", ha="center", fontsize=9, color=COLORS["gray"])

plt.tight_layout()
plt.savefig(OUT / "02_conversion_par_canal.png", dpi=150, bbox_inches="tight")
plt.close()
print("  ✓ 02_conversion_par_canal.png")


# ─────────────────────────────────────────────────────────────────────────────
# 3. PERFORMANCE VENDEURS
# ─────────────────────────────────────────────────────────────────────────────
print("📈 Graphique 3 : Performance vendeurs ...")

df = pd.read_csv(SRC / "kpi_performance_vendeur.csv").sort_values("ca_total", ascending=False).head(8)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

# CA total
bars1 = ax1.barh(df["salesman"][::-1], df["ca_total"][::-1], color=COLORS["purple"], alpha=0.85)
for bar in bars1:
    w = bar.get_width()
    ax1.text(w + 5000, bar.get_y() + bar.get_height()/2,
             f"{w/1000:.0f}K DZD", va="center", fontsize=9)
ax1.set_title("CA total généré (DZD)", fontsize=11, fontweight="bold")
ax1.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_dzd))

# Ticket moyen
bars2 = ax2.barh(df["salesman"][::-1], df["ticket_moyen"][::-1], color=COLORS["amber"], alpha=0.85)
for bar in bars2:
    w = bar.get_width()
    ax2.text(w + 2000, bar.get_y() + bar.get_height()/2,
             f"{w/1000:.0f}K DZD", va="center", fontsize=9)
ax2.set_title("Ticket moyen par deal (DZD)", fontsize=11, fontweight="bold")
ax2.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_dzd))

fig.suptitle("Performance commerciale par vendeur", fontsize=13, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(OUT / "03_performance_vendeurs.png", dpi=150, bbox_inches="tight")
plt.close()
print("  ✓ 03_performance_vendeurs.png")


# ─────────────────────────────────────────────────────────────────────────────
# 4. RÉPARTITION CA PAR SERVICE
# ─────────────────────────────────────────────────────────────────────────────
print("📈 Graphique 4 : CA par service ...")

df = pd.read_csv(SRC / "kpi_performance_service.csv").sort_values("ca_total", ascending=True)

fig, ax = plt.subplots(figsize=(10, 5))
colors = [COLORS["teal"], COLORS["purple"], COLORS["amber"], COLORS["coral"], COLORS["blue"]]
bars = ax.barh(df["desired_service"], df["ca_total"],
               color=colors[:len(df)], alpha=0.85)

for bar, row in zip(bars, df.itertuples()):
    w = bar.get_width()
    ax.text(w + 5000, bar.get_y() + bar.get_height()/2,
            f"{w/1000:.0f}K DZD  |  {row.nb_signes} deals  |  {row.taux_signe_pct:.0f}%",
            va="center", fontsize=9)

ax.set_xlabel("CA total (DZD)")
ax.set_title("CA total et taux de conversion par service", fontsize=12, fontweight="bold", pad=10)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_dzd))
ax.set_xlim(0, df["ca_total"].max() * 1.55)

plt.tight_layout()
plt.savefig(OUT / "04_ca_par_service.png", dpi=150, bbox_inches="tight")
plt.close()
print("  ✓ 04_ca_par_service.png")


# ─────────────────────────────────────────────────────────────────────────────
# 5. ÉVOLUTION CA MENSUEL
# ─────────────────────────────────────────────────────────────────────────────
print("📈 Graphique 5 : Évolution CA mensuel ...")

df = pd.read_csv(SRC / "kpi_finance_mensuelle.csv", parse_dates=["periode"])
df = df.sort_values("periode")

fig, ax1 = plt.subplots(figsize=(13, 5))

# Barres CA
ax1.bar(df["periode"], df["ca_dzd"]/1_000_000, color=COLORS["teal"], alpha=0.6,
        width=20, label="CA (M DZD)")

# Ligne marge
ax2 = ax1.twinx()
ax2.plot(df["periode"], df["taux_marge_pct"], color=COLORS["coral"],
         linewidth=2, marker="o", markersize=4, label="Taux marge %")
ax2.set_ylabel("Taux de marge (%)", color=COLORS["coral"])
ax2.tick_params(axis="y", labelcolor=COLORS["coral"])
ax2.set_ylim(50, 80)

# Annotations taux croissance si positif
for _, row in df[df["taux_croissance_pct"].notna()].iterrows():
    color = COLORS["teal"] if row["taux_croissance_pct"] >= 0 else COLORS["coral"]
    ax1.text(row["periode"], row["ca_dzd"]/1_000_000 + 0.05,
             f"{row['taux_croissance_pct']:+.0f}%",
             ha="center", fontsize=8, color=color, fontweight="bold")

ax1.set_ylabel("CA (millions DZD)")
ax1.set_xlabel("")
ax1.set_title("Évolution du CA mensuel et taux de marge — Moustachir 2025-2026",
              fontsize=12, fontweight="bold", pad=10)

# Légende combinée
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=10)

fig.autofmt_xdate(rotation=45)
plt.tight_layout()
plt.savefig(OUT / "05_evolution_ca_mensuel.png", dpi=150, bbox_inches="tight")
plt.close()
print("  ✓ 05_evolution_ca_mensuel.png")


# ─────────────────────────────────────────────────────────────────────────────
# 6. PERFORMANCE PAR ÉVÉNEMENT
# ─────────────────────────────────────────────────────────────────────────────
print("📈 Graphique 6 : Performance événements ...")

df = pd.read_csv(SRC / "kpi_performance_evenement.csv")
# Noms courts
df["nom_court"] = df["nom_evenement"].str.replace("Forum ", "").str.replace(" Alger","").str[:20]

x = np.arange(len(df))
width = 0.25

fig, ax = plt.subplots(figsize=(12, 5))
b1 = ax.bar(x - width, df["nb_prospects"], width, label="Prospects", color=COLORS["gray"], alpha=0.7)
b2 = ax.bar(x,          df["nb_rdv"],       width, label="RDV",       color=COLORS["purple"], alpha=0.85)
b3 = ax.bar(x + width,  df["nb_signes"],    width, label="Signés",    color=COLORS["teal"], alpha=0.85)

for bar in b3:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, h + 0.3,
            f"{int(h)}", ha="center", va="bottom", fontsize=9, fontweight="bold")

ax.set_xticks(x)
ax.set_xticklabels(df["nom_court"], rotation=20, ha="right", fontsize=10)
ax.set_ylabel("Nombre")
ax.set_title("Performance par événement de prospection", fontsize=12, fontweight="bold", pad=10)
ax.legend(fontsize=10)

plt.tight_layout()
plt.savefig(OUT / "06_performance_evenements.png", dpi=150, bbox_inches="tight")
plt.close()
print("  ✓ 06_performance_evenements.png")


# ─────────────────────────────────────────────────────────────────────────────
# 7. CAMPAGNES META
# ─────────────────────────────────────────────────────────────────────────────
print("📈 Graphique 7 : Campagnes Meta ...")

df = pd.read_csv(SRC / "kpi_campagnes_meta.csv")
df["label"] = df["budget_campagne_dzd"].apply(lambda x: f"Budget {x/1000:.0f}K DZD")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))

# CPL
ax1.bar(df["label"], df["cpl_dzd"], color=COLORS["amber"], alpha=0.85)
for i, (_, row) in enumerate(df.iterrows()):
    ax1.text(i, row["cpl_dzd"] + 5, f"{row['cpl_dzd']:.0f} DZD", ha="center", fontsize=10)
ax1.set_title("Coût par lead (CPL)", fontsize=11, fontweight="bold")
ax1.set_ylabel("DZD / lead")

# Taux conversion
ax2.bar(df["label"], df["taux_signe_pct"], color=COLORS["coral"], alpha=0.85)
for i, (_, row) in enumerate(df.iterrows()):
    ax2.text(i, row["taux_signe_pct"] + 0.2, f"{row['taux_signe_pct']:.1f}%", ha="center", fontsize=10)
ax2.set_title("Taux de conversion (Signé)", fontsize=11, fontweight="bold")
ax2.set_ylabel("%")

fig.suptitle("Analyse des campagnes Facebook/Instagram Ads", fontsize=12, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(OUT / "07_campagnes_meta.png", dpi=150, bbox_inches="tight")
plt.close()
print("  ✓ 07_campagnes_meta.png")


# ─────────────────────────────────────────────────────────────────────────────
# 8. HEALTH SCORE + RFM (Donuts)
# ─────────────────────────────────────────────────────────────────────────────
print("📈 Graphique 8 : Health score + RFM ...")

df_health = pd.read_csv(SRC / "kpi_clients_health.csv")
df_rfm    = pd.read_csv(SRC / "kpi_rfm_segments.csv")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5))

# Health score
h_colors = [COLORS["coral"], COLORS["amber"], COLORS["teal"]]
wedges1, texts1, autotexts1 = ax1.pie(
    df_health["nb_clients"],
    labels=df_health["health_zone"],
    autopct="%1.0f%%",
    colors=h_colors,
    pctdistance=0.75,
    wedgeprops={"width": 0.55}
)
for t in autotexts1:
    t.set_fontsize(11)
    t.set_fontweight("bold")
ax1.set_title("Répartition health score clients", fontsize=11, fontweight="bold")

# Ajouter chiffres absolus
for i, (_, row) in enumerate(df_health.iterrows()):
    wedges1[i].set_label(f"{row['health_zone']} ({row['nb_clients']})")
ax1.legend(fontsize=9, loc="lower center", bbox_to_anchor=(0.5, -0.12))

# RFM
r_colors = [COLORS["purple"], COLORS["teal"], COLORS["amber"]]
wedges2, texts2, autotexts2 = ax2.pie(
    df_rfm["nb_clients"],
    labels=df_rfm["segment"],
    autopct="%1.0f%%",
    colors=r_colors,
    pctdistance=0.75,
    wedgeprops={"width": 0.55}
)
for t in autotexts2:
    t.set_fontsize(11)
    t.set_fontweight("bold")
ax2.set_title("Segments RFM clients", fontsize=11, fontweight="bold")
for i, (_, row) in enumerate(df_rfm.iterrows()):
    wedges2[i].set_label(f"{row['segment']} ({row['nb_clients']})")
ax2.legend(fontsize=9, loc="lower center", bbox_to_anchor=(0.5, -0.12))

plt.tight_layout()
plt.savefig(OUT / "08_health_rfm.png", dpi=150, bbox_inches="tight")
plt.close()
print("  ✓ 08_health_rfm.png")


print(f"\n✅ Tous les graphiques générés dans : {OUT.resolve()}/")
