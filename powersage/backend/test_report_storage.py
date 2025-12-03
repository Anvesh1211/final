"""Test script to verify report storage with extracted bill data"""
import os
import sys
import json
import sqlite3
from pathlib import Path
from datetime import datetime

# Add the current directory to the path so we can import from app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models.schemas import (
    ExtractedBillData, SolarInput, SolarResult, ReportRequest, ConsumerType
)
from app.services.report_generator import report_generator
from app.db.database import save_report, get_db

# Database path
DB_PATH = Path("data/app.db")

def run_migration():
    """Run the database migration"""
    print("\n=== Running Database Migration ===")
    from migrate_db import migrate_database
    migrate_database()

def create_test_report():
    """Create a test report with extracted bill data"""
    print("\n=== Creating Test Report ===")
    
    # Create sample data
    extracted_bill = ExtractedBillData(
        consumer_name="Test Consumer",
        consumer_number="123456789",
        units_consumed=500.0,
        total_amount=4250.0,
        tariff_rate=8.5,
        city="Pune",
        state="Maharashtra",
        extraction_confidence=0.85
    )
    
    # Create solar input
    solar_input = SolarInput(
        annual_consumption_kwh=6000.0,
        tariff_rate=8.5,
        state="Maharashtra",
        consumer_type=ConsumerType.RESIDENTIAL,
        solar_offset=0.8
    )
    
    # Create sample solar result
    solar_result = SolarResult(
        recommended_capacity_kwp=5.0,
        minimum_capacity_kwp=4.0,
        maximum_capacity_kwp=6.0,
        annual_generation_kwh=7500.0,
        monthly_generation_kwh=[625.0] * 12,
        specific_yield=1500.0,
        capacity_utilization_factor=0.17,
        annual_savings_inr=63750.0,
        monthly_savings_inr=5312.5,
        total_investment_inr=250000.0,
        payback_years=3.92,
        roi_percentage=25.5,
        lcoe=3.5,
        npv_25yr=450000.0,
        irr_percentage=22.5,
        co2_reduction_tons_year=6.15,
        co2_reduction_lifetime=153.75,
        trees_equivalent=25,
        estimated_panels=15,
        required_area_sqm=30.0
    )
    
    # Create report request
    request = ReportRequest(
        estimation_result=solar_result,
        input_data=solar_input,
        extracted_bill_data=extracted_bill,
        customer_name="Test Customer",
        customer_email="test@example.com"
    )
    
    # Generate report
    response = report_generator.generate_report(request)
    print(f"Report generated: {response.report_id}")
    
    # Save report with extracted bill data
    try:
        save_report(
            response.report_id,
            response.pdf_url,
            response.share_url,
            request.estimation_result.model_dump(),
            request.input_data.model_dump(),
            request.extracted_bill_data.model_dump(),
            None  # No user
        )
        print("Report saved to database")
        return response.report_id
    except Exception as e:
        print(f"Error saving report: {e}")
        return None

def verify_report_storage(report_id):
    """Verify that the report was stored with extracted bill data"""
    print("\n=== Verifying Report Storage ===")
    
    if not report_id:
        print("No report ID provided, cannot verify")
        return False
    
    try:
        with get_db() as conn:
            cursor = conn.execute("SELECT * FROM reports WHERE report_id = ?", (report_id,))
            row = cursor.fetchone()
            
            if not row:
                print(f"No report found with ID: {report_id}")
                return False
            
            report = dict(row)
            print(f"Report found: {report['id']}")
            
            # Check if extracted_bill_data exists
            if "extracted_bill_data" not in report or not report["extracted_bill_data"]:
                print("No extracted bill data found in report")
                return False
            
            # Parse the JSON
            extracted_data = json.loads(report["extracted_bill_data"])
            print("Extracted bill data found:")
            print(json.dumps(extracted_data, indent=2))
            
            return True
    except Exception as e:
        print(f"Error verifying report: {e}")
        return False

def main():
    """Main function"""
    # Run migration
    run_migration()
    
    # Create test report
    report_id = create_test_report()
    
    # Verify report storage
    success = verify_report_storage(report_id)
    
    if success:
        print("\n=== SUCCESS: Report stored with extracted bill data ===")
    else:
        print("\n=== FAILED: Report storage verification failed ===")

if __name__ == "__main__":
    main()
