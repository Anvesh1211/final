"""
Test client for PowerSage enhanced features
"""
import os
import sys
import json
import logging
import requests
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Constants
API_BASE_URL = "http://localhost:8000/api/v1"

def create_test_bill():
    """Create a test bill image"""
    logger.info("Creating test bill image...")
    
    try:
        from PIL import Image, ImageDraw, ImageFont
        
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
    except Exception as e:
        logger.error(f"Error creating test bill: {e}")
        return None

def upload_file(file_path):
    """Upload a file to the server"""
    logger.info(f"Uploading file: {file_path}")
    
    try:
        with open(file_path, "rb") as f:
            response = requests.post(
                f"{API_BASE_URL}/upload",
                files={"file": f}
            )
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"File uploaded successfully: {result}")
            return result.get("file_id")
        else:
            logger.error(f"Failed to upload file: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        return None

def extract_bill_data(file_id):
    """Extract bill data from the uploaded file"""
    logger.info(f"Extracting bill data for file ID: {file_id}")
    
    try:
        response = requests.post(f"{API_BASE_URL}/extract/{file_id}")
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"Bill data extracted successfully: {json.dumps(result, indent=2)}")
            return result
        else:
            logger.error(f"Failed to extract bill data: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        logger.error(f"Error extracting bill data: {e}")
        return None

def complete_flow(file_path):
    """Test the complete-flow endpoint with a file"""
    logger.info(f"Testing complete-flow with file: {file_path}")
    
    try:
        with open(file_path, "rb") as f:
            response = requests.post(
                f"{API_BASE_URL}/complete-flow",
                files={"file": f},
                data={
                    "tariff_rate": "8.5",
                    "consumer_type": "commercial",
                    "customer_name": "Test Customer",
                    "generate_pdf": "true"
                }
            )
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"Complete-flow successful: {json.dumps(result, indent=2)}")
            
            # Download the generated report
            if result.get("report") and result["report"].get("pdf_url"):
                pdf_url = result["report"]["pdf_url"]
                download_report(pdf_url)
            
            return True
        else:
            logger.error(f"Complete-flow failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        logger.error(f"Error in complete-flow: {e}")
        return False

def download_report(pdf_url):
    """Download the generated report"""
    logger.info(f"Downloading report: {pdf_url}")
    
    try:
        response = requests.get(f"http://localhost:8000{pdf_url}")
        
        if response.status_code == 200:
            # Save the PDF
            filename = pdf_url.split("/")[-1]
            with open(filename, "wb") as f:
                f.write(response.content)
            logger.info(f"Report downloaded: {filename}")
            return filename
        else:
            logger.error(f"Failed to download report: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        logger.error(f"Error downloading report: {e}")
        return None

def main():
    """Main function"""
    logger.info("=== PowerSage Test Client ===")
    
    # Check if server is running
    try:
        response = requests.get("http://localhost:8000/api/v1")
        if response.status_code != 200:
            logger.error("Server is not running or not accessible")
            logger.info("Please start the server with: python run_enhanced_server.py")
            return False
    except Exception:
        logger.error("Server is not running or not accessible")
        logger.info("Please start the server with: python run_enhanced_server.py")
        return False
    
    # Create test bill
    bill_path = create_test_bill()
    if not bill_path:
        logger.error("Failed to create test bill")
        return False
    
    # Test file upload and extraction
    file_id = upload_file(bill_path)
    if file_id:
        extract_bill_data(file_id)
    
    # Test complete flow
    complete_flow(bill_path)
    
    logger.info("\n=== Test Complete ===")
    logger.info("Check the downloaded PDF report for the enhanced features")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
