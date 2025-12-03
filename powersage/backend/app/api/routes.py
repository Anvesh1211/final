"""API Routes"""
import uuid
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Depends
from fastapi.responses import FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from ..core.config import settings
from ..models.schemas import (
    UserSignup, UserLogin, UserResponse, AuthResponse,
    BillUploadResponse, ExtractedBillData, ManualInput, SolarInput, SolarResult,
    ReportRequest, ReportResponse, HealthCheck, ConsumerType,
)
from ..db.database import create_user, get_user_by_email, get_user_by_id, serialize_user, save_report
from ..services.auth import auth_service
from ..services.solar_calculator import solar_calculator
from ..services.ocr_service import ocr_service
from ..services.ml_predictor import ml_predictor
from ..services.report_generator import report_generator

logger = logging.getLogger(__name__)
router = APIRouter()
security = HTTPBearer(auto_error=False)

UPLOAD_DIR = Path(settings.UPLOAD_DIR)
UPLOAD_DIR.mkdir(exist_ok=True)


def get_current_user(creds: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    if not creds:
        return None
    user_id = auth_service.decode_token(creds.credentials)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


def require_user(user=Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="Auth required")
    return user


@router.get("/health", response_model=HealthCheck, tags=["Health"])
async def health():
    return HealthCheck(status="healthy", version=settings.APP_VERSION, timestamp=datetime.now())


@router.post("/auth/register", response_model=AuthResponse, tags=["Auth"])
async def register(payload: UserSignup):
    try:
        # Check if email already exists
        existing_user = get_user_by_email(payload.email)
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Hash password
        try:
            pw_hash = auth_service.hash_password(payload.password)
        except Exception as e:
            logger.error(f"Password hashing error: {e}")
            raise HTTPException(status_code=500, detail="Error processing password")
        
        # Create user
        try:
            user = create_user(payload.name, payload.email, pw_hash, payload.usn)
            if not user:
                raise HTTPException(status_code=500, detail="Failed to create user")
        except Exception as e:
            logger.error(f"User creation error: {e}")
            raise HTTPException(status_code=500, detail="Database error during registration")
        
        # Create token
        token = auth_service.create_access_token(user["id"])
        
        return AuthResponse(access_token=token, user=UserResponse(**serialize_user(user)))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(status_code=500, detail="Registration failed")


@router.post("/auth/login", response_model=AuthResponse, tags=["Auth"])
async def login(payload: UserLogin):
    try:
        # Get user by email
        user = get_user_by_email(payload.email)
        if not user:
            logger.warning(f"Login attempt with non-existent email: {payload.email}")
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Verify password
        if not auth_service.verify_password(payload.password, user.get("password_hash", "")):
            logger.warning(f"Failed login attempt for user: {payload.email}")
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Create token
        try:
            token = auth_service.create_access_token(user["id"])
        except Exception as e:
            logger.error(f"Token creation error: {e}")
            raise HTTPException(status_code=500, detail="Authentication error")
        
        logger.info(f"Successful login for user: {payload.email}")
        return AuthResponse(access_token=token, user=UserResponse(**serialize_user(user)))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=500, detail="Login failed")


@router.get("/auth/me", response_model=UserResponse, tags=["Auth"])
async def me(user=Depends(require_user)):
    return UserResponse(**serialize_user(user))


@router.post("/upload", response_model=BillUploadResponse, tags=["Bill"])
async def upload(file: UploadFile = File(...)):
    ext = Path(file.filename).suffix.lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Invalid file type")
    content = await file.read()
    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large")
    file_id = str(uuid.uuid4())
    (UPLOAD_DIR / f"{file_id}{ext}").write_bytes(content)
    return BillUploadResponse(file_id=file_id, filename=file.filename, message="Uploaded")


@router.post("/extract/{file_id}", response_model=ExtractedBillData, tags=["Bill"])
async def extract(file_id: str):
    path = None
    for ext in settings.ALLOWED_EXTENSIONS:
        p = UPLOAD_DIR / f"{file_id}{ext}"
        if p.exists():
            path = p
            break
    if not path:
        raise HTTPException(status_code=404, detail="File not found")
    
    file_type = "pdf" if path.suffix.lower() == ".pdf" else "image"
    
    # Check if OCR service is available
    if not ocr_service.available:
        logger.error("OCR service is not available")
        raise HTTPException(status_code=500, detail="OCR service is not available")
    
    # Check if Poppler is available for PDF files
    if file_type == "pdf" and not ocr_service.poppler_available:
        logger.error("PDF processing is not available. Poppler is not properly installed.")
        raise HTTPException(status_code=500, detail="PDF processing is not available. Please install Poppler.")
    
    try:
        # Process the file
        result = ocr_service.parse_bill(path.read_bytes(), file_type)
        
        # Check if extraction was successful
        if not result.units_consumed and not result.total_amount:
            logger.error(f"OCR failed to extract data from {file_id}")
            raise HTTPException(status_code=400, detail="OCR processing failed to extract data from the bill")
        
        return result
    except Exception as e:
        logger.error(f"OCR processing error: {e}")
        raise HTTPException(status_code=500, detail=f"OCR processing error: {str(e)}")


