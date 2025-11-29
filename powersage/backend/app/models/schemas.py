"""
Pydantic Models for Request/Response Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ConsumerType(str, Enum):
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"


class BillUploadResponse(BaseModel):
    """Response after successful bill upload"""
    file_id: str
    filename: str
    status: str = "uploaded"
    message: str


class ExtractedBillData(BaseModel):
    """Data extracted from electricity bill via OCR"""
    consumer_name: Optional[str] = None
    consumer_number: Optional[str] = None
    bill_date: Optional[str] = None
    billing_period: Optional[str] = None
    units_consumed: Optional[float] = None
    total_amount: Optional[float] = None
    tariff_rate: Optional[float] = None
    contract_demand: Optional[float] = None
    connected_load: Optional[float] = None
    utility_company: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    extraction_confidence: float = Field(default=0.0, ge=0, le=1)


class ManualInputData(BaseModel):
    """Manual entry input data"""
    monthly_kwh: List[float] = Field(..., min_length=1, max_length=12, description="Monthly kWh consumption (1-12 months)")
    contract_demand_kva: Optional[float] = Field(default=None, description="Contract demand in kVA")
    tariff_rate: float = Field(..., gt=0, description="Tariff rate in currency per kWh")
    location: Optional[str] = Field(default=None, description="City or state name")
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    consumer_type: ConsumerType = Field(default=ConsumerType.COMMERCIAL)
    roof_area_sqm: Optional[float] = Field(default=None, description="Available roof area in sq meters")


class SolarEstimationInput(BaseModel):
    """Input for solar estimation calculation"""
    annual_consumption_kwh: float = Field(..., gt=0, description="Annual electricity consumption in kWh")
    monthly_consumption_kwh: Optional[List[float]] = Field(default=None, description="Monthly breakdown")
    tariff_rate: float = Field(..., gt=0, description="Electricity tariff in INR/kWh")
    contract_demand_kva: Optional[float] = Field(default=None, description="Contract demand")
    location: Optional[str] = Field(default=None)
    state: Optional[str] = Field(default=None)
    latitude: Optional[float] = Field(default=None)
    longitude: Optional[float] = Field(default=None)
    consumer_type: ConsumerType = Field(default=ConsumerType.COMMERCIAL)
    roof_area_sqm: Optional[float] = Field(default=None)
    solar_offset_percentage: float = Field(default=0.8, ge=0, le=1, description="Target solar offset (0-1)")


class SolarEstimationResult(BaseModel):
    """Complete solar estimation result"""
    # System Sizing
    recommended_capacity_kwp: float = Field(..., description="Recommended solar capacity in kWp")
    minimum_capacity_kwp: float = Field(..., description="Minimum viable capacity")
    maximum_capacity_kwp: float = Field(..., description="Maximum based on consumption")
    
    # Energy Generation
    annual_generation_kwh: float = Field(..., description="Expected annual generation")
    monthly_generation_kwh: List[float] = Field(..., description="Monthly generation estimates")
    specific_yield: float = Field(..., description="kWh per kWp per year")
    capacity_utilization_factor: float = Field(..., description="CUF percentage")
    
    # Financial Analysis
    annual_savings_inr: float = Field(..., description="Annual cost savings in INR")
    monthly_savings_inr: float = Field(..., description="Average monthly savings")
    total_investment_inr: float = Field(..., description="Total system cost")
    payback_years: float = Field(..., description="Simple payback period")
    roi_percentage: float = Field(..., description="Return on investment")
    lcoe: float = Field(..., description="Levelized cost of energy")
    npv_25yr: float = Field(..., description="Net Present Value over 25 years")
    irr_percentage: float = Field(..., description="Internal Rate of Return")
    
    # Environmental Impact
    co2_reduction_tons_year: float = Field(..., description="Annual CO2 reduction in tons")
    co2_reduction_lifetime: float = Field(..., description="Lifetime CO2 reduction")
    trees_equivalent: int = Field(..., description="Equivalent trees planted")
    
    # System Details
    estimated_panels: int = Field(..., description="Estimated number of panels")
    required_area_sqm: float = Field(..., description="Required roof area")
    
    # Metadata
    calculation_date: datetime = Field(default_factory=datetime.now)
    confidence_score: float = Field(default=0.85, ge=0, le=1)
    
    # ML Model Insights (Optional)
    ml_insights: Optional[dict] = Field(
        default=None,
        description="ML model predictions and insights (bill prediction, confidence, etc.)"
    )


class ReportRequest(BaseModel):
    """Request for PDF report generation"""
    estimation_result: SolarEstimationResult
    input_data: SolarEstimationInput
    extracted_bill_data: Optional[ExtractedBillData] = None
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None
    include_assumptions: bool = True
    include_disclaimers: bool = True


class ReportResponse(BaseModel):
    """Response with report details"""
    report_id: str
    pdf_url: str
    share_url: str
    created_at: datetime


class HealthCheck(BaseModel):
    """Health check response"""
    status: str = "healthy"
    version: str
    timestamp: datetime


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    detail: Optional[str] = None
    status_code: int

