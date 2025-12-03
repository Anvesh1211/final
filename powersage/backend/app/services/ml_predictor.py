"""ML Predictor"""
import logging
from pathlib import Path
from typing import Dict, Any
from ..core.config import settings

logger = logging.getLogger(__name__)


class MLPredictor:
    CITIES = ["Pune", "Mumbai", "Delhi", "Bangalore", "Chennai"]
    UTILITY_COMPANIES = ["MSEDCL", "Tata Power", "BSES", "BESCOM"]
    
    def __init__(self):
        self.model = None
        self.model_loaded = False
        self._load()
    
    def _load(self):
        path = Path(settings.MODEL_PATH)
        if not path.exists():
            return
        try:
            import joblib
            self.model = joblib.load(path)
            self.model_loaded = True
            logger.info(f"Model loaded: {path}")
        except Exception as e:
            logger.error(f"Model load failed: {e}")
    
    def predict_bill(self, monthly_kwh: float, tariff_rate: float, city: str = "Pune") -> Dict[str, Any]:
        predicted = monthly_kwh * tariff_rate
        return {"predicted_bill": round(predicted, 2), "method": "calculation", "confidence": 0.7}
    
    def full_prediction(self, monthly_kwh: float, tariff_rate: float, city: str = "Pune", company: str = "MSEDCL") -> Dict[str, Any]:
        bill = self.predict_bill(monthly_kwh, tariff_rate, city)
        annual = monthly_kwh * 12
        return {
            "bill_prediction": bill,
            "solar_insights": {
                "annual_consumption_kwh": annual,
                "recommended_solar_kwp": round(annual * 0.8 / 1500, 2),
            }
        }


ml_predictor = MLPredictor()
