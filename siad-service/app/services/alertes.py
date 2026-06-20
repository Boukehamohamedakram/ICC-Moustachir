"""Moteur d'alertes — zones de danger, agrégées depuis tous les modules."""

from app.core.security import Role
from app.schemas.alertes import Alerte, FluxAlertes
from app.services import campagnes as svc_camp
from app.services import clients as svc_clients
from app.services import commerciaux as svc_comm
from app.services import relation as svc_relation


def _build_all() -> list[Alerte]:
    out: list[Alerte] = []

    sc = svc_clients.sante_clients()
    for c in sc.clients:
        if c.zone == "rouge" or c.proba_churn >= 0.5:
            out.append(Alerte(
                niveau="rouge", module="client", type="churn",
                message=f"{c.full_name} en risque de départ (proba {c.proba_churn:.0%}, zone {c.zone}).",
                ref=c.client_id,
            ))

    rc = svc_relation.relation_client()
    for c in rc.clients_inactifs:
        out.append(Alerte(
            niveau="jaune", module="relation", type="inactivite",
            message=f"{c.full_name} sans activité ({c.interactions_30j} interaction/30j, statut {c.statut}).",
            ref=c.client_id,
        ))

    pc = svc_comm.performance_commerciaux()
    for a in pc.commerciaux:
        if a.leads_total >= 3 and a.signes == 0:
            out.append(Alerte(
                niveau="rouge", module="commerciaux", type="zero_conversion",
                message=f"{a.salesman} : {a.leads_total} leads, aucune signature.", ref=a.salesman,
            ))

    ec = svc_camp.evaluation_campagnes()
    for ca in ec.canaux:
        if ca.cpl and ca.cpl > 5000:
            out.append(Alerte(
                niveau="jaune", module="campagnes", type="cpl_eleve",
                message=f"Canal {ca.canal} : CPL élevé ({ca.cpl:,.0f} DZD).", ref=ca.canal,
            ))
        if ca.leads >= 10 and ca.signes == 0:
            out.append(Alerte(
                niveau="rouge", module="campagnes", type="zero_conversion",
                message=f"Canal {ca.canal} : {ca.leads} leads, aucune signature.", ref=ca.canal,
            ))
    return out


def flux_alertes(role: Role) -> FluxAlertes:
    alertes = _build_all()
    if role == Role.CA:
        # Le CA a une vision macro : seul le risque client (stratégique) lui remonte.
        alertes = [a for a in alertes if a.module == "client"]
    nb_rouge = sum(1 for a in alertes if a.niveau == "rouge")
    nb_jaune = sum(1 for a in alertes if a.niveau == "jaune")
    return FluxAlertes(nb_total=len(alertes), nb_rouge=nb_rouge, nb_jaune=nb_jaune, alertes=alertes)
