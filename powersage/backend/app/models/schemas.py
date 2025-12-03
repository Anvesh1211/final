"""Pydantic Schemas"""
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, EmailStr


class ConsumerType(str, Enum):
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"


class UserSignup(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=6)
    usn: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    usn: Optional[str] = None
    created_at: datetime


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class BillUploadResponse(BaseModel):
    file_id: str
    filename: str
    status: str = "uploaded"
    message: str


class ExtractedBillData(BaseModel):
    consumer_name: Optional[str] = None
    consumer_number: Optional[str] = None
    units_consumed: Optional[float] = None
    total_amount: Optional[float] = None
    tariff_rate: Optional[float] = None
    city: Optional[str] = None
    state: Optional[str] = None
    contract_demand: Optional[float] = None
    extraction_confidence: float = 0.0
    extraction_metadata: Optional[Dict[str, Any]] = None


class ManualInput(BaseModel):
    monthly_kwh: List[float] = Field(min_length=1, max_length=12)
    tariff_rate: float = Field(gt=0)
    contract_demand_kva: Optional[float] = None
    location: Optional[str] = None
    consumer_type: ConsumerType = ConsumerType.COMMERCIAL
    roof_area_sqm: Optional[float] = None


class SolarInput(BaseModel):
    annual_consumption_kwh: float = Field(gt=0)
    tariff_rate: float = Field(gt=0)
    state: Optional[str] = None
    location: Optional[str] = None
    consumer_type: ConsumerType = ConsumerType.COMMERCIAL
    solar_offset: float = Field(default=0.8, ge=0, le=1)
    contract_demand_kva: Optional[float] = None
    roof_area_sqm: Optional[float] = None


class SolarResult(BaseModel):
    recommended_capacity_kwp: float
    minimum_capacity_kwp: float
    maximum_capacity_kwp: float
    annual_generation_kwh: float
    monthly_generation_kwh: List[float]
    specific_yield: float
    capacity_utilization_factor: float
    annual_savings_inr: float
    monthly_savings_inr: float
    total_investment_inr: float
    payback_years: float
    roi_percentage: float
    lcoe: float
    npv_25yr: float
    irr_percentage: float
    co2_reduction_tons_year: float
    co2_reduction_lifetime: float
    trees_equivalent: int
    estimated_panels: int
    required_area_sqm: float
    calculation_date: datetime = Field(default_factory=datetime.now)
    confidence_score: float = 0.85
    ml_insights: Optional[dict] = None


class ReportRequest(BaseModel):
    estimation_result: SolarResult
    input_data: SolarInput
    extracted_bill_data: Optional[ExtractedBillData] = None
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None


class ReportResponse(BaseModel):
    report_id: str
    pdf_url: str
    share_url: str
    created_at: datetime


class HealthCheck(BaseModel):
    status: str = "healthy"
    version: str
    timestamp: datetime