@router.post("/estimate/from-bill/{file_id}", response_model=SolarResult, tags=["Estimation"])
async def estimate_bill(file_id: str, solar_offset: float = 0.8, consumer_type: ConsumerType = ConsumerType.COMMERCIAL):
    try:
        extracted = await extract(file_id)
        if not extracted.units_consumed:
            raise HTTPException(status_code=400, detail="Could not extract consumption from the bill")
        
        inp = SolarInput(
            annual_consumption_kwh=extracted.units_consumed * 12,
            tariff_rate=extracted.tariff_rate or settings.DEFAULT_TARIFF,
            state=extracted.state, consumer_type=consumer_type, solar_offset=solar_offset,
        )
        return solar_calculator.estimate(inp)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error estimating from bill: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing bill: {str(e)}")


@router.post("/estimate/manual", response_model=SolarResult, tags=["Estimation"])
async def estimate_manual(data: ManualInput):
    annual = sum(data.monthly_kwh) if len(data.monthly_kwh) == 12 else (sum(data.monthly_kwh) / len(data.monthly_kwh)) * 12
    inp = SolarInput(annual_consumption_kwh=annual, tariff_rate=data.tariff_rate, consumer_type=data.consumer_type)
    result = solar_calculator.estimate(inp)
    if ml_predictor.model_loaded:
        ml = ml_predictor.full_prediction(annual / 12, data.tariff_rate)
        result.ml_insights = {"predicted_bill": ml["bill_prediction"]["predicted_bill"]}
    return result


@router.post("/estimate/quick", response_model=SolarResult, tags=["Estimation"])
async def estimate_quick(
    annual_kwh: float = Form(...), tariff_rate: float = Form(...),
    state: Optional[str] = Form(None), consumer_type: ConsumerType = Form(ConsumerType.COMMERCIAL),
):
    return solar_calculator.estimate(SolarInput(annual_consumption_kwh=annual_kwh, tariff_rate=tariff_rate, state=state, consumer_type=consumer_type))


@router.post("/ml/predict", tags=["ML"])
async def ml_predict(monthly_kwh: float = Form(...), tariff_rate: float = Form(...), city: str = Form("Pune"), company: str = Form("MSEDCL")):
    return ml_predictor.full_prediction(monthly_kwh, tariff_rate, city, company)


@router.post("/report/generate", response_model=ReportResponse, tags=["Reports"])
async def gen_report(request: ReportRequest, user=Depends(get_current_user)):
    if user:
        request.customer_name = request.customer_name or user.get("name")
        request.customer_email = request.customer_email or user.get("email")
    resp = report_generator.generate_report(request)
    try:
        # Extract the bill data if available
        extracted_bill_data = request.extracted_bill_data.model_dump() if request.extracted_bill_data else None
        
        # Save all report data including extracted bill data
        save_report(
            resp.report_id, 
            resp.pdf_url, 
            resp.share_url, 
            request.estimation_result.model_dump(), 
            request.input_data.model_dump(), 
            extracted_bill_data,
            user
        )
        logger.info(f"Report {resp.report_id} saved successfully")
    except Exception as e:
        logger.error(f"Save report failed: {e}")
    return resp


@router.get("/report/download/{filename}", tags=["Reports"])
async def download(filename: str):
    path = report_generator.get_report_path(filename)
    if not path:
        raise HTTPException(status_code=404, detail="Not found")
    return FileResponse(path, media_type="application/pdf", filename=filename)


