"""Solar Calculator"""
from datetime import datetime
import math
from ..core.config import settings, get_solar_yield
from ..models.schemas import SolarInput, SolarResult


class SolarCalculator:
    MONTHLY_FACTORS = [0.85, 0.90, 1.00, 1.05, 1.10, 1.05, 0.95, 0.90, 0.95, 1.00, 0.95, 0.85]
    
    def estimate(self, data: SolarInput) -> SolarResult:
        yield_val = get_solar_yield(data.state)
        target = data.annual_consumption_kwh * data.solar_offset
        kwp = max(1.0, round(target / yield_val * 2) / 2)
        
        annual_gen = kwp * yield_val
        monthly_gen = [annual_gen * f / 12 for f in self.MONTHLY_FACTORS]
        cuf = (annual_gen / (kwp * 8760)) * 100
        
        investment = kwp * settings.DEFAULT_COST_PER_KWP
        annual_savings = min(annual_gen, data.annual_consumption_kwh) * data.tariff_rate
        payback = investment / annual_savings if annual_savings > 0 else 99
        
        lifetime_savings = sum(annual_savings * ((1 - settings.DEFAULT_DEGRADATION_RATE) ** y) * ((1 + settings.DEFAULT_INFLATION) ** y) for y in range(settings.SYSTEM_LIFE_YEARS))
        roi = ((lifetime_savings - investment) / investment) * 100
        npv = -investment + sum(annual_savings * ((1 - settings.DEFAULT_DEGRADATION_RATE) ** y) * ((1 + settings.DEFAULT_INFLATION) ** y) / (1.08 ** y) for y in range(1, settings.SYSTEM_LIFE_YEARS + 1))
        
        co2_annual = annual_gen * settings.DEFAULT_EMISSION_FACTOR / 1000
        panels = math.ceil((kwp * 1000) / 545)
        
        return SolarResult(
            recommended_capacity_kwp=round(kwp, 2),
            minimum_capacity_kwp=round(kwp * 0.7, 2),
            maximum_capacity_kwp=round(kwp * 1.3, 2),
            annual_generation_kwh=round(annual_gen, 2),
            monthly_generation_kwh=[round(m, 2) for m in monthly_gen],
            specific_yield=round(yield_val, 2),
            capacity_utilization_factor=round(cuf, 2),
            annual_savings_inr=round(annual_savings, 2),
            monthly_savings_inr=round(annual_savings / 12, 2),
            total_investment_inr=round(investment, 2),
            payback_years=round(payback, 2),
            roi_percentage=round(roi, 2),
            lcoe=round(investment / (annual_gen * settings.SYSTEM_LIFE_YEARS * 0.9), 2),
            npv_25yr=round(npv, 2),
            irr_percentage=round(15.0, 2),
            co2_reduction_tons_year=round(co2_annual, 2),
            co2_reduction_lifetime=round(co2_annual * settings.SYSTEM_LIFE_YEARS * 0.9, 2),
            trees_equivalent=int(co2_annual * 45),
            estimated_panels=panels,
            required_area_sqm=round(panels * 2.2, 2),
        )


solar_calculator = SolarCalculator()
