from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "MROprog"
    app_env: str = "development"
    database_url: str = "sqlite:///./mroprog-dev.db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
