"""Enhanced Report Generator"""
import uuid
import os
import io
import math
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

# ReportLab imports
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, Flowable, KeepTogether
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.linecharts import HorizontalLineChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.legends import Legend

# Import schemas
from ..models.schemas import ReportRequest, ReportResponse

# Configure logging
logger = logging.getLogger(__name__)

# Constants
REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(exist_ok=True)

# Colors
BRAND_PRIMARY = colors.HexColor('#3498db')  # Blue
BRAND_SECONDARY = colors.HexColor('#2ecc71')  # Green
BRAND_ACCENT = colors.HexColor('#f39c12')  # Orange
BRAND_LIGHT = colors.HexColor('#ecf0f1')  # Light Gray
BRAND_DARK = colors.HexColor('#2c3e50')  # Dark Blue/Gray
BRAND_HIGHLIGHT = colors.HexColor('#e74c3c')  # Red

# Chart colors
CHART_COLORS = [
    colors.HexColor('#3498db'),  # Blue
    colors.HexColor('#2ecc71'),  # Green
    colors.HexColor('#f39c12'),  # Orange
    colors.HexColor('#9b59b6'),  # Purple
    colors.HexColor('#e74c3c'),  # Red
    colors.HexColor('#1abc9c'),  # Turquoise
    colors.HexColor('#34495e'),  # Dark Blue
    colors.HexColor('#f1c40f'),  # Yellow
]


