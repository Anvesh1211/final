"""
Test OCR functionality in PowerSage
This script will test the OCR service with both image and PDF files.
"""
import os
import sys
import logging
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Add the current directory to the path so we can import from app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def create_test_image():
    """Create a test bill image for OCR testing"""
    logger.info("Creating test bill image...")
    
    # Create a blank image
    width, height = 800, 1000
    image = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(image)
    
    # Try to use a system font
    try:
        font = ImageFont.truetype("arial.ttf", 24)
        small_font = ImageFont.truetype("arial.ttf", 16)
    except:
        # Fallback to default
        font = ImageFont.load_default()
        small_font = ImageFont.load_default()
    
    # Draw bill content
    draw.text((50, 50), "ELECTRICITY BILL", fill='black', font=font)
    draw.text((50, 100), "Customer: John Doe", fill='black', font=font)
    draw.text((50, 150), "Customer Number: 123456789", fill='black', font=font)
    draw.text((50, 200), "Bill Date: 01/12/2025", fill='black', font=font)
    draw.text((50, 250), "Units Consumed: 450", fill='black', font=font)
    draw.text((50, 300), "Rate per Unit: Rs. 8.5", fill='black', font=font)
    draw.text((50, 350), "Total Amount: Rs. 3,825.00", fill='black', font=font)
    draw.text((50, 400), "Due Date: 15/12/2025", fill='black', font=font)
    
    # Draw a border
    draw.rectangle([(20, 20), (width-20, height-20)], outline='black', width=2)
    
    # Add some additional text
    draw.text((50, 500), "MSEDCL", fill='black', font=small_font)
    draw.text((50, 530), "Pune, Maharashtra", fill='black', font=small_font)
    
    # Save the image
    image_path = "test_bill.jpg"
    image.save(image_path)
    logger.info(f"Test bill image created: {image_path}")
    return image_path

def test_ocr_service():
    """Test the OCR service"""
    logger.info("Testing OCR service...")
    
    try:
        from app.services.ocr_service import ocr_service
        
        # Check if OCR service is available
        if not ocr_service.available:
            logger.error("OCR service is not available")
            return False
        
        logger.info(f"OCR service available: {ocr_service.available}")
        logger.info(f"Tesseract available: {ocr_service.tesseract_available}")
        logger.info(f"Poppler available: {ocr_service.poppler_available}")
        
        if hasattr(ocr_service, 'poppler_path'):
            logger.info(f"Poppler path: {ocr_service.poppler_path}")
        
        return True
    except Exception as e:
        logger.error(f"Error testing OCR service: {e}")
        return False

def test_image_ocr(image_path):
    """Test OCR with an image file"""
    logger.info(f"Testing OCR with image: {image_path}")
    
    try:
        from app.services.ocr_service import ocr_service
        
        # Read the image file
        with open(image_path, "rb") as f:
            content = f.read()
        
        # Process the image
        result = ocr_service.parse_bill(content, "image")
        
        logger.info("OCR Result:")
        logger.info(f"  Units Consumed: {result.units_consumed}")
        logger.info(f"  Total Amount: {result.total_amount}")
        logger.info(f"  Tariff Rate: {result.tariff_rate}")
        logger.info(f"  Confidence: {result.extraction_confidence}")
        
        return result.units_consumed is not None
    except Exception as e:
        logger.error(f"Error testing image OCR: {e}")
        return False

def check_poppler_installation():
    """Check if Poppler is installed"""
    logger.info("Checking Poppler installation...")
    
    try:
        import shutil
        
        # Check if poppler binaries are in PATH
        pdftoppm_path = shutil.which('pdftoppm')
        pdfinfo_path = shutil.which('pdfinfo')
        
        if pdftoppm_path and pdfinfo_path:
            logger.info(f"Poppler found in PATH: {pdftoppm_path}")
            return True
        
        # Check common installation paths
        poppler_paths = [
            Path("C:/poppler/Library/bin"),
            Path("C:/Program Files/poppler/bin"),
            Path("C:/Program Files/poppler-23.08.0/Library/bin"),
            Path("C:/Program Files (x86)/poppler/bin"),
            Path("C:/Users/user/AppData/Local/Programs/poppler/bin")
        ]
        
        for path in poppler_paths:
            if (path / "pdftoppm.exe").exists():
                logger.info(f"Poppler found at: {path}")
                return True
        
        logger.error("Poppler not found")
        return False
    except Exception as e:
        logger.error(f"Error checking Poppler installation: {e}")
        return False

def main():
    """Main function"""
    logger.info("=== PowerSage OCR Test ===")
    
    # Check Poppler installation
    poppler_installed = check_poppler_installation()
    if not poppler_installed:
        logger.warning("Poppler is not installed or not found in PATH")
        logger.info("Installing Poppler...")
        
        try:
            from install_poppler import main as install_poppler
            install_success = install_poppler()
            
            if not install_success:
                logger.error("Failed to install Poppler")
                logger.info("Please run 'python install_poppler.py' to install Poppler manually")
        except Exception as e:
            logger.error(f"Error installing Poppler: {e}")
            logger.info("Please run 'python install_poppler.py' to install Poppler manually")
    
    # Test OCR service
    service_available = test_ocr_service()
    if not service_available:
        logger.error("OCR service is not available")
        return False
    
    # Create and test with a test image
    image_path = create_test_image()
    image_success = test_image_ocr(image_path)
    
    if image_success:
        logger.info("OCR test successful!")
        return True
    else:
        logger.error("OCR test failed")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
