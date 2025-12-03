"""
Test the complete-flow endpoint with a sample bill
"""
import os
import sys
import json
import logging
import asyncio
import aiohttp
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Constants
API_BASE_URL = "http://localhost:8000/api/v1"
TEST_IMAGE_PATH = "test_bill.jpg"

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
    image.save(TEST_IMAGE_PATH)
    logger.info(f"Test bill image created: {TEST_IMAGE_PATH}")
    return TEST_IMAGE_PATH

async def upload_file(session, file_path):
    """Upload a file to the server"""
    logger.info(f"Uploading file: {file_path}")
    
    url = f"{API_BASE_URL}/upload"
    
    with open(file_path, "rb") as f:
        form_data = aiohttp.FormData()
        form_data.add_field("file", f, filename=os.path.basename(file_path))
        
        async with session.post(url, data=form_data) as response:
            if response.status == 200:
                result = await response.json()
                logger.info(f"File uploaded successfully: {result}")
                return result.get("file_id")
            else:
                error_text = await response.text()
                logger.error(f"Failed to upload file: {response.status} - {error_text}")
                return None

async def extract_bill_data(session, file_id):
    """Extract bill data from the uploaded file"""
    logger.info(f"Extracting bill data for file ID: {file_id}")
    
    url = f"{API_BASE_URL}/extract/{file_id}"
    
    async with session.post(url) as response:
        if response.status == 200:
            result = await response.json()
            logger.info(f"Bill data extracted successfully: {json.dumps(result, indent=2)}")
            return result
        else:
            error_text = await response.text()
            logger.error(f"Failed to extract bill data: {response.status} - {error_text}")
            return None

async def test_complete_flow(session, file_path):
    """Test the complete-flow endpoint with a file"""
    logger.info(f"Testing complete-flow with file: {file_path}")
    
    url = f"{API_BASE_URL}/complete-flow"
    
    with open(file_path, "rb") as f:
        form_data = aiohttp.FormData()
        form_data.add_field("file", f, filename=os.path.basename(file_path))
        form_data.add_field("tariff_rate", "8.5")
        form_data.add_field("consumer_type", "commercial")
        form_data.add_field("customer_name", "Test Customer")
        form_data.add_field("generate_pdf", "true")
        
        async with session.post(url, data=form_data) as response:
            status = response.status
            try:
                result = await response.json()
                if status == 200:
                    logger.info(f"Complete-flow successful: {json.dumps(result, indent=2)}")
                    return True
                else:
                    logger.error(f"Complete-flow failed with status {status}: {json.dumps(result, indent=2)}")
                    return False
            except:
                error_text = await response.text()
                logger.error(f"Complete-flow failed with status {status}: {error_text}")
                return False

async def test_complete_flow_with_manual_input(session):
    """Test the complete-flow endpoint with manual input"""
    logger.info("Testing complete-flow with manual input")
    
    url = f"{API_BASE_URL}/complete-flow"
    
    form_data = aiohttp.FormData()
    form_data.add_field("annual_kwh", "5000")
    form_data.add_field("tariff_rate", "8.5")
    form_data.add_field("consumer_type", "commercial")
    form_data.add_field("customer_name", "Test Customer")
    form_data.add_field("generate_pdf", "true")
    
    async with session.post(url, data=form_data) as response:
        status = response.status
        try:
            result = await response.json()
            if status == 200:
                logger.info(f"Complete-flow with manual input successful: {json.dumps(result, indent=2)}")
                return True
            else:
                logger.error(f"Complete-flow with manual input failed with status {status}: {json.dumps(result, indent=2)}")
                return False
        except:
            error_text = await response.text()
            logger.error(f"Complete-flow with manual input failed with status {status}: {error_text}")
            return False

async def main():
    """Main function"""
    logger.info("=== Testing PowerSage Complete Flow ===")
    
    # Create test image
    image_path = create_test_image()
    
    # Test the API
    async with aiohttp.ClientSession() as session:
        # Test upload
        file_id = await upload_file(session, image_path)
        if not file_id:
            logger.error("Failed to upload file, aborting test")
            return False
        
        # Test extract
        extracted_data = await extract_bill_data(session, file_id)
        if not extracted_data:
            logger.error("Failed to extract bill data, but continuing with test")
        
        # Test complete-flow with file
        success_file = await test_complete_flow(session, image_path)
        
        # Test complete-flow with manual input
        success_manual = await test_complete_flow_with_manual_input(session)
        
        # Overall success
        if success_file and success_manual:
            logger.info("All tests passed successfully!")
            return True
        else:
            logger.error("Some tests failed")
            return False

if __name__ == "__main__":
    try:
        loop = asyncio.get_event_loop()
        success = loop.run_until_complete(main())
        sys.exit(0 if success else 1)
    except Exception as e:
        logger.error(f"Test failed with error: {e}")
        sys.exit(1)
