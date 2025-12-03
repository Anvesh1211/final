"""Report Generator"""
import uuid
from datetime import datetime
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from ..models.schemas import ReportRequest, ReportResponse

REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(exist_ok=True)


class ReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
    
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
        doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
        story = []
        r = req.estimation_result
        
        story.append(Paragraph("Solar Estimation Report", self.styles['Heading1']))
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y')}", self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        if req.customer_name:
            story.append(Paragraph(f"Customer: {req.customer_name}", self.styles['Normal']))
        
        # Add extracted bill data if available
        if req.extracted_bill_data and (req.extracted_bill_data.units_consumed or req.extracted_bill_data.total_amount):
            story.append(Spacer(1, 15))
            story.append(Paragraph("Bill Information", self.styles['Heading2']))
            
            bill_data = []
            ebd = req.extracted_bill_data
            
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
            
            if bill_data:
                table = Table(bill_data, colWidths=[3*inch, 2.5*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f0f8ff')),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ]))
                story.append(table)
        
        story.append(Spacer(1, 15))
        story.append(Paragraph("System Details", self.styles['Heading2']))
        
        data = [
            ["Recommended Capacity", f"{r.recommended_capacity_kwp} kWp"],
            ["Annual Generation", f"{r.annual_generation_kwh:,.0f} kWh"],
            ["Total Investment", f"₹{r.total_investment_inr:,.0f}"],
            ["Annual Savings", f"₹{r.annual_savings_inr:,.0f}"],
            ["Payback Period", f"{r.payback_years:.1f} years"],
            ["CO2 Reduction", f"{r.co2_reduction_tons_year:.1f} tons/year"],
        ]
        
        table = Table(data, colWidths=[3*inch, 2.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f5f5f5')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(table)
        
        doc.build(story)
    
    def get_report_path(self, filename: str):
        path = REPORTS_DIR / filename
        return path if path.exists() else None


report_generator = ReportGenerator()
