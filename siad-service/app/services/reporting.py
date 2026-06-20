"""Module D — Reporting : synthèse consolidée + recommandations IA."""

from app.core.security import Role
from app.llm.recommendations import generate_recommendations
from app.schemas.reporting import Recommandations, Synthese
from app.services import campagnes as svc_cam
from app.services import clients as svc_cli
from app.services import commerciaux as svc_com
from app.services import finances as svc_fin


def _contexte(role: Role) -> dict:
    fin = svc_fin.finances_kpis()
    cli = svc_cli.sante_clients()
    ctx = {
        "periode": fin.periode,
        "ca_mois": round(fin.ca_mois),
        "croissance_mensuelle_pct": fin.croissance_mensuelle_pct,
        "cac": round(fin.cac),
        "taux_marge_pct": fin.taux_marge_pct,
        "nb_clients_a_risque": cli.nb_a_risque,
        "nb_churn_predit": cli.nb_churn_predit,
        "ltv_totale": round(cli.ltv_totale),
    }
    if role == Role.RESPONSABLE:
        ctx["taux_conversion_global_pct"] = svc_com.performance_commerciaux().taux_conversion_global_pct
        ctx["cpl_moyen"] = svc_cam.evaluation_campagnes().cpl_moyen
    return ctx


def synthese(role: Role) -> Synthese:
    ctx = _contexte(role)
    reco, src = generate_recommendations(ctx)
    return Synthese(periode=ctx["periode"], points_cles=ctx, recommandations=reco, source_reco=src)


def recommandations(role: Role) -> Recommandations:
    reco, src = generate_recommendations(_contexte(role))
    return Recommandations(recommandations=reco, source=src)
