from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    provider_base_url: str = "https://economia.awesomeapi.com.br/json/last"
    http_timeout_seconds: float = 5.0
    http_max_retries: int = 2
    service_name: str = "exchange"

    model_config = SettingsConfigDict(
        env_prefix="EXCHANGE_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()




