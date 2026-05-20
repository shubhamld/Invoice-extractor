from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()

class Settings(BaseSettings):
    gemini_api_key: str
    database_url: str
    rate_limit: str
    jwt_secret: str
    jwt_expiry_days: int
    model_name: str = "gemini-2.5-flash"
    poppler_path: str = ""
    cors_origins: list[str] = []
    max_file_size: str = "10"
    debug: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()