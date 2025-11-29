"""
Application Configuration Settings
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # App Configuration
    APP_NAME: str = "ImReady - Solar Estimation Tool"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # API Configuration
    API_PREFIX: str = "/api/v1"
    
    # File Upload Settings
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: list = [".pdf", ".jpg", ".jpeg", ".png"]
    UPLOAD_DIR: str = "uploads"
    
    # Model Paths
    MODEL_PATH: str = "models/pipeline_bill_predictor.pkl"
    
    # Solar Calculation Constants
    DEFAULT_SOLAR_YIELD: float = 4.5  # kWh per kWp per day (India avg)
    DEFAULT_EMISSION_FACTOR: float = 0.82  # kg CO2 per kWh (India grid)
    DEFAULT_SYSTEM_LOSSES: float = 0.14  # 14% system losses
    DEFAULT_DEGRADATION_RATE: float = 0.005  # 0.5% annual degradation
    
    # Financial Defaults
    DEFAULT_SOLAR_COST_PER_KWP: float = 50000  # INR per kWp installed
    DEFAULT_GRID_TARIFF: float = 8.0  # INR per kWh
    DEFAULT_INFLATION_RATE: float = 0.05  # 5% annual tariff inflation
    DEFAULT_SYSTEM_LIFE: int = 25  # years
    
    # Regional Solar Yields (kWh/kWp/year)
    REGIONAL_SOLAR_YIELDS: dict = {
        "north": 1500,
        "south": 1600,
        "east": 1400,
        "west": 1550,
        "central": 1500,
        "default": 1500
    }
    
    # State-wise specific yields
    STATE_SOLAR_YIELDS: dict = {
        "Rajasthan": 1700,
        "Gujarat": 1650,
        "Maharashtra": 1550,
        "Tamil Nadu": 1600,
        "Karnataka": 1580,
        "Andhra Pradesh": 1620,
        "Telangana": 1600,
        "Madhya Pradesh": 1520,
        "Punjab": 1480,
        "Haryana": 1500,
        "Uttar Pradesh": 1450,
        "Delhi": 1480,
        "West Bengal": 1400,
        "Kerala": 1450,
        "default": 1500
    }
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()


def get_solar_yield(state: Optional[str] = None, region: Optional[str] = None) -> float:
    """Get solar yield based on state or region"""
    if state and state in settings.STATE_SOLAR_YIELDS:
        return settings.STATE_SOLAR_YIELDS[state]
    if region and region.lower() in settings.REGIONAL_SOLAR_YIELDS:
        return settings.REGIONAL_SOLAR_YIELDS[region.lower()]
    return settings.STATE_SOLAR_YIELDS["default"]

