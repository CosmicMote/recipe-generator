import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _normalize_base_path(value: str | None) -> str:
    """Normalize BASE_PATH to '' (root) or a '/foo' prefix with no trailing slash."""
    value = (value or "").strip().strip("/")
    return f"/{value}" if value else ""


@dataclass(frozen=True)
class Settings:
    anthropic_api_key: str | None = os.getenv("ANTHROPIC_API_KEY") or None
    unsplash_access_key: str | None = os.getenv("UNSPLASH_ACCESS_KEY") or None
    anthropic_model: str = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5")
    db_path: str = os.getenv("RECIPE_DB_PATH", "data/recipes.db")
    base_path: str = _normalize_base_path(os.getenv("BASE_PATH"))


settings = Settings()
