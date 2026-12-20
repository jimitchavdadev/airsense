from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AirSense Pollution Intelligence API"
    app_env: str = "development"
    log_level: str = "INFO"
    secret_key: str = "dev-secret-key-change-in-production-32chars"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    database_url: str = "postgresql+asyncpg://airsense:airsense_dev@localhost:5411/airsense"
    cors_origins: str = "http://localhost:3101,http://127.0.0.1:3101"

    mqtt_enabled: bool = False
    mqtt_host: str = "localhost"
    mqtt_port: int = 1881
    mqtt_topic: str = "airsense/stations/+/telemetry"

    kafka_enabled: bool = False
    kafka_bootstrap_servers: str = "localhost:9101"
    kafka_topic: str = "airsense.telemetry.raw"

    auto_seed_demo: bool = True

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
