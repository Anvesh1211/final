"""
Test the enhanced report generator
"""
import sys
import logging
from pathlib import Path
from datetime import datetime
from app.models.schemas import (
    ReportRequest, SolarResult, SolarInput, ExtractedBillData, ConsumerType
)
from app.services.report_generator import report_generator

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def create_test_data():
    """Create test data for the report generator"""
    # Create solar result
    solar_result = SolarResult(
        recommended_capacity_kwp=5.0,
        minimum_capacity_kwp=3.5,
        maximum_capacity_kwp=6.5,
        annual_generation_kwh=7500.0,
        monthly_generation_kwh=[
            531.25, 562.5, 625.0, 656.25, 687.5, 656.25, 
            593.75, 562.5, 593.75, 625.0, 593.75, 531.25
        ],
        specific_yield=1500.0,
        capacity_utilization_factor=17.12,
        annual_savings_inr=63750.0,
        monthly_savings_inr=5312.5,
        total_investment_inr=250000.0,
        payback_years=3.92,
        roi_percentage=1032.55,
        lcoe=1.48,
        npv_25yr=815210.28,
        irr_percentage=15.0,
        co2_reduction_tons_year=6.15,
        co2_reduction_lifetime=138.38,
        trees_equivalent=276,
        estimated_panels=10,
        required_area_sqm=22.0,
        calculation_date=datetime.now()
    )
    
    # Create solar input
    solar_input = SolarInput(
        annual_consumption_kwh=10000.0,
        tariff_rate=8.5,
        state="Maharashtra",
        consumer_type=ConsumerType.COMMERCIAL,
        solar_offset=0.8
    )
    
    # Create extracted bill data
    extracted_bill_data = ExtractedBillData(
        consumer_name="Test Customer",
        consumer_number="123456789",
        units_consumed=850.0,
        total_amount=7225.0,
        tariff_rate=8.5,
        city="Mumbai",
        state="Maharashtra",
        extraction_confidence=0.85,
        extraction_metadata={
            "extraction_method": "ml",
            "processing_time_ms": 1250
        }
    )
    
    # Create report request
    report_request = ReportRequest(
        estimation_result=solar_result,
        input_data=solar_input,
        customer_name="Test Customer",
        customer_email="test@example.com",
        extracted_bill_data=extracted_bill_data
    )
    
    return report_request

def test_report_generator():
    """Test the enhanced report generator"""
    logger.info("Testing enhanced report generator...")
    
    # Create test data
    report_request = create_test_data()
    
    # Generate report
    try:
        response = report_generator.generate_report(report_request)
        logger.info(f"Report generated: {response.report_id}")
        logger.info(f"PDF URL: {response.pdf_url}")
        
        # Check if the report file exists
        report_path = report_generator.get_report_path(f"solar_report_{response.report_id}.pdf")
        if report_path and report_path.exists():
            logger.info(f"Report file created: {report_path}")
            logger.info(f"File size: {report_path.stat().st_size} bytes")
            return True
        else:
            logger.error("Report file not found")
            return False
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        return False

if __name__ == "__main__":
    success = test_report_generator()
    sys.exit(0 if success else 1)
