from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")
    admin_database_url: str = ""
    reader_database_url: str = ""
    bird_admin_url: str = ""
    bird_reader_url: str = ""
    openrouter_api_key: str = ""
    llm_base_url: str = "https://openrouter.ai/api/v1"
    llm_model: str = "anthropic/claude-haiku-5.5"
    max_run_cost_usd: float = 2.0
    daily_demo_budget_usd: float = 0.50

settings = Settings()
