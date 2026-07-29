from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg2://rme_user:rme_password@localhost:5432/rme_db"
    secret_key: str = "change-this-to-a-random-secret-in-production"
    access_token_expire_minutes: int = 480
    environment: str = "development"
    app_name: str = "Rekam Medis Elektronik (RME)"


settings = Settings()
