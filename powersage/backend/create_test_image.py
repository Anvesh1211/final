"""Create a test bill image for OCR testing"""
from PIL import Image, ImageDraw, ImageFont
import os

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
image.save("test_bill.jpg")
print("Test bill image created: test_bill.jpg")
