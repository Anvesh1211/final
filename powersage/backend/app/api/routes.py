"""
API Routes for ImReady Solar Estimation Tool
"""
import os
import uuid
from pathlib import Path
from datetime import datetime
from typing import Optional
import logging

from fastapi import APIRouter, UploadFile, File, HTTPException, Form, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse

from ..models.schemas import (
    BillUploadResponse,
    ExtractedBillData,
    ManualInputData,
    SolarEstimationInput,
    SolarEstimationResult,
    ReportRequest,
    ReportResponse,
    HealthCheck,
    ErrorResponse,
    ConsumerType
)
from ..services.ocr_service import ocr_service
from ..services.solar_calculator import solar_calculator
from ..services.ml_predictor import ml_predictor
from ..services.report_generator import report_generator
from ..core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

# Create upload directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.get("/health", response_model=HealthCheck, tags=["Health"])
async def health_check():
    """
    Health check endpoint
    """
    return HealthCheck(
        status="healthy",
        version=settings.APP_VERSION,
        timestamp=datetime.now()
    )


@router.post(
    "/upload",
    response_model=BillUploadResponse,
    tags=["Bill Processing"]
)
async def upload_bill(
    file: UploadFile = File(..., description="Electricity bill (PDF/JPG/PNG)")
):
    """
    Upload electricity bill for processing
    
    Accepts PDF, JPG, or PNG files up to 10MB.
    Returns a file_id for subsequent processing.
    """
    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Accepted types: {settings.ALLOWED_EXTENSIONS}"
        )
    
    # Read file content
    content = await file.read()
    
    # Validate file size
    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE / 1024 / 1024}MB"
        )
    
    # Generate unique file ID
    file_id = str(uuid.uuid4())
    
    # Save file
    file_path = UPLOAD_DIR / f"{file_id}{file_ext}"
    with open(file_path, "wb") as f:
        f.write(content)
    
    logger.info(f"Uploaded file: {file.filename} -> {file_id}")
    
    return BillUploadResponse(
        file_id=file_id,
        filename=file.filename,
        status="uploaded",
        message="File uploaded successfully. Use /extract endpoint to process."
    )


@router.post(
    "/extract/{file_id}",
    response_model=ExtractedBillData,
    tags=["Bill Processing"]
)
async def extract_bill_data(file_id: str):
    """
    Extract data from uploaded electricity bill using OCR
    
    Processes the uploaded bill and extracts:
    - Consumer details
    - Units consumed
    - Bill amount
    - Tariff information
    """
    # Find the uploaded file
    file_path = None
    for ext in settings.ALLOWED_EXTENSIONS:
        potential_path = UPLOAD_DIR / f"{file_id}{ext}"
        if potential_path.exists():
            file_path = potential_path
            break
    
    if not file_path:
        raise HTTPException(
            status_code=404,
            detail=f"File not found with ID: {file_id}"
        )
    
    # Read file content
    with open(file_path, "rb") as f:
        content = f.read()
    
    # Determine file type
    file_type = "pdf" if file_path.suffix.lower() == ".pdf" else "image"
    
    try:
        # Extract data using OCR
        extracted_data = ocr_service.parse_bill(content, file_type)
        logger.info(f"Extracted bill data for file: {file_id}")
        return extracted_data
        
    except Exception as e:
        logger.error(f"Error extracting bill data: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing bill: {str(e)}"
        )


@router.post(
    "/estimate/from-bill/{file_id}",
    response_model=SolarEstimationResult,
    tags=["Solar Estimation"]
)
async def estimate_from_bill(
    file_id: str,
    solar_offset: float = 0.8,
    consumer_type: ConsumerType = ConsumerType.COMMERCIAL
):
    """
    Generate solar estimation from uploaded bill
    
    Combines OCR extraction and solar calculation in one step.
    """
    # First extract bill data
    extracted = await extract_bill_data(file_id)
    
    if not extracted.units_consumed:
        raise HTTPException(
            status_code=400,
            detail="Could not extract consumption data from bill. Please use manual input."
        )
    
    # Calculate annual consumption (assuming monthly bill)
    annual_kwh = extracted.units_consumed * 12
    
    # Use extracted tariff or default
    tariff = extracted.tariff_rate or settings.DEFAULT_GRID_TARIFF
    
    # Create estimation input
    estimation_input = SolarEstimationInput(
        annual_consumption_kwh=annual_kwh,
        tariff_rate=tariff,
        state=extracted.state,
        location=extracted.city,
        consumer_type=consumer_type,
        solar_offset_percentage=solar_offset,
        contract_demand_kva=extracted.contract_demand
    )
    
    # Generate estimation
    result = solar_calculator.estimate(estimation_input)
    
    return result


