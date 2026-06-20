"""Volet opérationnel — Module A : performance des commerciaux (Leads_Classique)."""

import pandas as pd

from app.data import source
from app.schemas.commerciaux import PerfCommercial, PerformanceCommerciaux

EN_COURS = {"Lead", "RDV réalisé", "Proposition envoyée"}


def performance_commerciaux() -> PerformanceCommerciaux:
    le = source.leads_classique()
    rows = []
    for sm, g in le.groupby("salesman"):
        total = len(g)
        signes = int((g["statut_lead"] == "Signé").sum())
        en_cours = int(g["statut_lead"].isin(EN_COURS).sum())
        cycle = g.loc[g["statut_lead"] == "Signé", "cycle_vente_jours"].mean()
        rows.append(
            PerfCommercial(
                salesman=str(sm),
                leads_total=total,
                leads_en_cours=en_cours,
                signes=signes,
                taux_conversion_pct=round(100 * signes / total, 1) if total else 0.0,
                cycle_vente_moyen_jours=round(float(cycle), 1) if pd.notna(cycle) else None,
                ca_genere=float(g["montant_signe_dzd"].fillna(0).sum()),
            )
        )
    rows.sort(key=lambda x: x.taux_conversion_pct, reverse=True)

    total_leads = len(le)
    total_signes = int((le["statut_lead"] == "Signé").sum())
    return PerformanceCommerciaux(
        nb_commerciaux=len(rows),
        leads_total=total_leads,
        taux_conversion_global_pct=round(100 * total_signes / total_leads, 1) if total_leads else 0.0,
        commerciaux=rows,
    )
