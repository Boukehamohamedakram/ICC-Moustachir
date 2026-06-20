"""Client LLM — Gemini (gratuit). Import paresseux : aucune dépendance au runtime
si la clé n'est pas configurée. Renvoie None en l'absence de clé -> repli par règles.
"""

from app.core.config import get_settings

SYSTEM = (
    "Tu es l'assistant décisionnel du SIAD de Moustachir. À partir de KPIs déjà "
    "calculés, tu rédiges des recommandations d'action concises, concrètes et "
    "chiffrées, en français. Tu n'inventes jamais de chiffre : tu n'utilises que "
    "ceux fournis. Réponds par une liste de 3 à 5 recommandations, une par ligne."
)


def generate(prompt: str) -> str | None:
    settings = get_settings()
    if not settings.gemini_api_key:
        return None
    try:
        import google.generativeai as genai

        genai.configure(api_key=settings.gemini_api_key)
        model = genai.GenerativeModel(settings.gemini_model, system_instruction=SYSTEM)
        resp = model.generate_content(prompt)
        return (resp.text or "").strip() or None
    except Exception:
        # En cas d'erreur réseau/quota, on retombe sur les règles.
        return None
