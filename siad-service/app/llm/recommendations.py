"""Génère des recommandations à partir des KPIs.

1) Si Gemini est configuré -> recommandations en langage naturel (le LLM ne fait
   que rédiger, à partir de chiffres déjà calculés).
2) Sinon -> repli déterministe par règles (toujours fonctionnel, sans clé).
"""

from app.llm import client


def _build_prompt(ctx: dict) -> str:
    lignes = [f"- {k} : {v}" for k, v in ctx.items()]
    return "KPIs du mois :\n" + "\n".join(lignes) + "\n\nDonne 3 à 5 recommandations d'action."


def _regles(ctx: dict) -> list[str]:
    reco: list[str] = []
    croissance = ctx.get("croissance_mensuelle_pct", 0) or 0
    cac = ctx.get("cac", 0) or 0
    churn = ctx.get("nb_churn_predit", 0) or 0
    a_risque = ctx.get("nb_clients_a_risque", 0) or 0
    cpl = ctx.get("cpl_moyen")
    conv = ctx.get("taux_conversion_global_pct", 0) or 0

    if churn:
        reco.append(
            f"{churn} client(s) en risque de churn détecté(s) : déclencher une "
            f"intervention prioritaire (appel + offre de rétention) cette semaine."
        )
    if a_risque:
        reco.append(
            f"{a_risque} client(s) en zone rouge/jaune : activer le programme de "
            f"fidélité et un suivi rapproché."
        )
    if croissance < 0:
        reco.append(
            f"Croissance négative ({croissance:+.1f}%) : analyser les missions perdues "
            f"et réactiver le pipeline commercial."
        )
    if cac and cpl and cpl > cac:
        reco.append(
            f"Le CPL marketing ({cpl:,.0f} DZD) dépasse le CAC ({cac:,.0f} DZD) : "
            f"revoir le ciblage des campagnes payantes."
        )
    if conv < 20:
        reco.append(
            f"Taux de conversion commercial faible ({conv:.1f}%) : renforcer la "
            f"relance des leads qualifiés et le coaching des agents sous-performants."
        )
    if not reco:
        reco.append("Indicateurs sains ce mois : maintenir le rythme et capitaliser sur les segments fidèles.")
    return reco[:5]


def generate_recommendations(ctx: dict) -> tuple[list[str], str]:
    """Renvoie (recommandations, source) où source vaut 'gemini' ou 'regles'."""
    texte = client.generate(_build_prompt(ctx))
    if texte:
        items = [l.lstrip("-•* ").strip() for l in texte.splitlines() if l.strip()]
        if items:
            return items[:5], "gemini"
    return _regles(ctx), "regles"
