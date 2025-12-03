"""
Fix OCR and Poppler issues in PowerSage
This script will fix the OCR and Poppler issues in PowerSage.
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

def install_poppler():
    """Install Poppler"""
    logger.info("Installing Poppler...")
    
    try:
        # Run the Poppler installer
        result = run_command([sys.executable, "install_poppler.py"])
        if result is None:
            logger.error("Failed to install Poppler")
            return False
        
        logger.info("Poppler installed successfully")
        return True
    except Exception as e:
        logger.error(f"Error installing Poppler: {e}")
        return False

def test_ocr():
    """Test OCR functionality"""
    logger.info("Testing OCR functionality...")
    
    try:
        # Run the OCR test script
        result = run_command([sys.executable, "test_ocr.py"])
        if result is None:
            logger.error("OCR test failed")
            return False
        
        logger.info("OCR test completed successfully")
        return True
    except Exception as e:
        logger.error(f"Error testing OCR: {e}")
        return False

def update_api_routes():
    """Update API routes to handle OCR errors better"""
    logger.info("Updating API routes...")
    
    try:
        routes_file = Path("app/api/routes.py")
        if not routes_file.exists():
            logger.error(f"Routes file not found: {routes_file}")
            return False
        
        # Read the file
        content = routes_file.read_text()
        
        # Check if we need to update the extract endpoint
        if "raise HTTPException(status_code=400, detail=\"OCR processing failed\")" not in content:
            # Find the extract endpoint
            extract_start = content.find("@router.post(\"/extract/{file_id}\"")
            if extract_start == -1:
                logger.error("Could not find extract endpoint in routes file")
                return False
            
            # Find the end of the function
            extract_end = content.find("@router", extract_start + 1)
            if extract_end == -1:
                extract_end = len(content)
            
            extract_function = content[extract_start:extract_end]
            
            # Update the function to handle OCR errors better
            updated_function = extract_function.replace(
                "return ocr_service.parse_bill(path.read_bytes(), file_type)",
                "result = ocr_service.parse_bill(path.read_bytes(), file_type)\n"
                "    if not result.units_consumed and not result.total_amount:\n"
                "        logger.error(f\"OCR failed to extract data from {file_id}\")\n"
                "        raise HTTPException(status_code=400, detail=\"OCR processing failed\")\n"
                "    return result"
            )
            
            # Replace the function in the content
            new_content = content.replace(extract_function, updated_function)
            
            # Write the updated content back to the file
            routes_file.write_text(new_content)
            
            logger.info("API routes updated successfully")
        else:
            logger.info("API routes already updated")
        
        return True
    except Exception as e:
        logger.error(f"Error updating API routes: {e}")
        return False

def main():
    """Main function"""
    logger.info("=== PowerSage OCR Fix ===")
    
    # Install Poppler
    if not install_poppler():
        logger.error("Failed to install Poppler")
        return False
    
    # Update API routes
    if not update_api_routes():
        logger.error("Failed to update API routes")
        return False
    
    # Test OCR
    if not test_ocr():
        logger.error("OCR test failed")
        return False
    
    logger.info("\n=== OCR Fix Completed Successfully ===")
    logger.info("The 400 Bad Request error should now be fixed.")
    logger.info("Please restart the server to apply the changes.")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
