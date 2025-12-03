"""
Test a simplified version of the enhanced report generator
"""
import sys
import logging
import math
from pathlib import Path
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.graphics.shapes import Drawing, Rect

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Colors
BRAND_PRIMARY = colors.HexColor('#3498db')  # Blue
BRAND_SECONDARY = colors.HexColor('#2ecc71')  # Green
BRAND_ACCENT = colors.HexColor('#f39c12')  # Orange
BRAND_LIGHT = colors.HexColor('#ecf0f1')  # Light Gray
BRAND_DARK = colors.HexColor('#2c3e50')  # Dark Blue/Gray

def create_styled_table(data, colWidths=None, style="default"):
    """Create a styled table"""
    if not colWidths:
        colWidths = [2.5*inch] * len(data[0])
    
    table = Table(data, colWidths=colWidths)
    
    if style == "striped":
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), BRAND_PRIMARY),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BRAND_LIGHT]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ]))
    else:  # default
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), BRAND_PRIMARY),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), BRAND_LIGHT),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ]))
    
    return table

def generate_enhanced_report():
    """Generate an enhanced report to test the PDF generation"""
    logger.info("Generating enhanced report...")
    
    # Create report directory if it doesn't exist
    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)
    
    # Create report file
    report_path = report_dir / "enhanced_report.pdf"
    
    # Create document
    doc = SimpleDocTemplate(
        str(report_path),
        pagesize=A4,
        rightMargin=1.5*cm,
        leftMargin=1.5*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Create custom styles
    title_style = ParagraphStyle(
        name='PowerSageTitle',
        parent=styles['Heading1'],
        fontSize=24,
        leading=28,
        alignment=TA_CENTER,
        textColor=BRAND_DARK,
        spaceAfter=12
    )
    
    subtitle_style = ParagraphStyle(
        name='PowerSageSubtitle',
        parent=styles['Heading2'],
        fontSize=16,
        leading=20,
        textColor=BRAND_PRIMARY,
        spaceAfter=10
    )
    
    section_style = ParagraphStyle(
        name='PowerSageSectionTitle',
        parent=styles['Heading2'],
        fontSize=14,
        leading=18,
        textColor=BRAND_DARK,
        spaceBefore=12,
        spaceAfter=6
    )
    
    normal_style = ParagraphStyle(
        name='PowerSageNormal',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.black
    )
    
    # Create story
    story = []
    
    # Cover page
    story.append(Paragraph("Solar Power Estimation Report", title_style))
    story.append(Spacer(1, 0.5*cm))
    
    # Add logo if available
    try:
        logo_path = Path("static") / "logo.png"
        if logo_path.exists():
            from reportlab.platypus import Image
            img = Image(str(logo_path), width=2*inch, height=1*inch)
            img.hAlign = 'CENTER'
            story.append(img)
    except Exception as e:
        logger.warning(f"Could not add logo: {e}")
    
    story.append(Spacer(1, 1*cm))
    
    # Customer information
    story.append(Paragraph("Prepared for: Test Customer", subtitle_style))
    story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y')}", normal_style))
    story.append(Spacer(1, 0.5*cm))
    
    # System details
    story.append(Paragraph("System Details", section_style))
    story.append(Spacer(1, 0.3*cm))
    
    details_data = [
        ["Parameter", "Value"],
        ["Recommended Capacity", "5.0 kWp"],
        ["Annual Generation", "7,500 kWh"],
        ["Total Investment", "₹250,000"],
        ["Annual Savings", "₹63,750"],
        ["Payback Period", "3.9 years"],
        ["CO2 Reduction", "6.15 tons/year"],
    ]
    
    details_table = create_styled_table(details_data, [3*inch, 3*inch])
    story.append(details_table)
    
    # Add page break
    story.append(PageBreak())
    
    # Bill information
    story.append(Paragraph("Bill Information", subtitle_style))
    story.append(Spacer(1, 0.3*cm))
    
    bill_data = [
        ["Parameter", "Value"],
        ["Consumer Name", "Test Customer"],
        ["Consumer Number", "123456789"],
        ["Units Consumed", "850 kWh"],
        ["Bill Amount", "₹7,225.00"],
        ["Tariff Rate", "₹8.50/kWh"],
        ["Location", "Mumbai, Maharashtra"],
    ]
    
    bill_table = create_styled_table(bill_data, [3*inch, 3*inch], "striped")
    story.append(bill_table)
    
    # Add system visualization
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("System Visualization", section_style))
    story.append(Spacer(1, 0.3*cm))
    
    # Create a simple visualization of the panels
    panel_count = 10
    panel_rows = 3
    panel_cols = 4
    
    # Create a drawing for the panels
    panel_width, panel_height = 30, 50
    margin = 5
    drawing_width = panel_cols * (panel_width + margin) + margin
    drawing_height = panel_rows * (panel_height + margin) + margin
    
    drawing = Drawing(drawing_width, drawing_height)
    
    # Draw panels
    panel_count_drawn = 0
    for row in range(panel_rows):
        for col in range(panel_cols):
            if panel_count_drawn < panel_count:
                x = margin + col * (panel_width + margin)
                y = margin + row * (panel_height + margin)
                panel = Rect(x, y, panel_width, panel_height, fillColor=BRAND_PRIMARY, strokeColor=BRAND_DARK)
                drawing.add(panel)
                panel_count_drawn += 1
    
    # Add the drawing to the story
    story.append(drawing)
    
    # Build document
    try:
        doc.build(story)
        logger.info(f"Report generated: {report_path}")
        return True
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        return False

if __name__ == "__main__":
    success = generate_enhanced_report()
    sys.exit(0 if success else 1)
