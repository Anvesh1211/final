"""
ImReady - Instant Solar Estimation Tool
Main FastAPI Application
"""
import os
import logging
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from .api.routes import router
from .core.config import settings
from .services.ml_predictor import initialize_predictor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler
    Initialize resources on startup, cleanup on shutdown
    """
    # Startup
    logger.info("Starting ImReady Solar Estimation Tool...")
    
    # Create necessary directories
    Path("uploads").mkdir(exist_ok=True)
    Path("reports").mkdir(exist_ok=True)
    Path("models").mkdir(exist_ok=True)
    
    # Initialize ML model if available
    model_path = Path(settings.MODEL_PATH)
    if model_path.exists():
        initialize_predictor(str(model_path))
        logger.info(f"ML model loaded from {model_path}")
    else:
        logger.warning(f"ML model not found at {model_path}. Using fallback calculations.")
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down ImReady...")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="""
    ## ImReady - Instant Solar Estimation Tool
    
    Upload an electricity bill or enter consumption data to get:
    - 🌞 Recommended solar capacity (kWp)
    - ⚡ Annual energy generation (kWh)
    - 💰 Cost savings analysis
    - 🌍 CO₂ reduction estimates
    - 📄 Professional PDF report
    
    ### Quick Start
    1. Upload your electricity bill using `/api/v1/upload`
    2. Extract data with `/api/v1/extract/{file_id}`
    3. Get estimation with `/api/v1/estimate/from-bill/{file_id}`
    4. Generate report with `/api/v1/report/generate`
    
    Or use the complete flow endpoint `/api/v1/complete-flow` for everything in one call.
    """,
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix=settings.API_PREFIX)

# Mount static directories
if Path("reports").exists():
    app.mount("/reports", StaticFiles(directory="reports"), name="reports")

if Path("uploads").exists():
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/", include_in_schema=False)
async def root():
    """Redirect to API documentation"""
    return RedirectResponse(url="/docs")


@app.get("/api", include_in_schema=False)
async def api_root():
    """API root endpoint"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
        "health": f"{settings.API_PREFIX}/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

