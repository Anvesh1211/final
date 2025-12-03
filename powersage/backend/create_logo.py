"""
Create a logo for PowerSage reports
"""
import os
import sys
import logging
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def create_logo():
    """Create a simple logo for PowerSage"""
    logger.info("Creating PowerSage logo...")
    
    # Create directory if it doesn't exist
    logo_dir = Path("static")
    logo_dir.mkdir(exist_ok=True)
    
    # Create a blank image
    width, height = 600, 300
    image = Image.new('RGBA', (width, height), color=(255, 255, 255, 0))
    draw = ImageDraw.Draw(image)
    
    # Try to use a system font
    try:
        font_path = None
        # Check common font locations
        font_locations = [
            "C:/Windows/Fonts/Arial.ttf",
            "C:/Windows/Fonts/arialbd.ttf",  # Arial Bold
            "C:/Windows/Fonts/calibri.ttf",
            "C:/Windows/Fonts/calibrib.ttf",  # Calibri Bold
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
        ]
        
        for path in font_locations:
            if os.path.exists(path):
                font_path = path
                break
        
        if font_path:
            title_font = ImageFont.truetype(font_path, 72)
            subtitle_font = ImageFont.truetype(font_path, 36)
        else:
            # Fallback to default
            title_font = ImageFont.load_default()
            subtitle_font = ImageFont.load_default()
    except Exception as e:
        logger.warning(f"Could not load font: {e}")
        title_font = ImageFont.load_default()
        subtitle_font = ImageFont.load_default()
    
    # Colors
    blue = (52, 152, 219)  # #3498db
    green = (46, 204, 113)  # #2ecc71
    
    # Draw sun icon
    sun_center = (150, 150)
    sun_radius = 60
    draw.ellipse(
        (sun_center[0] - sun_radius, sun_center[1] - sun_radius, 
         sun_center[0] + sun_radius, sun_center[1] + sun_radius), 
        fill=green
    )
    
    # Draw sun rays
    ray_length = 30
    ray_width = 10
    for angle in range(0, 360, 45):
        import math
        x1 = sun_center[0] + (sun_radius + 5) * math.cos(math.radians(angle))
        y1 = sun_center[1] + (sun_radius + 5) * math.sin(math.radians(angle))
        x2 = sun_center[0] + (sun_radius + ray_length) * math.cos(math.radians(angle))
        y2 = sun_center[1] + (sun_radius + ray_length) * math.sin(math.radians(angle))
        draw.line((x1, y1, x2, y2), fill=green, width=ray_width)
    
    # Draw solar panel
    panel_x = 150
    panel_y = 150
    panel_width = 80
    panel_height = 100
    draw.rectangle((panel_x, panel_y, panel_x + panel_width, panel_y + panel_height), fill=blue, outline=(0, 0, 0))
    
    # Draw grid lines on panel
    grid_size = 20
    for i in range(1, int(panel_width / grid_size)):
        draw.line((panel_x + i * grid_size, panel_y, panel_x + i * grid_size, panel_y + panel_height), fill=(0, 0, 0), width=1)
    for i in range(1, int(panel_height / grid_size)):
        draw.line((panel_x, panel_y + i * grid_size, panel_x + panel_width, panel_y + i * grid_size), fill=(0, 0, 0), width=1)
    
    # Draw text
    draw.text((250, 100), "PowerSage", fill=blue, font=title_font)
    draw.text((250, 180), "Solar Solutions", fill=green, font=subtitle_font)
    
    # Save the image
    logo_path = logo_dir / "logo.png"
    image.save(logo_path)
    logger.info(f"Logo created: {logo_path}")
    
    return logo_path

if __name__ == "__main__":
    logo_path = create_logo()
    print(f"Logo created at: {logo_path}")
    sys.exit(0)
