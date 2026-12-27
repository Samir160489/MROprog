from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "MROprog"
    app_env: str = "development"
    database_url: str = "sqlite:///./mroprog-dev.db"
    jwt_secret_key: str = ""
    access_token_minutes: int = 15

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
