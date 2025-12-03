"""Application Configuration"""
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "PowerSage"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_PREFIX: str = "/api/v1"
    
    MAX_FILE_SIZE: int = 10 * 1024 * 1024
    ALLOWED_EXTENSIONS: list = [".pdf", ".jpg", ".jpeg", ".png"]
    UPLOAD_DIR: str = "uploads"
    MODEL_PATH: str = "models/pipeline_bill_predictor.pkl"
    
    DEFAULT_EMISSION_FACTOR: float = 0.82
    DEFAULT_DEGRADATION_RATE: float = 0.005
    DEFAULT_COST_PER_KWP: float = 50000
    DEFAULT_TARIFF: float = 8.0
    DEFAULT_INFLATION: float = 0.05
    SYSTEM_LIFE_YEARS: int = 25
    
    STATE_YIELDS: dict = {
        "Rajasthan": 1700, "Gujarat": 1650, "Maharashtra": 1550,
        "Tamil Nadu": 1600, "Karnataka": 1580, "default": 1500,
    }
    
    SQLITE_DB_PATH: str = Field(default="data/app.db")
    SECRET_KEY: str = Field(default="powersage-secure-secret-key-2025-12-03")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 43200  # 30 days
    
    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()


def get_solar_yield(state: Optional[str] = None) -> float:
    if state and state in settings.STATE_YIELDS:
        return settings.STATE_YIELDS[state]
    return settings.STATE_YIELDS["default"]
