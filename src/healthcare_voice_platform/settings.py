from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None, env_prefix="", extra="ignore")

    # OpenAI
    openai_api_key: str
    openai_model: str = "gpt-4o-mini"
    openai_realtime_model: str = "gpt-4o-mini-realtime-preview"
    voice: str = "ash"
    sample_rate: int = 24000

    # Browser agent
    browser_use_api_key: str | None = None
    headless_browser: bool = True

    # Healthcare API endpoints (sandbox defaults)
    eligibility_api_url: str = "https://sandbox.payerapi.example.com/eligibility"
    claims_api_url: str = "https://sandbox.payerapi.example.com/claims"
    prior_auth_api_url: str = "https://sandbox.payerapi.example.com/prior-auth"
    pharmacy_api_url: str = "https://sandbox.payerapi.example.com/pharmacy"
    provider_api_url: str = "https://sandbox.payerapi.example.com/provider-directory"

    # Logging
    log_level: str = "INFO"


def load_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
