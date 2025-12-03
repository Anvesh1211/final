"""
Verify that the OCR fix is working correctly
This script will test all aspects of the OCR service and API endpoints.
"""
import os
import sys
import json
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

def test_ocr():
    """Test the OCR service"""
    logger.info("Testing OCR service...")
    
    result = run_command([sys.executable, "test_ocr_direct.py"])
    if result is None:
        logger.error("OCR test failed")
        return False
    
    logger.info("OCR test completed successfully")
    return True

def test_complete_flow():
    """Test the complete-flow endpoint"""
    logger.info("Testing complete-flow endpoint...")
    
    result = run_command([sys.executable, "test_complete_flow.py"])
    if result is None:
        logger.error("Complete-flow test failed")
        return False
    
    logger.info("Complete-flow test completed successfully")
    return True

def check_server():
    """Check if the server is running"""
    logger.info("Checking if the server is running...")
    
    try:
        import requests
        response = requests.get("http://localhost:8000/")
        if response.status_code == 200:
            logger.info("Server is running")
            return True
        else:
            logger.error(f"Server returned status code: {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"Error checking server: {e}")
        return False

def main():
    """Main function"""
    logger.info("=== PowerSage OCR Fix Verification ===")
    
    # Check if the server is running
    server_running = check_server()
    if not server_running:
        logger.error("Server is not running, please start it with: python -m uvicorn app.main:app --reload")
        return False
    
    # Test OCR
    ocr_success = test_ocr()
    if not ocr_success:
        logger.error("OCR test failed")
        return False
    
    # Test complete-flow
    complete_flow_success = test_complete_flow()
    if not complete_flow_success:
        logger.error("Complete-flow test failed")
        return False
    
    logger.info("\n=== OCR Fix Verification Completed Successfully ===")
    logger.info("All tests passed!")
    logger.info("The OCR service is now working correctly.")
    logger.info("The 400 Bad Request error has been fixed.")
    
    return True

if __name__ == "__main__":
    try:
        import requests
    except ImportError:
        logger.error("The 'requests' package is required. Installing...")
        run_command([sys.executable, "-m", "pip", "install", "requests"])
        logger.info("'requests' package installed")
    
    success = main()
    sys.exit(0 if success else 1)
