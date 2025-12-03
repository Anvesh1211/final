"""
Run the PowerSage server with all enhanced features
"""
import os
import sys
import logging
import subprocess
import time
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def check_dependencies():
    """Check if all required dependencies are installed"""
    logger.info("Checking dependencies...")
    
    # Check for required directories
    static_dir = Path("static")
    if not static_dir.exists():
        logger.warning("Static directory not found, creating...")
        static_dir.mkdir(exist_ok=True)
    
    reports_dir = Path("reports")
    if not reports_dir.exists():
        logger.warning("Reports directory not found, creating...")
        reports_dir.mkdir(exist_ok=True)
    
    # Check for logo
    logo_path = static_dir / "logo.png"
    if not logo_path.exists():
        logger.warning("Logo not found, creating...")
        try:
            subprocess.run([sys.executable, "create_logo.py"], check=True)
        except Exception as e:
            logger.error(f"Error creating logo: {e}")
    
    # Check for required packages
    try:
        import reportlab
        logger.info("ReportLab is installed")
    except ImportError:
        logger.warning("ReportLab is not installed, installing...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "reportlab"], check=True)
        except Exception as e:
            logger.error(f"Error installing ReportLab: {e}")
    
    try:
        import nltk
        logger.info("NLTK is installed")
    except ImportError:
        logger.warning("NLTK is not installed, installing...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "nltk"], check=True)
        except Exception as e:
            logger.error(f"Error installing NLTK: {e}")
    
    try:
        import cv2
        logger.info("OpenCV is installed")
    except ImportError:
        logger.warning("OpenCV is not installed, installing...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "opencv-python"], check=True)
        except Exception as e:
            logger.error(f"Error installing OpenCV: {e}")

def run_server():
    """Run the FastAPI server"""
    logger.info("Starting PowerSage server with enhanced features...")
    
    try:
        # Run the server
        subprocess.run(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"],
            check=True
        )
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Error running server: {e}")

def main():
    """Main function"""
    logger.info("=== PowerSage Server with Enhanced Features ===")
    
    # Check dependencies
    check_dependencies()
    
    # Print feature information
    logger.info("\nEnhanced features enabled:")
    logger.info("1. Advanced OCR with ML-based extraction")
    logger.info("2. Professional PDF report generation")
    logger.info("3. Improved error handling and logging")
    
    # Run the server
    run_server()

if __name__ == "__main__":
    main()
