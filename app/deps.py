"""FastAPI dependency callables."""

from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from fastapi_clerk_auth import ClerkConfig, ClerkHTTPBearer  # type: ignore
from openai import OpenAI

from app.core.config import Settings


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()


clerk_bearer = ClerkHTTPBearer(
    config=ClerkConfig(jwks_url=get_settings().clerk_jwks_url),
)


def get_openai_client(
    settings: Annotated[Settings, Depends(get_settings)],
) -> OpenAI:
    """Return an OpenAI client configured for OpenRouter."""
    return OpenAI(base_url=settings.openrouter_base_url, api_key=settings.openrouter_api_key)