from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    model_config = SettingsConfigDict(env_file=".env")

    DATABASE_URL: str = "sqlite:///./address_book.db"
    APP_NAME: str = "Address Book API"
    DEBUG: bool = False


# Single shared instance used throughout the app
settings = Settings()
