"""
Test a simplified version of the report generator
"""
import sys
import logging
from pathlib import Path
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def generate_simple_report():
    """Generate a simple report to test the PDF generation"""
    logger.info("Generating simple report...")
    
    # Create report directory if it doesn't exist
    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)
    
    # Create report file
    report_path = report_dir / "simple_report.pdf"
    
    # Create document
    doc = SimpleDocTemplate(
        str(report_path),
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Create story
    story = []
    
    # Add title
    story.append(Paragraph("Simple Report", styles['Heading1']))
    story.append(Spacer(1, 0.5*cm))
    
    # Add content
    story.append(Paragraph("This is a simple report to test the PDF generation.", styles['Normal']))
    story.append(Spacer(1, 0.5*cm))
    
    # Add table
    data = [
        ["Parameter", "Value"],
        ["Capacity", "5.0 kWp"],
        ["Generation", "7,500 kWh"],
        ["Investment", "₹250,000"],
        ["Savings", "₹63,750"],
        ["Payback", "3.9 years"],
    ]
    
    table = Table(data, colWidths=[3*inch, 3*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.blue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
    ]))
    
    story.append(table)
    
    # Build document
    try:
        doc.build(story)
        logger.info(f"Report generated: {report_path}")
        return True
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        return False

if __name__ == "__main__":
    success = generate_simple_report()
    sys.exit(0 if success else 1)
