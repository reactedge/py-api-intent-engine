import json
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
    )

    frontend_url: str = Field(
        default="http://localhost,http://localhost:5173",
        validation_alias=AliasChoices("ALLOWED_ORIGINS", "FRONTEND_URL"),
    )
    env: str = "dev"
    openai_api_key: str | None = None
    intent_prompt_url: str | None = None
    recommendation_prompt_url: str | None = None
    attribute_setting_url: str | None = None
    openai_performance: float = 0.2
    openai_model: str = "gpt-4o-mini"
    cdn_folder: str = "cdn"
    cdn_directory: str = str(BASE_DIR / "cdn")

    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.frontend_url.split(",") if origin.strip()]


settings = Settings()


def output_config():
    config = settings.model_dump(exclude={"openai_api_key"})
    print(
        f"  + [BOOT] Loaded configuration: {json.dumps(config, indent=2)}",
        flush=True
    )
