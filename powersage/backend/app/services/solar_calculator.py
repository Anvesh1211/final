"""
Solar Estimation Calculator Service
Handles all solar capacity, energy, financial, and CO2 calculations
"""
from typing import List, Optional
import numpy as np
from datetime import datetime
import logging

from ..models.schemas import (
    SolarEstimationInput,
    SolarEstimationResult,
    ConsumerType
)
from ..core.config import settings, get_solar_yield

logger = logging.getLogger(__name__)


class SolarCalculator:
    """
    Comprehensive solar estimation calculator
    Handles system sizing, energy modeling, financial analysis, and environmental impact
    """
    
    # Panel specifications (typical values)
    PANEL_WATTAGE = 545  # Wp per panel (bifacial)
    PANEL_AREA = 2.58  # sq meters per panel
    
    # System configuration
    INVERTER_EFFICIENCY = 0.96
    DC_AC_RATIO = 1.2
    
    # Monthly generation factors (normalized to annual = 1.0)
    # Based on typical Indian solar irradiance patterns
    MONTHLY_FACTORS = [
        0.075,  # January
        0.080,  # February
        0.090,  # March
        0.095,  # April
        0.100,  # May
        0.085,  # June (monsoon)
        0.070,  # July (monsoon)
        0.070,  # August (monsoon)
        0.080,  # September
        0.085,  # October
        0.085,  # November
        0.085   # December
    ]
    
    # Cost breakdown (INR per kWp)
    COST_BREAKDOWN = {
        "panels": 25000,
        "inverter": 8000,
        "mounting": 5000,
        "bos": 4000,  # Balance of System
        "installation": 5000,
        "miscellaneous": 3000
    }
    
    def __init__(self):
        """Initialize calculator with default settings"""
        self.default_yield = settings.STATE_SOLAR_YIELDS["default"]
        self.emission_factor = settings.DEFAULT_EMISSION_FACTOR
        self.system_losses = settings.DEFAULT_SYSTEM_LOSSES
        self.degradation_rate = settings.DEFAULT_DEGRADATION_RATE
        self.system_life = settings.DEFAULT_SYSTEM_LIFE
    
    def calculate_system_capacity(
        self,
        annual_consumption_kwh: float,
        solar_offset: float = 0.8,
        specific_yield: float = None,
        roof_area_sqm: Optional[float] = None
    ) -> dict:
        """
        Calculate recommended solar system capacity
        
        Args:
            annual_consumption_kwh: Annual electricity consumption
            solar_offset: Target percentage of consumption to offset (0-1)
            specific_yield: kWh per kWp per year (location dependent)
            roof_area_sqm: Available roof area in sq meters
        
        Returns:
            Dictionary with capacity recommendations
        """
        if specific_yield is None:
            specific_yield = self.default_yield
        
        # Target generation
        target_generation = annual_consumption_kwh * solar_offset
        
        # Calculate capacity needed
        # Accounting for system losses and degradation
        effective_yield = specific_yield * (1 - self.system_losses)
        
        # Avoid division by zero
        if effective_yield <= 0:
            effective_yield = 1290  # Default fallback
        
        recommended_kwp = target_generation / effective_yield
        
        # Round to practical values with minimum threshold
        # Minimum viable solar system is typically 1 kWp
        MIN_CAPACITY_KWP = 1.0
        recommended_kwp = max(round(recommended_kwp, 1), MIN_CAPACITY_KWP)
        
        # Calculate min and max based on practical considerations
        min_kwp = max(round(recommended_kwp * 0.7, 1), MIN_CAPACITY_KWP)  # 70% of recommended
        max_kwp = max(round(annual_consumption_kwh / effective_yield, 1), MIN_CAPACITY_KWP)  # 100% offset
        
        # Check roof area constraint if provided
        if roof_area_sqm:
            max_capacity_by_area = (roof_area_sqm / self.PANEL_AREA) * (self.PANEL_WATTAGE / 1000)
            max_kwp = min(max_kwp, round(max_capacity_by_area, 1))
            if recommended_kwp > max_kwp:
                recommended_kwp = max_kwp
        
        return {
            "recommended_kwp": recommended_kwp,
            "minimum_kwp": min_kwp,
            "maximum_kwp": max_kwp,
            "specific_yield": specific_yield,
            "effective_yield": effective_yield
        }
    
    def calculate_energy_generation(
        self,
        capacity_kwp: float,
        specific_yield: float
    ) -> dict:
        """
        Calculate expected energy generation
        
        Args:
            capacity_kwp: System capacity in kWp
            specific_yield: kWh per kWp per year
        
        Returns:
            Dictionary with generation estimates
        """
        # Ensure minimum capacity
        capacity_kwp = max(capacity_kwp, 0.1)  # Minimum 0.1 kWp to avoid division errors
        
        # Annual generation with losses
        effective_yield = specific_yield * (1 - self.system_losses)
        annual_generation = capacity_kwp * effective_yield
        
        # Monthly breakdown
        monthly_generation = [
            round(annual_generation * factor, 1)
            for factor in self.MONTHLY_FACTORS
        ]
        
        # Calculate CUF (Capacity Utilization Factor)
        # CUF = (Annual Generation) / (Capacity × 8760 hours)
        # Protected against division by zero
        if capacity_kwp > 0:
            cuf = (annual_generation / (capacity_kwp * 8760)) * 100
        else:
            cuf = 0.0
        
        return {
            "annual_generation_kwh": round(annual_generation, 1),
            "monthly_generation_kwh": monthly_generation,
            "capacity_utilization_factor": round(cuf, 2),
            "specific_yield_effective": round(effective_yield, 1)
        }
    
    def calculate_financials(
        self,
        capacity_kwp: float,
        annual_generation_kwh: float,
        tariff_rate: float,
        consumer_type: ConsumerType = ConsumerType.COMMERCIAL
    ) -> dict:
        """
        Calculate financial metrics
        
        Args:
            capacity_kwp: System capacity in kWp
            annual_generation_kwh: Expected annual generation
            tariff_rate: Current electricity tariff (INR/kWh)
            consumer_type: Type of consumer for cost adjustments
        
        Returns:
            Dictionary with financial analysis
        """
        # Adjust costs based on consumer type
        cost_multiplier = {
            ConsumerType.RESIDENTIAL: 1.0,
            ConsumerType.COMMERCIAL: 0.95,  # Volume discount
            ConsumerType.INDUSTRIAL: 0.90   # Larger volume discount
        }.get(consumer_type, 1.0)
        
        # Total investment
        base_cost_per_kwp = sum(self.COST_BREAKDOWN.values())
        total_investment = capacity_kwp * base_cost_per_kwp * cost_multiplier
        
        # Annual savings (Year 1)
        annual_savings_y1 = annual_generation_kwh * tariff_rate
        monthly_savings = annual_savings_y1 / 12
        
        # Simple payback
        payback_years = total_investment / annual_savings_y1 if annual_savings_y1 > 0 else 0
        
        # Calculate lifetime savings with degradation and tariff escalation
        total_savings = 0
        discount_rate = 0.08  # 8% discount rate for NPV
        npv = -total_investment
        
        for year in range(1, self.system_life + 1):
            # Degradation effect
            degradation_factor = (1 - self.degradation_rate) ** (year - 1)
            year_generation = annual_generation_kwh * degradation_factor
            
            # Tariff escalation
            escalated_tariff = tariff_rate * (1 + settings.DEFAULT_INFLATION_RATE) ** (year - 1)
            
            # Year savings
            year_savings = year_generation * escalated_tariff
            total_savings += year_savings
            
            # NPV calculation
            npv += year_savings / ((1 + discount_rate) ** year)
        
        # ROI calculation
        roi = ((total_savings - total_investment) / total_investment) * 100 if total_investment > 0 else 0
        
        # LCOE calculation (Levelized Cost of Energy)
        # Total lifetime generation considering degradation
        lifetime_generation = sum([
            annual_generation_kwh * ((1 - self.degradation_rate) ** (y - 1))
            for y in range(1, self.system_life + 1)
        ])
        lcoe = total_investment / lifetime_generation if lifetime_generation > 0 else 0
        
        # IRR approximation (simplified)
        # Using Newton-Raphson would be more accurate, but this gives a reasonable estimate
        irr = ((annual_savings_y1 / total_investment) + (1 / payback_years)) / 2 * 100 if payback_years > 0 else 0
        irr = min(irr, 25)  # Cap at 25% for realistic values
        
        return {
            "total_investment_inr": round(total_investment, 0),
            "annual_savings_inr": round(annual_savings_y1, 0),
            "monthly_savings_inr": round(monthly_savings, 0),
            "payback_years": round(payback_years, 1),
            "roi_percentage": round(roi, 1),
            "npv_25yr": round(npv, 0),
            "lcoe": round(lcoe, 2),
            "irr_percentage": round(irr, 1),
            "lifetime_savings": round(total_savings, 0)
        }
    
    def calculate_environmental_impact(
        self,
        annual_generation_kwh: float
    ) -> dict:
        """
        Calculate environmental impact
        
        Args:
            annual_generation_kwh: Expected annual generation
        
        Returns:
            Dictionary with environmental metrics
        """
        # Annual CO2 reduction
        annual_co2_kg = annual_generation_kwh * self.emission_factor
        annual_co2_tons = annual_co2_kg / 1000
        
        # Lifetime CO2 reduction (considering degradation)
        lifetime_co2_tons = 0
        for year in range(1, self.system_life + 1):
            degradation_factor = (1 - self.degradation_rate) ** (year - 1)
            year_generation = annual_generation_kwh * degradation_factor
            lifetime_co2_tons += (year_generation * self.emission_factor) / 1000
        
        # Trees equivalent (1 tree absorbs ~22 kg CO2/year)
        trees_equivalent = int(annual_co2_kg / 22)
        
        # Cars off road equivalent (avg car emits ~4.6 tons CO2/year)
        cars_equivalent = annual_co2_tons / 4.6
        
        # Homes powered (avg home uses ~4800 kWh/year in India)
        homes_powered = annual_generation_kwh / 4800
        
        return {
            "co2_reduction_tons_year": round(annual_co2_tons, 2),
            "co2_reduction_lifetime": round(lifetime_co2_tons, 1),
            "trees_equivalent": trees_equivalent,
            "cars_off_road": round(cars_equivalent, 2),
            "homes_powered": round(homes_powered, 2)
        }
    
    def calculate_system_details(
        self,
        capacity_kwp: float
    ) -> dict:
        """
        Calculate physical system details
        
        Args:
            capacity_kwp: System capacity in kWp
        
        Returns:
            Dictionary with system specifications
        """
        # Number of panels
        total_wp = capacity_kwp * 1000
        num_panels = int(np.ceil(total_wp / self.PANEL_WATTAGE))
        
        # Required area
        required_area = num_panels * self.PANEL_AREA * 1.3  # 30% extra for spacing
        
        # Inverter sizing
        inverter_capacity = capacity_kwp / self.DC_AC_RATIO
        
        return {
            "estimated_panels": num_panels,
            "panel_wattage": self.PANEL_WATTAGE,
            "required_area_sqm": round(required_area, 1),
            "inverter_capacity_kw": round(inverter_capacity, 1)
        }
    
    def estimate(self, input_data: SolarEstimationInput) -> SolarEstimationResult:
        """
        Main method to perform complete solar estimation
        
        Args:
            input_data: Solar estimation input parameters
        
        Returns:
            Complete solar estimation result
        """
        logger.info(f"Performing solar estimation for {input_data.annual_consumption_kwh} kWh/year")
        
        # Get location-specific solar yield
        specific_yield = get_solar_yield(
            state=input_data.state,
            region=input_data.location
        )
        
        # Step 1: Calculate system capacity
        capacity = self.calculate_system_capacity(
            annual_consumption_kwh=input_data.annual_consumption_kwh,
            solar_offset=input_data.solar_offset_percentage,
            specific_yield=specific_yield,
            roof_area_sqm=input_data.roof_area_sqm
        )
        
        recommended_kwp = capacity["recommended_kwp"]
        
        # Step 2: Calculate energy generation
        energy = self.calculate_energy_generation(
            capacity_kwp=recommended_kwp,
            specific_yield=specific_yield
        )
        
        # Step 3: Calculate financials
        financials = self.calculate_financials(
            capacity_kwp=recommended_kwp,
            annual_generation_kwh=energy["annual_generation_kwh"],
            tariff_rate=input_data.tariff_rate,
            consumer_type=input_data.consumer_type
        )
        
        # Step 4: Calculate environmental impact
        environmental = self.calculate_environmental_impact(
            annual_generation_kwh=energy["annual_generation_kwh"]
        )
        
        # Step 5: Calculate system details
        system = self.calculate_system_details(
            capacity_kwp=recommended_kwp
        )
        
        # Compile results
        result = SolarEstimationResult(
            # System Sizing
            recommended_capacity_kwp=capacity["recommended_kwp"],
            minimum_capacity_kwp=capacity["minimum_kwp"],
            maximum_capacity_kwp=capacity["maximum_kwp"],
            
            # Energy Generation
            annual_generation_kwh=energy["annual_generation_kwh"],
            monthly_generation_kwh=energy["monthly_generation_kwh"],
            specific_yield=specific_yield,
            capacity_utilization_factor=energy["capacity_utilization_factor"],
            
            # Financial Analysis
            annual_savings_inr=financials["annual_savings_inr"],
            monthly_savings_inr=financials["monthly_savings_inr"],
            total_investment_inr=financials["total_investment_inr"],
            payback_years=financials["payback_years"],
            roi_percentage=financials["roi_percentage"],
            lcoe=financials["lcoe"],
            npv_25yr=financials["npv_25yr"],
            irr_percentage=financials["irr_percentage"],
            
            # Environmental Impact
            co2_reduction_tons_year=environmental["co2_reduction_tons_year"],
            co2_reduction_lifetime=environmental["co2_reduction_lifetime"],
            trees_equivalent=environmental["trees_equivalent"],
            
            # System Details
            estimated_panels=system["estimated_panels"],
            required_area_sqm=system["required_area_sqm"],
            
            # Metadata
            calculation_date=datetime.now(),
            confidence_score=0.85
        )
        
        logger.info(f"Estimation complete: {recommended_kwp} kWp recommended")
        
        return result


# Singleton instance
solar_calculator = SolarCalculator()

