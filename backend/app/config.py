import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel


BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


class Settings(BaseModel):
    model: str
    base_url: str
    api_key: str


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings(
        model=os.getenv("LLM_MODEL", "liheroAI-mini"),
        base_url=os.getenv("LLM_BASE_URL", ""),
        api_key=os.getenv("LLM_API_KEY", ""),
    )
    if not settings.base_url or not settings.api_key:
        raise RuntimeError(
            "Missing LLM_BASE_URL or LLM_API_KEY. "
            "Copy backend/.env.example to backend/.env and fill it in."
        )
    return settings
