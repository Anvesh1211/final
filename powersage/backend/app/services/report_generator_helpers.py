"""
Helper functions for the enhanced report generator
"""
import io
import math
from typing import List, Dict, Any, Optional, Tuple
from reportlab.lib import colors
from reportlab.lib.units import inch, cm
from reportlab.platypus import Table, TableStyle, Image, Paragraph, Flowable
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.linecharts import HorizontalLineChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.legends import Legend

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

def create_styled_table(data: List[List[Any]], 
                       colWidths: Optional[List[float]] = None,
                       style: str = "default") -> Table:
    """
    Create a styled table with the given data
    
    Args:
        data: Table data as a list of rows
        colWidths: Optional list of column widths
        style: Table style ("default", "striped", "highlight", "minimal")
        
    Returns:
        A styled Table object
    """
    # Set default column widths if not provided
    if not colWidths:
        colWidths = [2.5*inch] * len(data[0])
    
    # Create the table
    table = Table(data, colWidths=colWidths)
    
    # Apply the selected style
    if style == "striped":
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), BRAND_PRIMARY),  # Header row
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),  # Content rows
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BRAND_LIGHT]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ]))
    elif style == "highlight":
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), BRAND_DARK),  # Header row
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),  # Content rows
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
            # Highlight specific cells
            ('BACKGROUND', (1, 1), (1, 1), BRAND_SECONDARY),
            ('BACKGROUND', (1, 3), (1, 3), BRAND_ACCENT),
            ('TEXTCOLOR', (1, 1), (1, 1), colors.white),
            ('TEXTCOLOR', (1, 3), (1, 3), colors.white),
            ('FONTNAME', (1, 1), (1, 1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 3), (1, 3), 'Helvetica-Bold'),
        ]))
    elif style == "minimal":
        table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('LINEBELOW', (0, 0), (-1, 0), 1, BRAND_PRIMARY),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('LINEBELOW', (0, 1), (-1, -2), 0.5, colors.lightgrey),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ]))
    else:  # default
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), BRAND_PRIMARY),  # Header row
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), BRAND_LIGHT),  # Content rows
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ]))
    
    return table

def create_monthly_chart(data: List[float], 
                        width: float = 500, 
                        height: float = 250, 
                        title: str = "Monthly Generation") -> Drawing:
    """
    Create a bar chart for monthly data
    
    Args:
        data: List of 12 monthly values
        width: Chart width in points
        height: Chart height in points
        title: Chart title
        
    Returns:
        A Drawing object containing the chart
    """
    # Create drawing
    drawing = Drawing(width, height)
    
    # Create chart
    chart = VerticalBarChart()
    chart.x = 40
    chart.y = 50
    chart.width = width - 80
    chart.height = height - 100
    
    # Add data
    chart.data = [data]
    
    # Set axis labels
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    chart.categoryAxis.categoryNames = months
    chart.categoryAxis.labels.angle = 0
    chart.categoryAxis.labels.fontSize = 8
    
    # Format y-axis
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = max(data) * 1.1
    chart.valueAxis.labelTextFormat = '%0.0f'
    chart.valueAxis.labels.fontSize = 8
    
    # Set colors and styles
    chart.bars[0].fillColor = BRAND_PRIMARY
    chart.bars[0].strokeColor = BRAND_DARK
    chart.bars[0].strokeWidth = 0.5
    
    # Add title
    title_label = String(width/2, height-20, title)
    title_label.fontSize = 14
    title_label.fontName = 'Helvetica-Bold'
    title_label.textAnchor = 'middle'
    drawing.add(title_label)
    
    # Add chart to drawing
    drawing.add(chart)
    
    return drawing

