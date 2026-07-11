import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    anthropic_api_key: str | None = os.getenv("ANTHROPIC_API_KEY") or None
    unsplash_access_key: str | None = os.getenv("UNSPLASH_ACCESS_KEY") or None
    anthropic_model: str = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5")
    db_path: str = os.getenv("RECIPE_DB_PATH", "data/recipes.db")


settings = Settings()