@router.post(
    "/estimate/manual",
    response_model=SolarEstimationResult,
    tags=["Solar Estimation"]
)
async def estimate_from_manual_input(input_data: ManualInputData):
    """
    Generate solar estimation from manually entered data
    
    Accepts monthly kWh values (1-12 months), tariff rate, and location.
    Includes ML model insights for bill prediction.
    """
    # Calculate annual consumption
    monthly_values = input_data.monthly_kwh
    if len(monthly_values) < 12:
        # Extrapolate to annual if less than 12 months provided
        avg_monthly = sum(monthly_values) / len(monthly_values)
        annual_kwh = avg_monthly * 12
        monthly_kwh = avg_monthly
    else:
        annual_kwh = sum(monthly_values)
        monthly_kwh = annual_kwh / 12
    
    # Get ML insights if model is available
    ml_insights = None
    if ml_predictor.model_loaded:
        try:
            # Use location from input or default
            city = input_data.location or "Pune"
            
            ml_result = ml_predictor.full_prediction(
                monthly_kwh=monthly_kwh,
                tariff_rate=input_data.tariff_rate,
                city=city,
                company="MSEDCL"
            )
            ml_insights = {
                "predicted_monthly_bill": ml_result.get("bill_prediction", {}).get("predicted_bill"),
                "prediction_method": ml_result.get("bill_prediction", {}).get("method", "ml_model"),
                "prediction_confidence": ml_result.get("bill_prediction", {}).get("confidence", 0.85),
                "ml_solar_insights": ml_result.get("solar_insights")
            }
            logger.info(f"ML insights generated for manual input: Predicted bill ₹{ml_insights['predicted_monthly_bill']}")
        except Exception as e:
            logger.warning(f"ML prediction failed for manual input: {e}")
            ml_insights = None
    
    # Create estimation input
    estimation_input = SolarEstimationInput(
        annual_consumption_kwh=annual_kwh,
        monthly_consumption_kwh=monthly_values if len(monthly_values) == 12 else None,
        tariff_rate=input_data.tariff_rate,
        contract_demand_kva=input_data.contract_demand_kva,
        location=input_data.location,
        latitude=input_data.latitude,
        longitude=input_data.longitude,
        consumer_type=input_data.consumer_type,
        roof_area_sqm=input_data.roof_area_sqm,
        solar_offset_percentage=0.8
    )
    
    # Generate estimation
    result = solar_calculator.estimate(estimation_input)
    
    # Add ML insights if available
    if ml_insights:
        result_dict = result.model_dump()
        result_dict["ml_insights"] = ml_insights
        result = SolarEstimationResult(**result_dict)
    
    return result