class ReportGenerator:
    def __init__(self):
        # Get base styles
        self.styles = getSampleStyleSheet()
        
        # Create custom styles
        try:
            self.styles.add(ParagraphStyle(
                name='PowerSageTitle',
                parent=self.styles['Heading1'],
                fontSize=24,
                leading=28,
                alignment=TA_CENTER,
                textColor=BRAND_DARK,
                spaceAfter=12
            ))
        except KeyError:
            # Style might already exist, just update it
            self.styles['PowerSageTitle'] = ParagraphStyle(
                name='PowerSageTitle',
                parent=self.styles['Heading1'],
                fontSize=24,
                leading=28,
                alignment=TA_CENTER,
                textColor=BRAND_DARK,
                spaceAfter=12
            )
        
        try:
            self.styles.add(ParagraphStyle(
                name='PowerSageSubtitle',
                parent=self.styles['Heading2'],
                fontSize=16,
                leading=20,
                textColor=BRAND_PRIMARY,
                spaceAfter=10
            ))
        except KeyError:
            # Style might already exist, just update it
            self.styles['PowerSageSubtitle'] = ParagraphStyle(
                name='PowerSageSubtitle',
                parent=self.styles['Heading2'],
                fontSize=16,
                leading=20,
                textColor=BRAND_PRIMARY,
                spaceAfter=10
            )
        
        try:
            self.styles.add(ParagraphStyle(
                name='PowerSageSectionTitle',
                parent=self.styles['Heading2'],
                fontSize=14,
                leading=18,
                textColor=BRAND_DARK,
                spaceBefore=12,
                spaceAfter=6
            ))
        except KeyError:
            # Style might already exist, just update it
            self.styles['PowerSageSectionTitle'] = ParagraphStyle(
                name='PowerSageSectionTitle',
                parent=self.styles['Heading2'],
                fontSize=14,
                leading=18,
                textColor=BRAND_DARK,
                spaceBefore=12,
                spaceAfter=6
            )
        
        try:
            self.styles.add(ParagraphStyle(
                name='PowerSageNormal',
                parent=self.styles['Normal'],
                fontSize=10,
                leading=14,
                textColor=colors.black
            ))
        except KeyError:
            # Style might already exist, just update it
            self.styles['PowerSageNormal'] = ParagraphStyle(
                name='PowerSageNormal',
                parent=self.styles['Normal'],
                fontSize=10,
                leading=14,
                textColor=colors.black
            )
        
        try:
            self.styles.add(ParagraphStyle(
                name='PowerSageBold',
                parent=self.styles['Normal'],
                fontName='Helvetica-Bold',
                fontSize=10,
                leading=14,
                textColor=colors.black
            ))
        except KeyError:
            # Style might already exist, just update it
            self.styles['PowerSageBold'] = ParagraphStyle(
                name='PowerSageBold',
                parent=self.styles['Normal'],
                fontName='Helvetica-Bold',
                fontSize=10,
                leading=14,
                textColor=colors.black
            )
        
        try:
            self.styles.add(ParagraphStyle(
                name='PowerSageFooter',
                parent=self.styles['Normal'],
                fontSize=8,
                leading=10,
                alignment=TA_CENTER,
                textColor=colors.gray
            ))
        except KeyError:
            # Style might already exist, just update it
            self.styles['PowerSageFooter'] = ParagraphStyle(
                name='PowerSageFooter',
                parent=self.styles['Normal'],
                fontSize=8,
                leading=10,
                alignment=TA_CENTER,
                textColor=colors.gray
            )
    
    def generate_report(self, request: ReportRequest) -> ReportResponse:
        report_id = str(uuid.uuid4())[:8]
        filename = f"solar_report_{report_id}.pdf"
        filepath = REPORTS_DIR / filename
        
        self._build(filepath, request)
        
        return ReportResponse(
            report_id=report_id,
            pdf_url=f"/api/v1/report/download/{filename}",
            share_url=f"/report/{report_id}",
            created_at=datetime.now(),
        )
    
    def _build(self, path: Path, req: ReportRequest):
        # Import helper functions
        from .report_generator_helpers import (
            create_styled_table, create_monthly_chart, create_pie_chart, 
            create_line_chart, InfoBox, KeyValueTable, Gauge,
            BRAND_PRIMARY, BRAND_SECONDARY, BRAND_ACCENT, BRAND_LIGHT, BRAND_DARK
        )
        
        # Create document
        doc = SimpleDocTemplate(
            str(path), 
            pagesize=A4, 
            rightMargin=1.5*cm, 
            leftMargin=1.5*cm, 
            topMargin=2*cm, 
            bottomMargin=2*cm
        )
        
        # Initialize story
        story = []
        r = req.estimation_result
        
        # Cover page
        story.append(Paragraph("Solar Power Estimation Report", self.styles['PowerSageTitle']))
        story.append(Spacer(1, 0.5*cm))
        
        # Add logo if available
        try:
            logo_path = Path(__file__).parent.parent.parent / "static" / "logo.png"
            if logo_path.exists():
                img = Image(str(logo_path), width=2*inch, height=1*inch)
                img.hAlign = 'CENTER'
                story.append(img)
        except Exception as e:
            logger.warning(f"Could not add logo: {e}")
        
        story.append(Spacer(1, 1*cm))
        
        # Customer information
        if req.customer_name:
            story.append(Paragraph(f"Prepared for: {req.customer_name}", self.styles['PowerSageSubtitle']))
        
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y')}", self.styles['PowerSageNormal']))
        story.append(Spacer(1, 2*cm))
        
        # Executive summary
        summary_text = f"""This report provides a detailed analysis of a proposed solar power system 
        with a recommended capacity of {r.recommended_capacity_kwp} kWp. The system is expected to 
        generate approximately {r.annual_generation_kwh:,.0f} kWh of electricity annually, resulting 
        in estimated annual savings of ₹{r.annual_savings_inr:,.0f}.
        
        With a total investment of ₹{r.total_investment_inr:,.0f}, the system has an estimated 
        payback period of {r.payback_years:.1f} years and a return on investment of {r.roi_percentage:.1f}%.
        
        The proposed system will reduce CO2 emissions by approximately {r.co2_reduction_tons_year:.1f} 
        tons per year, equivalent to planting {r.trees_equivalent} trees."""
        
        summary_box = InfoBox(450, 180, "Executive Summary", summary_text, "info")
        story.append(summary_box)
        
        # Add page break after cover
        story.append(PageBreak())
        
        # Table of contents
        story.append(Paragraph("Table of Contents", self.styles['PowerSageSubtitle']))
        story.append(Spacer(1, 0.5*cm))
        
        toc_data = [
            ["1. Bill Analysis", "3"],
            ["2. System Specifications", "4"],
            ["3. Financial Analysis", "5"],
            ["4. Environmental Impact", "6"],
            ["5. Monthly Generation Forecast", "7"],
        ]
        
        toc_table = create_styled_table(toc_data, [5*inch, 1*inch], "minimal")
        story.append(toc_table)
        
        story.append(PageBreak())
        
        # 1. Bill Analysis
        story.append(Paragraph("1. Bill Analysis", self.styles['PowerSageSubtitle']))
        story.append(Spacer(1, 0.5*cm))
        
        # Add extracted bill data if available
        if req.extracted_bill_data and (req.extracted_bill_data.units_consumed or req.extracted_bill_data.total_amount):
            ebd = req.extracted_bill_data
            
            # Create header for bill information
            story.append(Paragraph("Electricity Bill Details", self.styles['PowerSageSectionTitle']))
            story.append(Spacer(1, 0.3*cm))
            
            # Prepare bill data
            bill_data = [["Parameter", "Value"]]
            
            if ebd.consumer_name:
                bill_data.append(["Consumer Name", ebd.consumer_name])
            if ebd.consumer_number:
                bill_data.append(["Consumer Number", ebd.consumer_number])
            if ebd.units_consumed:
                bill_data.append(["Units Consumed", f"{ebd.units_consumed} kWh"])
            if ebd.total_amount:
                bill_data.append(["Bill Amount", f"₹{ebd.total_amount:.2f}"])
            if ebd.tariff_rate:
                bill_data.append(["Tariff Rate", f"₹{ebd.tariff_rate:.2f}/kWh"])
            if ebd.city or ebd.state:
                location = []
                if ebd.city:
                    location.append(ebd.city)
                if ebd.state:
                    location.append(ebd.state)
                bill_data.append(["Location", ", ".join(location)])
            
            # Add extraction confidence
            if ebd.extraction_confidence:
                confidence = f"{ebd.extraction_confidence * 100:.1f}%"
                bill_data.append(["Extraction Confidence", confidence])
            
            # Create bill table with striped style
            if len(bill_data) > 1:
                bill_table = create_styled_table(bill_data, [2.5*inch, 3.5*inch], "striped")
                story.append(bill_table)
                
                # Add bill analysis
                story.append(Spacer(1, 0.5*cm))
                story.append(Paragraph("Bill Analysis", self.styles['PowerSageSectionTitle']))
                
                # Calculate annual consumption and cost
                annual_consumption = ebd.units_consumed * 12 if ebd.units_consumed else 0
                annual_cost = ebd.total_amount * 12 if ebd.total_amount else 0
                
                analysis_text = f"""Based on your current electricity bill, your estimated annual consumption 
                is {annual_consumption:,.0f} kWh, with an annual cost of approximately ₹{annual_cost:,.2f}. 
                With the proposed solar system, you can offset a significant portion of this consumption 
                and save up to ₹{r.annual_savings_inr:,.0f} per year."""
                
                story.append(Paragraph(analysis_text, self.styles['PowerSageNormal']))
                
                # Add consumption gauge
                if ebd.units_consumed and r.annual_generation_kwh and annual_consumption > 0:
                    story.append(Spacer(1, 0.5*cm))
                    offset_percentage = min(100, (r.annual_generation_kwh / annual_consumption) * 100)
                    story.append(Paragraph(f"Solar Offset: {offset_percentage:.1f}%", self.styles['PowerSageBold']))
                    story.append(Spacer(1, 0.2*cm))
                    gauge = Gauge(offset_percentage, 0, 100, 400, 100, "Percentage of consumption offset by solar", "%")
                    story.append(gauge)
        else:
            # No bill data available
            story.append(Paragraph("No electricity bill data was provided for analysis.", self.styles['PowerSageNormal']))
            story.append(Spacer(1, 0.3*cm))
            story.append(Paragraph("The solar system has been designed based on the provided consumption data.", self.styles['PowerSageNormal']))
        
        story.append(PageBreak())
        
        # 2. System Specifications
        story.append(Paragraph("2. System Specifications", self.styles['PowerSageSubtitle']))
        story.append(Spacer(1, 0.5*cm))
        
        # System capacity options
        story.append(Paragraph("Recommended System Size", self.styles['PowerSageSectionTitle']))
        story.append(Spacer(1, 0.3*cm))
        
        capacity_data = [
            ["System Size Option", "Capacity (kWp)"],
            ["Minimum Recommended", f"{r.minimum_capacity_kwp:.2f} kWp"],
            ["Optimal Recommended", f"{r.recommended_capacity_kwp:.2f} kWp"],
            ["Maximum Recommended", f"{r.maximum_capacity_kwp:.2f} kWp"],
        ]
        
        capacity_table = create_styled_table(capacity_data, [3*inch, 3*inch], "highlight")
        story.append(capacity_table)
        
        # System details
        story.append(Spacer(1, 0.5*cm))
        story.append(Paragraph("System Details", self.styles['PowerSageSectionTitle']))
        story.append(Spacer(1, 0.3*cm))
        
        details_data = [
            ["Parameter", "Value"],
            ["Recommended Capacity", f"{r.recommended_capacity_kwp:.2f} kWp"],
            ["Annual Generation", f"{r.annual_generation_kwh:,.0f} kWh"],
            ["Specific Yield", f"{r.specific_yield:.0f} kWh/kWp/year"],
            ["Capacity Utilization Factor", f"{r.capacity_utilization_factor:.2f}%"],
            ["Estimated Number of Panels", f"{r.estimated_panels} panels"],
            ["Required Roof Area", f"{r.required_area_sqm:.1f} m²"],
        ]
        
        details_table = create_styled_table(details_data, [3*inch, 3*inch], "default")
        story.append(details_table)
        
        # Add system visualization
        story.append(Spacer(1, 0.5*cm))
        story.append(Paragraph("System Visualization", self.styles['PowerSageSectionTitle']))
        story.append(Spacer(1, 0.3*cm))
        
        # Create a simple visualization of the panels
        panel_count = r.estimated_panels
        panel_rows = min(5, math.ceil(math.sqrt(panel_count)))
        panel_cols = math.ceil(panel_count / panel_rows)
        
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
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph(f"Representation of {panel_count} solar panels arranged in a {panel_rows}x{panel_cols} grid", self.styles['PowerSageNormal']))
        
        story.append(PageBreak())
        
        # 3. Financial Analysis
        story.append(Paragraph("3. Financial Analysis", self.styles['PowerSageSubtitle']))
        story.append(Spacer(1, 0.5*cm))
        
        # Financial summary
        story.append(Paragraph("Financial Summary", self.styles['PowerSageSectionTitle']))
        story.append(Spacer(1, 0.3*cm))
        
        financial_data = [
            ["Parameter", "Value"],
            ["Total Investment", f"₹{r.total_investment_inr:,.0f}"],
            ["Annual Savings", f"₹{r.annual_savings_inr:,.0f}"],
            ["Monthly Savings", f"₹{r.monthly_savings_inr:,.0f}"],
            ["Payback Period", f"{r.payback_years:.1f} years"],
            ["Return on Investment", f"{r.roi_percentage:.1f}%"],
            ["Levelized Cost of Energy (LCOE)", f"₹{r.lcoe:.2f}/kWh"],
            ["Net Present Value (25 years)", f"₹{r.npv_25yr:,.2f}"],
            ["Internal Rate of Return (IRR)", f"{r.irr_percentage:.1f}%"],
        ]
        
        financial_table = create_styled_table(financial_data, [3*inch, 3*inch], "default")
        story.append(financial_table)
        
        # Savings visualization
        story.append(Spacer(1, 0.5*cm))
        story.append(Paragraph("25-Year Savings Projection", self.styles['PowerSageSectionTitle']))
        story.append(Spacer(1, 0.3*cm))
        
        # Calculate cumulative savings over 25 years
        years = list(range(1, 26))
        annual_savings = r.annual_savings_inr
        cumulative_savings = [annual_savings * year for year in years]
        investment = r.total_investment_inr
        
        # Create line chart for savings vs. investment
        try:
            savings_chart = create_line_chart(
                [[investment] * 25, cumulative_savings],
                ["Investment", "Cumulative Savings"],
                [str(year) for year in years],
                500, 250, "Investment vs. Cumulative Savings (25 Years)"
            )
            story.append(savings_chart)
        except Exception as e:
            logger.warning(f"Could not create savings chart: {e}")
        
        # Add breakeven point annotation
        breakeven_year = math.ceil(r.payback_years)
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph(f"Breakeven Point: Year {breakeven_year}", self.styles['PowerSageBold']))
        
        story.append(PageBreak())
        
        # 4. Environmental Impact
        story.append(Paragraph("4. Environmental Impact", self.styles['PowerSageSubtitle']))
        story.append(Spacer(1, 0.5*cm))
        
        # Environmental benefits
        story.append(Paragraph("Environmental Benefits", self.styles['PowerSageSectionTitle']))
        story.append(Spacer(1, 0.3*cm))
        
        env_data = [
            ["Parameter", "Value"],
            ["Annual CO₂ Reduction", f"{r.co2_reduction_tons_year:.1f} tons/year"],
            ["Lifetime CO₂ Reduction (25 years)", f"{r.co2_reduction_lifetime:.1f} tons"],
            ["Equivalent Trees Planted", f"{r.trees_equivalent} trees"],
        ]
        
        env_table = create_styled_table(env_data, [3*inch, 3*inch], "default")
        story.append(env_table)
        
        # Environmental impact visualization
        story.append(Spacer(1, 0.5*cm))
        story.append(Paragraph("Carbon Offset Equivalents", self.styles['PowerSageSectionTitle']))
        story.append(Spacer(1, 0.3*cm))
        
        # Create pie chart for carbon offset equivalents
        try:
            carbon_data = [r.trees_equivalent, r.co2_reduction_tons_year * 5, r.co2_reduction_tons_year * 0.5]
            carbon_labels = ["Trees Planted", "Car Miles Avoided", "Flights Avoided"]
            
            carbon_chart = create_pie_chart(carbon_data, carbon_labels, 400, 250, "Annual Environmental Impact")
            story.append(carbon_chart)
        except Exception as e:
            logger.warning(f"Could not create carbon chart: {e}")
        
        story.append(PageBreak())
        
        # 5. Monthly Generation Forecast
        story.append(Paragraph("5. Monthly Generation Forecast", self.styles['PowerSageSubtitle']))
        story.append(Spacer(1, 0.5*cm))
        
        # Monthly generation table
        story.append(Paragraph("Monthly Generation", self.styles['PowerSageSectionTitle']))
        story.append(Spacer(1, 0.3*cm))
        
        months = ["January", "February", "March", "April", "May", "June", 
                 "July", "August", "September", "October", "November", "December"]
        
        monthly_data = [["Month", "Generation (kWh)", "Savings (₹)"]]
        for i, month in enumerate(months):
            generation = r.monthly_generation_kwh[i]
            # Avoid division by zero
            if r.annual_generation_kwh > 0:
                savings = generation * (r.annual_savings_inr / r.annual_generation_kwh)
            else:
                savings = 0
            monthly_data.append([month, f"{generation:.2f}", f"₹{savings:.2f}"])
        
        monthly_table = create_styled_table(monthly_data, [2*inch, 2*inch, 2*inch], "striped")
        story.append(monthly_table)
        
        # Monthly generation chart
        story.append(Spacer(1, 0.5*cm))
        story.append(Paragraph("Monthly Generation Chart", self.styles['PowerSageSectionTitle']))
        story.append(Spacer(1, 0.3*cm))
        
        try:
            monthly_chart = create_monthly_chart(r.monthly_generation_kwh, 500, 250, "Monthly Solar Generation (kWh)")
            story.append(monthly_chart)
        except Exception as e:
            logger.warning(f"Could not create monthly chart: {e}")
        
        # Add footer with page numbers
        def add_page_number(canvas, doc):
            canvas.saveState()
            canvas.setFont('Helvetica', 9)
            canvas.drawCentredString(doc.pagesize[0]/2, 0.75*cm, f"Page {canvas.getPageNumber()} of {doc.page}")
            canvas.restoreState()
        
        # Build the document
        doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    
    def get_report_path(self, filename: str):
        path = REPORTS_DIR / filename
        return path if path.exists() else None


report_generator = ReportGenerator()
