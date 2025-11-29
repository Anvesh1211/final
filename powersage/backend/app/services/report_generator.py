"""
PDF Report Generator Service
Generates professional solar estimation reports using ReportLab
"""
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional
import logging
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

from ..models.schemas import (
    SolarEstimationResult,
    SolarEstimationInput,
    ExtractedBillData,
    ReportRequest,
    ReportResponse
)

logger = logging.getLogger(__name__)


class ReportGenerator:
    """
    Service for generating professional PDF reports using ReportLab
    """
    
    # Color scheme
    PRIMARY_COLOR = colors.HexColor('#22c55e')  # Green
    SECONDARY_COLOR = colors.HexColor('#1e293b')  # Dark
    ACCENT_COLOR = colors.HexColor('#f59e0b')  # Amber
    TEXT_COLOR = colors.HexColor('#334155')
    LIGHT_BG = colors.HexColor('#f8fafc')
    
    def __init__(self, output_dir: str = None):
        """
        Initialize report generator
        
        Args:
            output_dir: Directory for generated PDFs
        """
        self.output_dir = output_dir or Path("reports")
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
        
        # Setup styles
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=self.SECONDARY_COLOR,
            spaceAfter=20,
            alignment=TA_CENTER
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=self.PRIMARY_COLOR,
            spaceBefore=20,
            spaceAfter=10
        ))
        
        self.styles.add(ParagraphStyle(
            name='MetricValue',
            parent=self.styles['Normal'],
            fontSize=20,
            textColor=self.PRIMARY_COLOR,
            alignment=TA_CENTER
        ))
        
        self.styles.add(ParagraphStyle(
            name='MetricLabel',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=self.TEXT_COLOR,
            alignment=TA_CENTER
        ))
        
        self.styles.add(ParagraphStyle(
            name='Disclaimer',
            parent=self.styles['Normal'],
            fontSize=8,
            textColor=colors.gray,
            spaceBefore=10
        ))
    
    def _format_currency(self, num: float) -> str:
        """Format number as Indian currency"""
        if num >= 10000000:
            return f"₹{num/10000000:.2f} Cr"
        if num >= 100000:
            return f"₹{num/100000:.2f} L"
        if num >= 1000:
            return f"₹{num/1000:.1f}K"
        return f"₹{num:.0f}"
    
    def _format_number(self, num: float, decimals: int = 0) -> str:
        """Format large numbers"""
        if num >= 100000:
            return f"{num/100000:.1f}L"
        if num >= 1000:
            return f"{num/1000:.1f}K"
        return f"{num:.{decimals}f}"
    
    def _create_header(self, report_id: str) -> list:
        """Create report header elements"""
        elements = []
        
        # Title
        elements.append(Paragraph(
            "☀️ ImReady Solar Feasibility Report",
            self.styles['CustomTitle']
        ))
        
        # Subtitle
        elements.append(Paragraph(
            f"Report ID: {report_id} | Generated: {datetime.now().strftime('%B %d, %Y')}",
            ParagraphStyle(
                name='Subtitle',
                parent=self.styles['Normal'],
                fontSize=10,
                textColor=colors.gray,
                alignment=TA_CENTER
            )
        ))
        
        elements.append(Spacer(1, 20))
        elements.append(HRFlowable(
            width="100%",
            thickness=2,
            color=self.PRIMARY_COLOR,
            spaceBefore=5,
            spaceAfter=20
        ))
        
        return elements
    
    def _create_key_metrics(self, result: SolarEstimationResult) -> list:
        """Create key metrics section"""
        elements = []
        
        elements.append(Paragraph("Key Highlights", self.styles['SectionHeader']))
        
        # Create metrics table
        metrics_data = [
            [
                Paragraph(f"<b>{result.recommended_capacity_kwp:.1f}</b><br/><font size=8>kWp</font>", 
                         ParagraphStyle(name='m1', alignment=TA_CENTER, fontSize=18, textColor=self.PRIMARY_COLOR)),
                Paragraph(f"<b>{self._format_number(result.annual_generation_kwh)}</b><br/><font size=8>kWh/year</font>",
                         ParagraphStyle(name='m2', alignment=TA_CENTER, fontSize=18, textColor=colors.HexColor('#3b82f6'))),
                Paragraph(f"<b>{self._format_currency(result.annual_savings_inr)}</b><br/><font size=8>Savings/year</font>",
                         ParagraphStyle(name='m3', alignment=TA_CENTER, fontSize=18, textColor=colors.HexColor('#10b981'))),
                Paragraph(f"<b>{result.co2_reduction_tons_year:.1f}</b><br/><font size=8>Tons CO₂/year</font>",
                         ParagraphStyle(name='m4', alignment=TA_CENTER, fontSize=18, textColor=colors.HexColor('#14b8a6'))),
            ],
            [
                Paragraph("Solar Capacity", self.styles['MetricLabel']),
                Paragraph("Annual Generation", self.styles['MetricLabel']),
                Paragraph("Cost Savings", self.styles['MetricLabel']),
                Paragraph("CO₂ Reduction", self.styles['MetricLabel']),
            ]
        ]
        
        metrics_table = Table(metrics_data, colWidths=[120, 120, 120, 120])
        metrics_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BACKGROUND', (0, 0), (-1, 0), self.LIGHT_BG),
            ('TOPPADDING', (0, 0), (-1, 0), 15),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 15),
            ('BOX', (0, 0), (-1, -1), 1, self.PRIMARY_COLOR),
        ]))
        
        elements.append(metrics_table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _create_system_sizing(self, result: SolarEstimationResult) -> list:
        """Create system sizing section"""
        elements = []
        
        elements.append(Paragraph("System Sizing", self.styles['SectionHeader']))
        
        data = [
            ["Parameter", "Value"],
            ["Recommended Capacity", f"{result.recommended_capacity_kwp:.1f} kWp"],
            ["Minimum Viable Capacity", f"{result.minimum_capacity_kwp:.1f} kWp"],
            ["Maximum Capacity", f"{result.maximum_capacity_kwp:.1f} kWp"],
            ["Estimated Panels", f"{result.estimated_panels} panels"],
            ["Required Roof Area", f"{result.required_area_sqm:.0f} sq.m"],
        ]
        
        table = Table(data, colWidths=[250, 200])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), self.PRIMARY_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.LIGHT_BG]),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 15))
        
        return elements
    
    def _create_energy_section(self, result: SolarEstimationResult) -> list:
        """Create energy generation section"""
        elements = []
        
        elements.append(Paragraph("Energy Generation", self.styles['SectionHeader']))
        
        data = [
            ["Parameter", "Value"],
            ["Annual Generation", f"{result.annual_generation_kwh:,.0f} kWh"],
            ["Specific Yield", f"{result.specific_yield:.0f} kWh/kWp/year"],
            ["Capacity Utilization Factor", f"{result.capacity_utilization_factor:.1f}%"],
        ]
        
        table = Table(data, colWidths=[250, 200])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.LIGHT_BG]),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 15))
        
        return elements
    
    def _create_financial_section(self, result: SolarEstimationResult) -> list:
        """Create financial analysis section"""
        elements = []
        
        elements.append(Paragraph("Financial Analysis", self.styles['SectionHeader']))
        
        data = [
            ["Parameter", "Value"],
            ["Total Investment", self._format_currency(result.total_investment_inr)],
            ["Annual Savings (Year 1)", self._format_currency(result.annual_savings_inr)],
            ["Monthly Savings", self._format_currency(result.monthly_savings_inr)],
            ["Simple Payback Period", f"{result.payback_years:.1f} years"],
            ["Return on Investment", f"{result.roi_percentage:.0f}%"],
            ["Net Present Value (25 yrs)", self._format_currency(result.npv_25yr)],
            ["Internal Rate of Return", f"{result.irr_percentage:.1f}%"],
            ["Levelized Cost of Energy", f"₹{result.lcoe:.2f}/kWh"],
        ]
        
        table = Table(data, colWidths=[250, 200])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10b981')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.LIGHT_BG]),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 15))
        
        return elements
    
    def _create_environmental_section(self, result: SolarEstimationResult) -> list:
        """Create environmental impact section"""
        elements = []
        
        elements.append(Paragraph("Environmental Impact", self.styles['SectionHeader']))
        
        data = [
            ["Parameter", "Value"],
            ["Annual CO₂ Reduction", f"{result.co2_reduction_tons_year:.1f} tons"],
            ["Lifetime CO₂ Reduction", f"{result.co2_reduction_lifetime:.0f} tons"],
            ["Equivalent Trees Planted", f"{result.trees_equivalent:,} trees"],
        ]
        
        table = Table(data, colWidths=[250, 200])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#14b8a6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.LIGHT_BG]),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 15))
        
        return elements
    
    def _create_assumptions(self) -> list:
        """Create assumptions section"""
        elements = []
        
        elements.append(Paragraph("Key Assumptions", self.styles['SectionHeader']))
        
        assumptions_text = """
        • Solar panel efficiency: 21% (Tier-1 bifacial modules)<br/>
        • System losses: 14% (inverter, wiring, soiling, shading)<br/>
        • Annual degradation rate: 0.5%<br/>
        • System lifetime: 25 years<br/>
        • Grid emission factor: 0.82 kg CO₂/kWh<br/>
        • Annual tariff escalation: 5%<br/>
        • Discount rate for NPV: 8%
        """
        
        elements.append(Paragraph(assumptions_text, self.styles['Normal']))
        elements.append(Spacer(1, 15))
        
        return elements
    
    def _create_disclaimer(self) -> list:
        """Create disclaimer section"""
        elements = []
        
        disclaimer_text = """
        <b>Disclaimer:</b> This report provides preliminary estimates based on the information provided. 
        Actual results may vary based on site conditions, shading analysis, equipment selection, 
        local regulations, weather variations, and changes in electricity tariffs. 
        A detailed site survey and engineering assessment is recommended before final investment decisions.
        """
        
        elements.append(Paragraph(disclaimer_text, self.styles['Disclaimer']))
        
        return elements
    
    def _create_footer(self) -> list:
        """Create footer section"""
        elements = []
        
        elements.append(Spacer(1, 30))
        elements.append(HRFlowable(
            width="100%",
            thickness=1,
            color=colors.lightgrey,
            spaceBefore=10,
            spaceAfter=10
        ))
        
        footer_text = f"""
        <font size=8 color="gray">
        Generated by ImReady - AI-Powered Solar Estimation Tool<br/>
        © {datetime.now().year} ImReady Solar Solutions. All rights reserved.
        </font>
        """
        
        elements.append(Paragraph(footer_text, ParagraphStyle(
            name='Footer',
            alignment=TA_CENTER,
            fontSize=8,
            textColor=colors.gray
        )))
        
        return elements
    
    def generate_report(self, request: ReportRequest) -> ReportResponse:
        """
        Generate PDF report from estimation results
        
        Args:
            request: Report request with estimation data
            
        Returns:
            ReportResponse with file paths
        """
        try:
            # Generate unique report ID
            report_id = str(uuid.uuid4())[:8].upper()
            
            # Create PDF filename and path
            pdf_filename = f"solar_report_{report_id}.pdf"
            pdf_path = Path(self.output_dir) / pdf_filename
            
            # Create PDF document
            doc = SimpleDocTemplate(
                str(pdf_path),
                pagesize=A4,
                rightMargin=50,
                leftMargin=50,
                topMargin=50,
                bottomMargin=50
            )
            
            # Build document elements
            elements = []
            
            # Header
            elements.extend(self._create_header(report_id))
            
            # Customer info if available
            if request.customer_name:
                elements.append(Paragraph(
                    f"<b>Prepared for:</b> {request.customer_name}",
                    self.styles['Normal']
                ))
                elements.append(Spacer(1, 10))
            
            # Key metrics
            elements.extend(self._create_key_metrics(request.estimation_result))
            
            # System sizing
            elements.extend(self._create_system_sizing(request.estimation_result))
            
            # Energy generation
            elements.extend(self._create_energy_section(request.estimation_result))
            
            # Financial analysis
            elements.extend(self._create_financial_section(request.estimation_result))
            
            # Environmental impact
            elements.extend(self._create_environmental_section(request.estimation_result))
            
            # Assumptions
            if request.include_assumptions:
                elements.extend(self._create_assumptions())
            
            # Disclaimer
            if request.include_disclaimers:
                elements.extend(self._create_disclaimer())
            
            # Footer
            elements.extend(self._create_footer())
            
            # Build PDF
            doc.build(elements)
            
            logger.info(f"Generated report: {pdf_path}")
            
            # Generate URLs
            share_url = f"/reports/{report_id}"
            pdf_url = f"/api/v1/report/download/{pdf_filename}"
            
            return ReportResponse(
                report_id=report_id,
                pdf_url=pdf_url,
                share_url=share_url,
                created_at=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            raise
    
    def get_report_path(self, filename: str) -> Optional[Path]:
        """
        Get full path to a report file
        
        Args:
            filename: Report filename
            
        Returns:
            Path to report file or None if not found
        """
        path = Path(self.output_dir) / filename
        return path if path.exists() else None


# Singleton instance
report_generator = ReportGenerator()