@router.post(
    "/estimate/quick",
    response_model=SolarEstimationResult,
    tags=["Solar Estimation"]
)
async def quick_estimate(
    annual_kwh: float = Form(..., description="Annual consumption in kWh"),
    tariff_rate: float = Form(..., description="Tariff rate in INR/kWh"),
    state: Optional[str] = Form(None, description="State name for solar yield"),
    consumer_type: ConsumerType = Form(ConsumerType.COMMERCIAL),
    city: Optional[str] = Form(None, description="City name for ML prediction"),
    include_ml_insights: bool = Form(True, description="Include ML model predictions")
):
    """
    Quick solar estimation with minimal inputs
    
    Just provide annual consumption and tariff rate.
    Optionally includes ML model insights for bill prediction.
    """
    # Calculate monthly consumption for ML model
    monthly_kwh = annual_kwh / 12
    
    # Get ML insights if requested and model is available
    ml_insights = None
    if include_ml_insights and ml_predictor.model_loaded:
        try:
            # Map state to city if city not provided
            if not city and state:
                # Use state capital or major city
                state_city_map = {
                    "Maharashtra": "Pune",
                    "Delhi": "Delhi",
                    "Karnataka": "Bangalore",
                    "Tamil Nadu": "Chennai",
                    "Gujarat": "Ahmedabad",
                    "West Bengal": "Kolkata",
                    "Rajasthan": "Jaipur",
                    "Uttar Pradesh": "Lucknow"
                }
                city = state_city_map.get(state, "Pune")
            
            ml_result = ml_predictor.full_prediction(
                monthly_kwh=monthly_kwh,
                tariff_rate=tariff_rate,
                city=city or "Pune",
                company="MSEDCL"
            )
            ml_insights = {
                "predicted_monthly_bill": ml_result.get("bill_prediction", {}).get("predicted_bill"),
                "prediction_method": ml_result.get("bill_prediction", {}).get("method", "ml_model"),
                "prediction_confidence": ml_result.get("bill_prediction", {}).get("confidence", 0.85),
                "ml_solar_insights": ml_result.get("solar_insights")
            }
            logger.info(f"ML insights generated: Predicted bill ₹{ml_insights['predicted_monthly_bill']}")
        except Exception as e:
            logger.warning(f"ML prediction failed, continuing without ML insights: {e}")
            ml_insights = None
    
    # Create estimation input
    estimation_input = SolarEstimationInput(
        annual_consumption_kwh=annual_kwh,
        tariff_rate=tariff_rate,
        state=state,
        consumer_type=consumer_type,
        solar_offset_percentage=0.8
    )
    
    # Generate solar estimation
    result = solar_calculator.estimate(estimation_input)
    
    # Add ML insights to result if available
    if ml_insights:
        # Convert to dict and update
        result_dict = result.model_dump()
        result_dict["ml_insights"] = ml_insights
        # Create new instance with ML insights
        result = SolarEstimationResult(**result_dict)
    
    return result


@router.post(
    "/ml/predict",
    tags=["ML Prediction"]
)
async def ml_predict_bill(
    monthly_kwh: float = Form(..., description="Monthly kWh consumption"),
    tariff_rate: float = Form(..., description="Tariff rate in INR/kWh"),
    city: str = Form("Pune", description="City name"),
    company: str = Form("MSEDCL", description="Utility company")
):
    """
    Use ML model to predict electricity bill and derive solar insights
    """
    result = ml_predictor.full_prediction(
        monthly_kwh=monthly_kwh,
        tariff_rate=tariff_rate,
        city=city,
        company=company
    )
    
    return result


@router.post(
    "/report/generate",
    response_model=ReportResponse,
    tags=["Reports"]
)
async def generate_report(request: ReportRequest):
    """
    Generate professional PDF report from estimation results
    
    Returns download URL and shareable link.
    """
    try:
        response = report_generator.generate_report(request)
        return response
        
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error generating report: {str(e)}"
        )


@router.get(
    "/report/download/{filename}",
    tags=["Reports"]
)
async def download_report(filename: str):
    """
    Download generated PDF report
    """
    report_path = report_generator.get_report_path(filename)
    
    if not report_path:
        raise HTTPException(
            status_code=404,
            detail="Report not found"
        )
    
    return FileResponse(
        path=str(report_path),
        media_type="application/pdf",
        filename=filename
    )