@router.post("/complete-flow", tags=["Flow"])
async def complete(
    file: UploadFile = File(None), annual_kwh: Optional[float] = Form(None), monthly_kwh: Optional[float] = Form(None),
    tariff_rate: float = Form(8.0), state: Optional[str] = Form(None), consumer_type: ConsumerType = Form(ConsumerType.COMMERCIAL),
    customer_name: Optional[str] = Form(None), generate_pdf: bool = Form(True), user=Depends(get_current_user),
):
    try:
        logger.info("Starting complete-flow process")
        consumption = None
        extracted = None
        
        # Log input parameters
        logger.info(f"Input parameters: annual_kwh={annual_kwh}, monthly_kwh={monthly_kwh}, tariff_rate={tariff_rate}")
        logger.info(f"File provided: {file is not None and file.filename is not None}")
        
        if file and file.filename:
            try:
                ext = Path(file.filename).suffix.lower()
                logger.info(f"File extension: {ext}")
                
                if ext in settings.ALLOWED_EXTENSIONS:
                    logger.info(f"Processing file: {file.filename}")
                    content = await file.read()
                    logger.info(f"File read successfully, size: {len(content)} bytes")
                    
                    # Check OCR service availability
                    if not ocr_service.available:
                        logger.error("OCR service is not available")
                        raise HTTPException(status_code=500, detail="OCR service is not available")
                    
                    # For PDF files, check if Poppler is available
                    if ext == ".pdf" and not ocr_service.poppler_available:
                        logger.warning("PDF processing may not work correctly - Poppler not available")
                    
                    # Process the file with OCR
                    file_type = "pdf" if ext == ".pdf" else "image"
                    logger.info(f"Processing file with OCR as {file_type}")
                    extracted = ocr_service.parse_bill(content, file_type)
                    
                    logger.info(f"OCR extraction result: units={extracted.units_consumed}, amount={extracted.total_amount}, rate={extracted.tariff_rate}")
                    
                    if extracted.units_consumed:
                        consumption = extracted.units_consumed * 12
                        tariff_rate = extracted.tariff_rate or tariff_rate
                        state = extracted.state or state
                        logger.info(f"Using extracted consumption: {consumption} kWh/year")
                    else:
                        logger.warning("OCR could not extract units consumed from the bill")
                else:
                    logger.warning(f"Unsupported file extension: {ext}")
            except Exception as e:
                logger.error(f"Error processing file: {str(e)}")
                # Continue with manual inputs instead of failing
        
        # Use manual inputs if no consumption from OCR
        if not consumption:
            logger.info("Using manual inputs for consumption")
            if annual_kwh:
                consumption = annual_kwh
                logger.info(f"Using annual consumption: {consumption} kWh/year")
            elif monthly_kwh:
                consumption = monthly_kwh * 12
                logger.info(f"Using monthly consumption: {monthly_kwh} kWh/month, annual: {consumption} kWh/year")
        
        # Validate consumption data
        if not consumption:
            logger.error("No consumption data provided")
            raise HTTPException(status_code=400, detail="Please provide consumption data either through a bill or manual input")
        
        # Calculate solar estimate
        logger.info(f"Calculating solar estimate with: consumption={consumption}, tariff={tariff_rate}, state={state}, type={consumer_type}")
        result = solar_calculator.estimate(SolarInput(annual_consumption_kwh=consumption, tariff_rate=tariff_rate, state=state, consumer_type=consumer_type))
        logger.info("Solar estimation completed successfully")
        
        report = None
        if generate_pdf:
            try:
                logger.info("Generating PDF report")
                # Include extracted bill data in the report request
                req = ReportRequest(
                    estimation_result=result, 
                    input_data=SolarInput(annual_consumption_kwh=consumption, tariff_rate=tariff_rate), 
                    customer_name=customer_name or (user.get("name") if user else None),
                    extracted_bill_data=extracted
                )
                report = report_generator.generate_report(req)
                logger.info(f"PDF report generated: {report.report_id}")
                
                # Save report with extracted bill data
                try:
                    logger.info("Saving report to database")
                    save_report(
                        report.report_id, 
                        report.pdf_url, 
                        report.share_url, 
                        result.model_dump(), 
                        req.input_data.model_dump(), 
                        extracted.model_dump() if extracted else None,
                        user
                    )
                    logger.info(f"Complete flow report {report.report_id} saved successfully")
                except Exception as e:
                    logger.error(f"Complete flow report save failed: {e}")
            except Exception as e:
                logger.error(f"Error generating report: {e}")
                # Continue without report
        
        logger.info("Complete-flow process completed successfully")
        return {"status": "success", "estimation": result, "extracted_bill_data": extracted, "report": report}
    
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Unexpected error in complete-flow: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")


@router.get("/utilities", tags=["Utils"])
async def utilities():
    return {"utilities": ml_predictor.UTILITY_COMPANIES}


@router.get("/cities", tags=["Utils"])
async def cities():
    return {"cities": ml_predictor.CITIES}


@router.get("/solar-yields", tags=["Utils"])
async def yields():
    return {"state_yields": settings.STATE_YIELDS}
