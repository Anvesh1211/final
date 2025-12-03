"""
Run PowerSage server with fixed OCR service
This script will run the PowerSage server with the fixed OCR service.
"""
import os
import sys
import logging
import subprocess
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def check_tesseract():
    """Check if Tesseract is installed"""
    logger.info("Checking Tesseract installation...")
    
    try:
        import shutil
        tesseract_path = shutil.which('tesseract')
        
        if tesseract_path:
            logger.info(f"Tesseract found at: {tesseract_path}")
            return True
        
        # Check if Tesseract is installed in the default location
        import os
        default_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        if os.path.exists(default_path):
            logger.info(f"Tesseract found at default path: {default_path}")
            return True
        
        logger.error("Tesseract not found")
        return False
    except Exception as e:
        logger.error(f"Error checking Tesseract: {e}")
        return False

def run_server():
    """Run the FastAPI server"""
    logger.info("Starting PowerSage server...")
    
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
    logger.info("=== PowerSage Server with Fixed OCR ===")
    
    # Check Tesseract installation
    if not check_tesseract():
        logger.warning("Tesseract OCR is not properly installed")
        logger.info("The OCR service may not work correctly")
        logger.info("Please install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki")
    
    # Run the server
    run_server()

if __name__ == "__main__":
    main()