@router.post(
    "/complete-flow",
    tags=["Complete Flow"]
)
async def complete_estimation_flow(
    file: UploadFile = File(None, description="Electricity bill (optional)"),
    annual_kwh: Optional[float] = Form(None),
    monthly_kwh: Optional[float] = Form(None),
    tariff_rate: float = Form(8.0),
    state: Optional[str] = Form(None),
    city: Optional[str] = Form(None),
    consumer_type: ConsumerType = Form(ConsumerType.COMMERCIAL),
    customer_name: Optional[str] = Form(None),
    generate_pdf: bool = Form(True)
):
    """
    Complete estimation flow - upload to report in one call
    
    Either upload a bill OR provide manual consumption data.
    Returns estimation results and optional PDF report.
    """
    extracted_data = None
    consumption = None
    ocr_error_message = None
    
    # Process uploaded file if provided
    if file and file.filename:
        file_ext = Path(file.filename).suffix.lower()
        if file_ext in settings.ALLOWED_EXTENSIONS:
            content = await file.read()
            file_type = "pdf" if file_ext == ".pdf" else "image"
            
            try:
                extracted_data = ocr_service.parse_bill(content, file_type)
                
                # Check if extraction was successful
                if extracted_data.units_consumed and extracted_data.units_consumed > 0:
                    consumption = extracted_data.units_consumed * 12
                    if not tariff_rate or tariff_rate == 8.0:
                        tariff_rate = extracted_data.tariff_rate or tariff_rate
                    if not city and extracted_data.city:
                        city = extracted_data.city
                    if not state and extracted_data.state:
                        state = extracted_data.state
                else:
                    # OCR ran but didn't extract units
                    ocr_error_message = (
                        "Could not extract consumption data from the bill. "
                        "This may be due to:\n"
                        "- Poor image quality or unclear text\n"
                        "- Unsupported bill format\n"
                        "- OCR service not available (Tesseract not installed)\n\n"
                        "Please use the 'Manual Entry' tab or provide consumption data manually."
                    )
                    logger.warning(f"Bill extraction completed but no units found. Confidence: {extracted_data.extraction_confidence}")
                    
            except Exception as e:
                error_msg = str(e)
                logger.error(f"Bill extraction failed: {error_msg}")
                
                # Check if it's a Tesseract installation issue
                if "tesseract" in error_msg.lower() or "not installed" in error_msg.lower():
                    ocr_error_message = (
                        "OCR service is not available. Tesseract OCR is not installed on the server.\n\n"
                        "To use bill upload feature:\n"
                        "1. Install Tesseract OCR: https://github.com/UB-Mannheim/tesseract/wiki\n"
                        "2. Or use 'Manual Entry' tab to enter your consumption data directly"
                    )
                else:
                    ocr_error_message = (
                        f"Failed to process bill: {error_msg}\n\n"
                        "Please try:\n"
                        "- Using a clearer image/PDF\n"
                        "- Using the 'Manual Entry' tab instead"
                    )
    
    # Use manual input if bill extraction failed or not provided
    if not consumption:
        if annual_kwh:
            consumption = annual_kwh
        elif monthly_kwh:
            consumption = monthly_kwh * 12
        else:
            # Build a clear, user-friendly error message
            if ocr_error_message:
                # If OCR failed, use that message
                error_message = ocr_error_message
            else:
                # Otherwise, provide general guidance
                error_message = (
                    "Please provide consumption data to generate solar estimation.\n\n"
                    "Options:\n"
                    "1. Upload a clear electricity bill image/PDF (if OCR is available)\n"
                    "2. Use the 'Manual Entry' tab to enter consumption data directly\n"
                    "3. Provide 'annual_kwh' or 'monthly_kwh' in the request"
                )
            
            raise HTTPException(
                status_code=400,
                detail=error_message
            )
    
    # Create estimation input
    estimation_input = SolarEstimationInput(
        annual_consumption_kwh=consumption,
        tariff_rate=tariff_rate,
        state=state,
        location=city,
        consumer_type=consumer_type,
        solar_offset_percentage=0.8
    )
    
    # Generate estimation
    estimation_result = solar_calculator.estimate(estimation_input)
    
    # Generate report if requested
    report_response = None
    if generate_pdf:
        report_request = ReportRequest(
            estimation_result=estimation_result,
            input_data=estimation_input,
            extracted_bill_data=extracted_data,
            customer_name=customer_name,
            include_assumptions=True,
            include_disclaimers=True
        )
        
        try:
            report_response = report_generator.generate_report(report_request)
        except Exception as e:
            logger.warning(f"Report generation failed: {e}")
    
    return {
        "status": "success",
        "estimation": estimation_result,
        "extracted_bill_data": extracted_data,
        "report": report_response
    }


# Utility endpoints
@router.get("/utilities", tags=["Utilities"])
async def list_utilities():
    """Get list of supported utility companies"""
    return {
        "utilities": ml_predictor.UTILITY_COMPANIES
    }


@router.get("/cities", tags=["Utilities"])
async def list_cities():
    """Get list of supported cities"""
    return {
        "cities": ml_predictor.CITIES
    }


@router.get("/solar-yields", tags=["Utilities"])
async def get_solar_yields():
    """Get solar yield data by state/region"""
    return {
        "state_yields": settings.STATE_SOLAR_YIELDS,
        "regional_yields": settings.REGIONAL_SOLAR_YIELDS
    }

