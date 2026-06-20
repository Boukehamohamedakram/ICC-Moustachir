from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration du service SIAD."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "SIAD Moustachir"

    # Auth : secret partagé avec Auth.js (la plateforme signe le JWT).
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"

    # Data Warehouse en lecture seule. Vide => mode SAMPLE (lit les fichiers embarqués).
    dw_url: str | None = None
    demo_mode: bool = True

    cors_origins: str = "http://localhost:3000"

    # Couche LLM (recommandations) — Gemini (gratuit). Vide => fallback par règles.
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-1.5-flash"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def sample_mode(self) -> bool:
        """Aucun DW branché => on sert les vrais chiffres depuis les fichiers échantillons."""
        return not self.dw_url


@lru_cache
def get_settings() -> Settings:
    return Settings()