def create_pie_chart(data: List[float], 
                    labels: List[str], 
                    width: float = 300, 
                    height: float = 300, 
                    title: str = "Distribution") -> Drawing:
    """
    Create a pie chart
    
    Args:
        data: List of values
        labels: List of labels
        width: Chart width in points
        height: Chart height in points
        title: Chart title
        
    Returns:
        A Drawing object containing the chart
    """
    # Create drawing
    drawing = Drawing(width, height)
    
    # Create chart
    chart = Pie()
    chart.x = width/2
    chart.y = height/2 - 20
    chart.width = min(width, height) - 100
    chart.height = min(width, height) - 100
    chart.data = data
    chart.labels = labels
    chart.slices.strokeWidth = 0.5
    chart.slices.strokeColor = colors.white
    
    # Set colors
    for i in range(len(data)):
        chart.slices[i].fillColor = CHART_COLORS[i % len(CHART_COLORS)]
    
    # Add legend
    legend = Legend()
    legend.alignment = 'right'
    legend.x = width - 10
    legend.y = height/2 - 20
    legend.colorNamePairs = [(CHART_COLORS[i % len(CHART_COLORS)], labels[i]) for i in range(len(labels))]
    legend.fontName = 'Helvetica'
    legend.fontSize = 8
    legend.dxTextSpace = 5
    legend.dy = 10
    legend.dx = 10
    legend.deltay = 10
    legend.columnMaximum = 10
    
    # Add title
    title_label = String(width/2, height-20, title)
    title_label.fontSize = 14
    title_label.fontName = 'Helvetica-Bold'
    title_label.textAnchor = 'middle'
    
    # Add elements to drawing
    drawing.add(chart)
    drawing.add(legend)
    drawing.add(title_label)
    
    return drawing

def create_line_chart(data: List[List[float]], 
                     labels: List[str], 
                     x_labels: List[str],
                     width: float = 500, 
                     height: float = 300, 
                     title: str = "Comparison") -> Drawing:
    """
    Create a line chart
    
    Args:
        data: List of data series
        labels: List of series labels
        x_labels: List of x-axis labels
        width: Chart width in points
        height: Chart height in points
        title: Chart title
        
    Returns:
        A Drawing object containing the chart
    """
    # Create drawing
    drawing = Drawing(width, height)
    
    # Create chart
    chart = HorizontalLineChart()
    chart.x = 50
    chart.y = 50
    chart.width = width - 100
    chart.height = height - 100
    chart.data = data
    
    # Set axis labels
    chart.categoryAxis.categoryNames = x_labels
    chart.categoryAxis.labels.fontSize = 8
    chart.categoryAxis.labels.angle = 0
    
    # Format y-axis
    chart.valueAxis.valueMin = 0
    max_value = max([max(series) for series in data])
    chart.valueAxis.valueMax = max_value * 1.1
    chart.valueAxis.labelTextFormat = '%0.0f'
    chart.valueAxis.labels.fontSize = 8
    
    # Set colors and styles
    for i in range(len(data)):
        chart.lines[i].strokeColor = CHART_COLORS[i % len(CHART_COLORS)]
        chart.lines[i].strokeWidth = 2
        chart.lines[i].symbol = None
    
    # Add legend
    legend = Legend()
    legend.alignment = 'right'
    legend.x = width - 10
    legend.y = height - 50
    legend.colorNamePairs = [(CHART_COLORS[i % len(CHART_COLORS)], labels[i]) for i in range(len(labels))]
    legend.fontName = 'Helvetica'
    legend.fontSize = 8
    legend.dxTextSpace = 5
    legend.dy = 10
    legend.dx = 10
    legend.deltay = 10
    legend.columnMaximum = 10
    
    # Add title
    title_label = String(width/2, height-20, title)
    title_label.fontSize = 14
    title_label.fontName = 'Helvetica-Bold'
    title_label.textAnchor = 'middle'
    
    # Add elements to drawing
    drawing.add(chart)
    drawing.add(legend)
    drawing.add(title_label)
    
    return drawing

class InfoBox(Flowable):
    """
    A custom flowable for creating info boxes
    """
    def __init__(self, width, height, title, content, style="info"):
        Flowable.__init__(self)
        self.width = width
        self.height = height
        self.title = title
        self.content = content
        self.style = style
        
    def draw(self):
        # Set colors based on style
        if self.style == "warning":
            bg_color = colors.HexColor('#fff3cd')  # Light yellow
            border_color = colors.HexColor('#ffeeba')  # Darker yellow
            title_color = colors.HexColor('#856404')  # Brown
        elif self.style == "danger":
            bg_color = colors.HexColor('#f8d7da')  # Light red
            border_color = colors.HexColor('#f5c6cb')  # Darker red
            title_color = colors.HexColor('#721c24')  # Dark red
        elif self.style == "success":
            bg_color = colors.HexColor('#d4edda')  # Light green
            border_color = colors.HexColor('#c3e6cb')  # Darker green
            title_color = colors.HexColor('#155724')  # Dark green
        else:  # info
            bg_color = colors.HexColor('#d1ecf1')  # Light blue
            border_color = colors.HexColor('#bee5eb')  # Darker blue
            title_color = colors.HexColor('#0c5460')  # Dark blue
        
        # Draw background and border
        self.canv.setFillColor(bg_color)
        self.canv.setStrokeColor(border_color)
        self.canv.roundRect(0, 0, self.width, self.height, 5, fill=1, stroke=1)
        
        # Draw title
        self.canv.setFillColor(title_color)
        self.canv.setFont("Helvetica-Bold", 12)
        self.canv.drawString(10, self.height - 20, self.title)
        
        # Draw content
        self.canv.setFillColor(colors.black)
        self.canv.setFont("Helvetica", 10)
        text_obj = self.canv.beginText(10, self.height - 40)
        for line in self.content.split('\n'):
            text_obj.textLine(line)
        self.canv.drawText(text_obj)

