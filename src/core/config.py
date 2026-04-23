from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict, TomlConfigSettingsSource

from src.infrastructure.db.config import DBConfig
from src.infrastructure.mq.config import MQConfig

PROJECT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(dotenv_path=Path(PROJECT_DIR, "deployment/.env"))
CONFIG_PATH = Path(PROJECT_DIR, "config/config.toml")


class AppConfig(BaseModel):
    debug: bool
    api_key: str
    outbox_poll_interval: int = 5


class Config(BaseSettings):
    app: AppConfig
    db: DBConfig
    mq: MQConfig

    model_config = SettingsConfigDict(toml_file=CONFIG_PATH)

    @classmethod
    def settings_customise_sources(
            cls,
            settings_cls: type[BaseSettings],
            init_settings: PydanticBaseSettingsSource,
            env_settings: PydanticBaseSettingsSource,
            dotenv_settings: PydanticBaseSettingsSource,
            file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (TomlConfigSettingsSource(settings_cls),)

@lru_cache
def load_config() -> Config:
    return Config()  # type: ignore
