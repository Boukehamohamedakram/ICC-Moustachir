"""Module A — Santé financière (depuis Finance_Mensuelle)."""

import pandas as pd

from app.data import source
from app.schemas.finances import FinancesKPIs, RevenueByBU, SerieMois


def finances_kpis() -> FinancesKPIs:
    fin = source.finance()
    last = fin.iloc[-1]

    cl = source.clients()
    by_bu = cl.groupby("service_souscrit")["montant_signe_dzd"].sum().sort_values(ascending=False)
    total = float(by_bu.sum()) or 1.0
    revenue_par_bu = [
        RevenueByBU(bu=str(k), revenue=float(v), share_pct=round(100 * float(v) / total, 1))
        for k, v in by_bu.items()
    ]
    serie = [
        SerieMois(periode=str(r.periode), ca=float(r.ca_dzd), marge=float(r.marge_dzd))
        for r in fin.itertuples()
    ]
    cr = last["taux_croissance_pct"]
    return FinancesKPIs(
        periode=str(last["periode"]),
        ca_mois=float(last["ca_dzd"]),
        ca_cumule=float(fin["ca_dzd"].sum()),
        croissance_mensuelle_pct=float(cr) if pd.notna(cr) else 0.0,
        cac=float(last["cac_dzd"]),
        taux_marge_pct=float(last["taux_marge_pct"]),
        budget_marketing=float(last["budget_marketing_dzd"]),
        nouveaux_clients=int(last["nouveaux_clients"]),
        revenue_par_bu=revenue_par_bu,
        serie_mensuelle=serie,
    )
