"""
ML Predictor Service
Uses trained model to predict electricity bill and derive solar recommendations
"""
import joblib
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class MLPredictor:
    """
    Machine Learning predictor for electricity bill estimation
    and solar capacity recommendations
    """
    
    # Feature columns expected by the model
    FEATURE_COLUMNS = [
        "Fan", "Refrigerator", "AirConditioner", "Television",
        "Monitor", "MotorPump", "Month", "City", "Company",
        "MonthlyHours", "TariffRate"
    ]
    
    # Default appliance counts for commercial/industrial
    COMMERCIAL_DEFAULTS = {
        "Fan": 20,
        "Refrigerator": 5,
        "AirConditioner": 10,
        "Television": 5,
        "Monitor": 15,
        "MotorPump": 2
    }
    
    # Common utility companies
    UTILITY_COMPANIES = [
        "MSEDCL", "Tata Power Company Ltd.", "NHPC", 
        "Power Grid Corp", "BSES", "BESCOM", "TNEB",
        "Jyoti Structure", "Ratnagiri Gas and Power Pvt. Ltd. (RGPPL)"
    ]
    
    # Major cities in India
    CITIES = [
        "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
        "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Lucknow",
        "Vadodara", "Shimla", "Chandigarh"
    ]
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize predictor with model path
        
        Args:
            model_path: Path to the trained model pickle file
        """
        self.model = None
        self.model_loaded = False
        
        if model_path:
            self.load_model(model_path)
    
    def load_model(self, model_path: str) -> bool:
        """
        Load the trained model from file
        
        Args:
            model_path: Path to model file
            
        Returns:
            True if loaded successfully
        """
        try:
            path = Path(model_path)
            if not path.exists():
                logger.warning(f"Model file not found: {model_path}")
                return False
            
            self.model = joblib.load(path)
            self.model_loaded = True
            logger.info(f"Model loaded successfully from {model_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.model_loaded = False
            return False
    
    def estimate_monthly_hours(self, units_consumed: float, tariff_rate: float) -> float:
        """
        Estimate monthly hours based on units consumed
        This is a reverse calculation from the original training data pattern
        
        Args:
            units_consumed: Monthly kWh consumption
            tariff_rate: Electricity tariff rate
            
        Returns:
            Estimated monthly hours
        """
        # Based on the training data pattern, MonthlyHours correlates with bill amount
        # Rough estimation: units = hours * average_load_factor
        # Average load factor assumed to be around 8 kWh per hour of operation
        return units_consumed / 8
    
    def predict_bill(
        self,
        monthly_kwh: float,
        tariff_rate: float,
        city: str = "Pune",
        company: str = "MSEDCL",
        month: int = None,
        appliances: Optional[Dict[str, int]] = None
    ) -> Dict[str, Any]:
        """
        Predict electricity bill using ML model
        
        Args:
            monthly_kwh: Monthly consumption in kWh
            tariff_rate: Tariff rate in INR/kWh
            city: City name
            company: Utility company name
            month: Month number (1-12)
            appliances: Dictionary of appliance counts
            
        Returns:
            Dictionary with prediction results
        """
        if not self.model_loaded:
            # Fallback to simple calculation if model not loaded
            logger.warning("Model not loaded, using simple calculation")
            predicted_bill = monthly_kwh * tariff_rate
            return {
                "predicted_bill": round(predicted_bill, 2),
                "method": "simple_calculation",
                "confidence": 0.6
            }
        
        # Use defaults if appliances not provided
        if appliances is None:
            appliances = self.COMMERCIAL_DEFAULTS.copy()
        
        # Set month to current if not provided
        if month is None:
            from datetime import datetime
            month = datetime.now().month
        
        # Estimate monthly hours from consumption
        monthly_hours = self.estimate_monthly_hours(monthly_kwh, tariff_rate)
        
        # Validate city and company
        if city not in self.CITIES:
            city = "Pune"  # Default
        if company not in self.UTILITY_COMPANIES:
            company = "MSEDCL"  # Default
        
        # Create input dataframe
        input_data = {
            "Fan": appliances.get("Fan", 10),
            "Refrigerator": appliances.get("Refrigerator", 5),
            "AirConditioner": appliances.get("AirConditioner", 5),
            "Television": appliances.get("Television", 3),
            "Monitor": appliances.get("Monitor", 10),
            "MotorPump": appliances.get("MotorPump", 1),
            "Month": month,
            "City": city,
            "Company": company,
            "MonthlyHours": monthly_hours,
            "TariffRate": tariff_rate
        }
        
        df = pd.DataFrame([input_data])
        
        try:
            # Make prediction
            predicted_bill = self.model.predict(df)[0]
            
            return {
                "predicted_bill": round(predicted_bill, 2),
                "input_data": input_data,
                "method": "ml_model",
                "confidence": 0.85
            }
            
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            # Fallback
            predicted_bill = monthly_kwh * tariff_rate
            return {
                "predicted_bill": round(predicted_bill, 2),
                "method": "fallback_calculation",
                "confidence": 0.5,
                "error": str(e)
            }
    
    def derive_solar_insights(
        self,
        predicted_bill: float,
        monthly_kwh: float,
        tariff_rate: float
    ) -> Dict[str, Any]:
        """
        Derive solar installation insights from bill prediction
        
        Args:
            predicted_bill: Predicted monthly bill in INR
            monthly_kwh: Monthly consumption in kWh
            tariff_rate: Tariff rate in INR/kWh
            
        Returns:
            Dictionary with solar insights
        """
        # Solar capacity estimation
        # Assuming 120 kWh/month per 1 kWp (India average)
        estimated_solar_kwp = monthly_kwh / 120
        
        # Assuming 80% offset with solar
        solar_offset = 0.80
        offset_kwh = monthly_kwh * solar_offset
        
        # CO2 reduction (0.82 kg CO2 per kWh - India grid emission factor)
        co2_reduction_kg = offset_kwh * 0.82
        
        # Cost savings (80% of bill)
        cost_savings = predicted_bill * solar_offset
        
        # Annual projections
        annual_kwh = monthly_kwh * 12
        annual_savings = cost_savings * 12
        annual_co2_reduction = co2_reduction_kg * 12 / 1000  # Convert to tons
        
        return {
            "estimated_solar_kwp": round(estimated_solar_kwp, 2),
            "monthly_offset_kwh": round(offset_kwh, 1),
            "monthly_cost_savings": round(cost_savings, 2),
            "monthly_co2_reduction_kg": round(co2_reduction_kg, 2),
            "annual_consumption_kwh": round(annual_kwh, 1),
            "annual_cost_savings": round(annual_savings, 2),
            "annual_co2_reduction_tons": round(annual_co2_reduction, 2),
            "solar_offset_percentage": solar_offset * 100
        }
    
    def full_prediction(
        self,
        monthly_kwh: float,
        tariff_rate: float,
        city: str = "Pune",
        company: str = "MSEDCL",
        month: int = None,
        appliances: Optional[Dict[str, int]] = None
    ) -> Dict[str, Any]:
        """
        Perform full prediction with bill estimate and solar insights
        
        Args:
            monthly_kwh: Monthly consumption in kWh
            tariff_rate: Tariff rate in INR/kWh
            city: City name
            company: Utility company name
            month: Month number (1-12)
            appliances: Dictionary of appliance counts
            
        Returns:
            Complete prediction results
        """
        # Get bill prediction
        bill_prediction = self.predict_bill(
            monthly_kwh=monthly_kwh,
            tariff_rate=tariff_rate,
            city=city,
            company=company,
            month=month,
            appliances=appliances
        )
        
        # Get solar insights
        solar_insights = self.derive_solar_insights(
            predicted_bill=bill_prediction["predicted_bill"],
            monthly_kwh=monthly_kwh,
            tariff_rate=tariff_rate
        )
        
        return {
            "bill_prediction": bill_prediction,
            "solar_insights": solar_insights,
            "input_summary": {
                "monthly_kwh": monthly_kwh,
                "tariff_rate": tariff_rate,
                "city": city,
                "company": company
            }
        }


# Create singleton instance
ml_predictor = MLPredictor()


def initialize_predictor(model_path: str):
    """Initialize the ML predictor with model path"""
    global ml_predictor
    ml_predictor.load_model(model_path)

