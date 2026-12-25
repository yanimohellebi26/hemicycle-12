"""Application settings loaded from environment / .env (spec §0.3).

Fail-fast config: required secrets are validated at startup. Never hardcode keys.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- LLM provider keys (optional individually; router checks per active agent) ---
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    gemini_api_key: str | None = None
    xai_api_key: str | None = None
    deepseek_api_key: str | None = None
    mistral_api_key: str | None = None
    # Aggregators / free-tier hosts for the "local-intent" agents (API-only start).
    groq_api_key: str | None = None
    cerebras_api_key: str | None = None
    huggingface_api_key: str | None = None
    openrouter_api_key: str | None = None
    cohere_api_key: str | None = None
    # Vertex AI (Gemini billed to a Google Cloud billing account, e.g. the free
    # trial credit, which AI Studio keys cannot use). API key bound to a service
    # account holding roles/aiplatform.user; models are called as "vertex/<name>".
    vertex_api_key: str | None = None
    vertex_project: str | None = None
    vertex_location: str = "global"

    # --- Infrastructure ---
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "hemicycle_12"
    postgres_user: str = "hemicycle"
    postgres_password: str = "change_me"
    qdrant_url: str = "http://localhost:6333"

    # Opt-in 3rd RAG layer (Cohere rerank). Off by default so Config C never
    # spends Cohere credit unless explicitly enabled and a key is present.
    rag_rerank: bool = False

    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql+psycopg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    """Cached singleton accessor."""
    return Settings()
