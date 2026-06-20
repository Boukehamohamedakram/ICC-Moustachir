"""Volet opérationnel — Module B : évaluation des campagnes (marketing + événementiel)."""

import pandas as pd

from app.data import source
from app.schemas.campagnes import EvaluationCampagnes, PerfCanal


def evaluation_campagnes() -> EvaluationCampagnes:
    canaux: list[PerfCanal] = []

    # 1) Campagnes marketing payantes
    cm = source.campagnes()
    for canal, g in cm.groupby("canal_marketing"):
        leads = len(g)
        signes = int((g["statut_lead"] == "Signé").sum())
        # Budget : somme des budgets de campagne distincts du canal (à affiner selon la sémantique réelle).
        budget = float(pd.to_numeric(g["budget_campagne_dzd"], errors="coerce").dropna().unique().sum())
        canaux.append(
            PerfCanal(
                canal=str(canal),
                leads=leads,
                signes=signes,
                taux_conversion_pct=round(100 * signes / leads, 1) if leads else 0.0,
                budget=budget,
                cpl=round(budget / leads, 0) if leads and budget else None,
            )
        )

    # 2) Événementiel (pas de budget rattaché)
    ev = source.evenementiel()
    leads = len(ev)
    signes = int((ev["statut_suivi"] == "Signé").sum())
    canaux.append(
        PerfCanal(
            canal="Événementiel",
            leads=leads,
            signes=signes,
            taux_conversion_pct=round(100 * signes / leads, 1) if leads else 0.0,
            budget=0.0,
            cpl=None,
        )
    )

    leads_total = sum(c.leads for c in canaux)
    budget_total = sum(c.budget for c in canaux)
    leads_payants = sum(c.leads for c in canaux if c.budget)
    cpl_moyen = round(budget_total / leads_payants, 0) if leads_payants and budget_total else None
    return EvaluationCampagnes(
        leads_total=leads_total,
        budget_total=budget_total,
        cpl_moyen=cpl_moyen,
        canaux=canaux,
    )