class KeyValueTable(Flowable):
    """
    A custom flowable for creating key-value tables with styled keys
    """
    def __init__(self, data, width, key_color=BRAND_PRIMARY):
        Flowable.__init__(self)
        self.data = data  # List of (key, value) tuples
        self.width = width
        self.key_color = key_color
        self.line_height = 20
        self.height = len(data) * self.line_height
        
    def draw(self):
        # Draw each key-value pair
        y = self.height
        for key, value in self.data:
            y -= self.line_height
            
            # Draw key
            self.canv.setFillColor(self.key_color)
            self.canv.setFont("Helvetica-Bold", 10)
            self.canv.drawString(0, y, key)
            
            # Draw value
            self.canv.setFillColor(colors.black)
            self.canv.setFont("Helvetica", 10)
            self.canv.drawString(self.width / 2, y, str(value))
            
            # Draw separator line
            self.canv.setStrokeColor(colors.lightgrey)
            self.canv.line(0, y - 5, self.width, y - 5)

class Gauge(Flowable):
    """
    A custom flowable for creating gauge charts
    """
    def __init__(self, value, min_value, max_value, width, height, title="", unit=""):
        Flowable.__init__(self)
        self.value = value
        self.min_value = min_value
        self.max_value = max_value
        self.width = width
        self.height = height
        self.title = title
        self.unit = unit
        
    def draw(self):
        # Calculate percentage
        range_value = self.max_value - self.min_value
        if range_value <= 0:
            percentage = 0
        else:
            percentage = min(1.0, max(0.0, (self.value - self.min_value) / range_value))
        
        # Draw background arc
        center_x = self.width / 2
        center_y = self.height / 2
        radius = min(center_x, center_y) - 10
        
        # Draw background arc
        self.canv.setFillColor(colors.lightgrey)
        self.canv.setStrokeColor(colors.grey)
        self.canv.arc(center_x - radius, center_y - radius, 
                     center_x + radius, center_y + radius, 
                     180, 0)
        # Draw the arc path without filling
        self.canv.setLineWidth(2)
        self.canv.setStrokeColor(colors.grey)
        p = self.canv.beginPath()
        p.moveTo(center_x - radius, center_y)
        p.arcTo(center_x - radius, center_y - radius, center_x + radius, center_y + radius, 180, 0)
        self.canv.drawPath(p)
        
        # Draw value arc
        if percentage > 0:
            end_angle = 180 - (percentage * 180)
            
            # Set color based on percentage
            if percentage < 0.3:
                color = colors.red
            elif percentage < 0.7:
                color = colors.orange
            else:
                color = colors.green
                
            self.canv.setStrokeColor(color)
            self.canv.setLineWidth(5)
            
            # Draw the value arc
            p = self.canv.beginPath()
            p.moveTo(center_x - radius, center_y)
            p.arcTo(center_x - radius, center_y - radius, center_x + radius, center_y + radius, 180, end_angle)
            self.canv.drawPath(p)
            self.canv.setLineWidth(1)
        
        # Draw value text
        self.canv.setFillColor(colors.black)
        self.canv.setFont("Helvetica-Bold", 14)
        value_text = f"{self.value:.1f}{self.unit}"
        self.canv.drawCentredString(center_x, center_y - 10, value_text)
        
        # Draw title
        if self.title:
            self.canv.setFont("Helvetica", 10)
            self.canv.drawCentredString(center_x, center_y - 30, self.title)
        
        # Draw min and max labels
        self.canv.setFont("Helvetica", 8)
        self.canv.drawString(center_x - radius, center_y - 40, f"{self.min_value}{self.unit}")
        self.canv.drawRightString(center_x + radius, center_y - 40, f"{self.max_value}{self.unit}")
