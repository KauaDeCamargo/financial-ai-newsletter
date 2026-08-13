"""Configuration loading and validation for the newsletter application."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    tavily_api_key: str
    email_address: str | None
    email_password: str | None
    recipients: tuple[str, ...]


def _split_recipients(value: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in value.split(",") if item.strip())


def load_settings(require_ai_keys: bool = True) -> Settings:
    """Load settings without ever logging secrets."""
    load_dotenv()
    settings = Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        tavily_api_key=os.getenv("TAVILY_API_KEY", ""),
        email_address=os.getenv("EMAIL_ADDRESS") or None,
        email_password=os.getenv("EMAIL_PASSWORD") or None,
        recipients=_split_recipients(os.getenv("RECIPIENTS", "")),
    )
    if require_ai_keys:
        missing = [
            name
            for name, value in {
                "OPENAI_API_KEY": settings.openai_api_key,
                "TAVILY_API_KEY": settings.tavily_api_key,
            }.items()
            if not value
        ]
        if missing:
            raise RuntimeError(f"Variáveis obrigatórias ausentes: {', '.join(missing)}")
    return settings
