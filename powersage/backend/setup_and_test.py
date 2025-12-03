"""
Setup and test the enhanced OCR and report generation
"""
import os
import sys
import logging
import subprocess
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def run_command(command):
    """Run a command and return the output"""
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        logger.error(f"Command failed: {e}")
        logger.error(f"Error output: {e.stderr}")
        return None

def install_dependencies():
    """Install all required dependencies"""
    logger.info("Installing dependencies...")
    
    # Install OCR dependencies
    try:
        logger.info("Installing OCR dependencies...")
        run_command([sys.executable, "install_ml_dependencies.py"])
    except Exception as e:
        logger.error(f"Error installing OCR dependencies: {e}")
    
    # Install report dependencies
    try:
        logger.info("Installing report dependencies...")
        run_command([sys.executable, "install_report_dependencies.py"])
    except Exception as e:
        logger.error(f"Error installing report dependencies: {e}")
    
    # Create logo
    try:
        logger.info("Creating logo...")
        run_command([sys.executable, "create_logo.py"])
    except Exception as e:
        logger.error(f"Error creating logo: {e}")

def test_ocr():
    """Test OCR functionality"""
    logger.info("Testing OCR functionality...")
    
    try:
        result = run_command([sys.executable, "test_ocr.py"])
        if result is None:
            logger.error("OCR test failed")
            return False
        
        logger.info("OCR test completed successfully")
        return True
    except Exception as e:
        logger.error(f"Error testing OCR: {e}")
        return False

def test_report_generation():
    """Test report generation"""
    logger.info("Testing report generation...")
    
    try:
        result = run_command([sys.executable, "test_enhanced_report_simple.py"])
        if result is None:
            logger.error("Report generation test failed")
            return False
        
        logger.info("Report generation test completed successfully")
        return True
    except Exception as e:
        logger.error(f"Error testing report generation: {e}")
        return False

def main():
    """Main function"""
    logger.info("=== PowerSage Setup and Test ===")
    
    # Install dependencies
    install_dependencies()
    
    # Test OCR
    ocr_success = test_ocr()
    
    # Test report generation
    report_success = test_report_generation()
    
    # Print summary
    logger.info("\n=== Test Summary ===")
    logger.info(f"OCR Test: {'PASSED' if ocr_success else 'FAILED'}")
    logger.info(f"Report Generation Test: {'PASSED' if report_success else 'FAILED'}")
    
    if ocr_success and report_success:
        logger.info("\nAll tests passed!")
        logger.info("The system is ready to use.")
        return True
    else:
        logger.error("\nSome tests failed.")
        logger.error("Please check the logs for more information.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
