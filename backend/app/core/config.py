from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    database_url: str = "postgresql://postgres:postgres@localhost:5432/guest_house"
    secret_key: str = "change-me-to-a-long-random-string"
    access_token_expire_minutes: int = 480
    cors_origins: str = "http://localhost:5173"
    app_name: str = "Guest House Tenant Tracker"
    debug: bool = False

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
