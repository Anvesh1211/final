"""OCR Service"""
import re
import io
import logging
from ..models.schemas import ExtractedBillData

logger = logging.getLogger(__name__)


class OCRService:
    def __init__(self):
        self.available = False
        try:
            import pytesseract
            # Set Tesseract path explicitly for Windows
            pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
            pytesseract.get_tesseract_version()
            self.available = True
        except Exception as e:
            print(f"OCR initialization error: {e}")
    
    def parse_bill(self, content: bytes, file_type: str = "image") -> ExtractedBillData:
        if not self.available:
            return ExtractedBillData()
        
        try:
            text = self._extract(content, file_type)
            return self._parse(text)
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            return ExtractedBillData()
    
    def _extract(self, content: bytes, file_type: str) -> str:
        import pytesseract
        from PIL import Image
        
        # Set Tesseract path explicitly for Windows
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        if file_type == "pdf":
            from pdf2image import convert_from_bytes
            try:
                images = convert_from_bytes(content, poppler_path=r'C:\Program Files\poppler-23.08.0\Library\bin')
                return "\n".join(pytesseract.image_to_string(img) for img in images)
            except Exception as e:
                logger.error(f"PDF conversion error: {e}")
                raise
        try:
            return pytesseract.image_to_string(Image.open(io.BytesIO(content)))
        except Exception as e:
            logger.error(f"Image OCR error: {e}")
            raise
    
    def _parse(self, text: str) -> ExtractedBillData:
        data = ExtractedBillData()
        text_lower = text.lower()
        
        for pattern in [r'units?\s*consumed\s*[:\-]?\s*(\d+(?:\.\d+)?)', r'(\d+(?:\.\d+)?)\s*kwh']:
            match = re.search(pattern, text_lower)
            if match:
                data.units_consumed = float(match.group(1))
                break
        
        for pattern in [r'(?:rs\.?|₹)\s*(\d+(?:,\d+)*(?:\.\d+)?)', r'total\s*[:\-]?\s*(\d+(?:,\d+)*(?:\.\d+)?)']:
            match = re.search(pattern, text_lower)
            if match:
                data.total_amount = float(match.group(1).replace(',', ''))
                break
        
        if data.units_consumed and data.total_amount:
            data.tariff_rate = round(data.total_amount / data.units_consumed, 2)
        
        data.extraction_confidence = 0.5 if data.units_consumed else 0.0
        return data


ocr_service = OCRService()
