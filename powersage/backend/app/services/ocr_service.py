"""
OCR Service for Electricity Bill Parsing
Extracts key information from uploaded bill images/PDFs
"""
import re
import cv2
import numpy as np
from PIL import Image
import pytesseract
from pdf2image import convert_from_bytes
from typing import Optional, Tuple
import io
import logging

from ..models.schemas import ExtractedBillData

logger = logging.getLogger(__name__)


class OCRService:
    """Service for extracting text and data from electricity bills"""
    
    # Common Indian utility patterns
    UTILITY_PATTERNS = {
        "MSEDCL": r"MSEDCL|Maharashtra State Electricity|MAHADISCOM",
        "TATA_POWER": r"Tata Power|TATA POWER",
        "BSES": r"BSES|Reliance Energy",
        "BESCOM": r"BESCOM|Bangalore Electricity",
        "TNEB": r"TNEB|TANGEDCO|Tamil Nadu Electricity",
        "UPPCL": r"UPPCL|UP Power",
        "DHBVN": r"DHBVN|Dakshin Haryana",
        "PSPCL": r"PSPCL|Punjab State Power",
        "CESC": r"CESC|Calcutta Electric",
        "WBSEDCL": r"WBSEDCL|West Bengal State Electricity"
    }
    
    # Regex patterns for extracting bill data
    EXTRACTION_PATTERNS = {
        "consumer_name": [
            r"(?:Consumer Name|Name|Customer Name)\s*[:\-]?\s*([A-Za-z\s\.]+)",
            r"(?:SHRI|SMT|M/S)\s+([A-Z][A-Za-z\s]+)",
            r"(?:श्री|श्रीमती)\s+([A-Za-z\s]+)"
        ],
        "consumer_number": [
            r"(?:Consumer No|Consumer Number|Account No|CA No)\s*[:\-]?\s*(\d{8,15})",
            r"(?:Service No|Connection No)\s*[:\-]?\s*(\d{8,15})"
        ],
        "bill_date": [
            r"(?:Bill Date|Date of Bill|Invoice Date)\s*[:\-]?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"(\d{2}[-/]\d{2}[-/]\d{4})"
        ],
        "units_consumed": [
            r"(?:Units Consumed|Total Units|Consumption|Units)\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*(?:kWh|Units|KWH)?",
            r"(\d{2,5})\s*(?:Units|kWh|KWH)",
            r"(?:Reading|Meter)\s*[:\-]?\s*\d+\s*[-to]+\s*\d+\s*=?\s*(\d+)"
        ],
        "total_amount": [
            r"(?:Total Amount|Net Amount|Amount Payable|Grand Total)\s*[:\-]?\s*(?:Rs\.?|₹)?\s*([\d,]+(?:\.\d{2})?)",
            r"(?:Rs\.?|₹)\s*([\d,]+(?:\.\d{2})?)\s*(?:Only|Payable)?",
            r"(?:Amount|Bill)\s*[:\-]?\s*(?:Rs\.?|₹)?\s*([\d,]+)"
        ],
        "tariff_rate": [
            r"(?:Rate|Tariff Rate|Per Unit|Energy Charges)\s*[:\-]?\s*(?:Rs\.?|₹)?\s*(\d+(?:\.\d{1,2})?)",
            r"@\s*(?:Rs\.?|₹)?\s*(\d+(?:\.\d{1,2})?)\s*(?:per|/)\s*(?:unit|kWh)"
        ],
        "contract_demand": [
            r"(?:Contract Demand|Contracted Load|Sanctioned Load)\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*(?:kVA|KVA|kW)?",
            r"(?:CD|Load)\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*(?:kVA|kW)"
        ],
        "connected_load": [
            r"(?:Connected Load|Load)\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*(?:kW|KW)",
        ],
        "billing_period": [
            r"(?:Billing Period|Bill Period|Period)\s*[:\-]?\s*(\w+\s*\d{4}\s*[-to]+\s*\w+\s*\d{4})",
            r"(?:From|Period)\s*[:\-]?\s*(\d{2}[-/]\d{2}[-/]\d{4})\s*[-to]+\s*(\d{2}[-/]\d{2}[-/]\d{4})"
        ]
    }
    
    CITY_STATE_MAP = {
        "pune": "Maharashtra",
        "mumbai": "Maharashtra",
        "bangalore": "Karnataka",
        "bengaluru": "Karnataka",
        "chennai": "Tamil Nadu",
        "hyderabad": "Telangana",
        "delhi": "Delhi",
        "kolkata": "West Bengal",
        "ahmedabad": "Gujarat",
        "jaipur": "Rajasthan",
        "lucknow": "Uttar Pradesh",
        "chandigarh": "Punjab"
    }
    
    def __init__(self):
        """Initialize OCR service"""
        self.tesseract_config = r'--oem 3 --psm 6 -l eng'
        self.tesseract_available = self._check_tesseract_availability()
    
    def _check_tesseract_availability(self) -> bool:
        """Check if Tesseract OCR is available"""
        try:
            pytesseract.get_tesseract_version()
            return True
        except Exception:
            logger.warning("Tesseract OCR is not installed or not in PATH. OCR features will not work.")
            return False
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR accuracy
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Denoise
        gray = cv2.fastNlMeansDenoising(gray, h=30)
        
        # Increase contrast using CLAHE
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        gray = clahe.apply(gray)
        
        # Adaptive thresholding
        binary = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Slight dilation to connect text
        kernel = np.ones((1, 1), np.uint8)
        binary = cv2.dilate(binary, kernel, iterations=1)
        
        return binary
    
    def extract_text_from_image(self, image_bytes: bytes) -> str:
        """
        Extract text from image using Tesseract OCR
        """
        if not self.tesseract_available:
            raise RuntimeError(
                "Tesseract OCR is not installed or not in your PATH. "
                "Please install Tesseract OCR to use bill upload features. "
                "See README for installation instructions, or use Manual Entry instead."
            )
        
        try:
            # Convert bytes to numpy array
            nparr = np.frombuffer(image_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is None:
                raise ValueError("Could not decode image. Please ensure the file is a valid image format.")
            
            # Preprocess
            processed = self.preprocess_image(image)
            
            # Convert to PIL Image for pytesseract
            pil_image = Image.fromarray(processed)
            
            # Extract text
            text = pytesseract.image_to_string(pil_image, config=self.tesseract_config)
            
            if not text or len(text.strip()) < 10:
                raise ValueError("OCR extracted very little or no text. The image may be too blurry or unclear.")
            
            return text
            
        except RuntimeError:
            # Re-raise Tesseract availability errors as-is
            raise
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error extracting text from image: {error_msg}")
            
            # Provide more helpful error messages
            if "tesseract" in error_msg.lower() or "not found" in error_msg.lower():
                raise RuntimeError(
                    "Tesseract OCR is not installed or not in your PATH. "
                    "Please install Tesseract OCR to use bill upload features. "
                    "See README for installation instructions, or use Manual Entry instead."
                )
            else:
                raise ValueError(f"Failed to extract text from image: {error_msg}")
    
    def extract_text_from_pdf(self, pdf_bytes: bytes) -> str:
        """
        Extract text from PDF by converting to images
        """
        if not self.tesseract_available:
            raise RuntimeError(
                "Tesseract OCR is not installed or not in your PATH. "
                "Please install Tesseract OCR to use bill upload features. "
                "See README for installation instructions, or use Manual Entry instead."
            )
        
        try:
            # Convert PDF to images
            images = convert_from_bytes(pdf_bytes, dpi=300)
            
            if not images:
                raise ValueError("Could not extract pages from PDF. Please ensure the file is a valid PDF.")
            
            all_text = []
            for i, image in enumerate(images):
                # Convert PIL Image to numpy array
                image_np = np.array(image)
                
                # Preprocess
                processed = self.preprocess_image(image_np)
                
                # Convert back to PIL
                pil_image = Image.fromarray(processed)
                
                # Extract text
                text = pytesseract.image_to_string(pil_image, config=self.tesseract_config)
                all_text.append(text)
            
            combined_text = "\n".join(all_text)
            
            if not combined_text or len(combined_text.strip()) < 10:
                raise ValueError("OCR extracted very little or no text from PDF. The document may be too blurry or unclear.")
            
            return combined_text
            
        except RuntimeError:
            # Re-raise Tesseract availability errors as-is
            raise
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error extracting text from PDF: {error_msg}")
            
            # Provide more helpful error messages
            if "tesseract" in error_msg.lower() or "not found" in error_msg.lower():
                raise RuntimeError(
                    "Tesseract OCR is not installed or not in your PATH. "
                    "Please install Tesseract OCR to use bill upload features. "
                    "See README for installation instructions, or use Manual Entry instead."
                )
            else:
                raise ValueError(f"Failed to extract text from PDF: {error_msg}")
    
    def extract_field(self, text: str, patterns: list) -> Optional[str]:
        """
        Extract a field using multiple regex patterns
        """
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                return match.group(1).strip()
        return None
    
    def detect_utility(self, text: str) -> Optional[str]:
        """
        Detect the utility company from bill text
        """
        text_upper = text.upper()
        for utility, pattern in self.UTILITY_PATTERNS.items():
            if re.search(pattern, text_upper, re.IGNORECASE):
                return utility
        return None
    
    def extract_city_state(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Extract city and state from bill text
        """
        text_lower = text.lower()
        for city, state in self.CITY_STATE_MAP.items():
            if city in text_lower:
                return city.title(), state
        return None, None
    
    def calculate_confidence(self, extracted: ExtractedBillData) -> float:
        """
        Calculate confidence score based on extracted fields
        """
        fields = [
            extracted.units_consumed,
            extracted.total_amount,
            extracted.tariff_rate,
            extracted.bill_date,
            extracted.consumer_number
        ]
        
        extracted_count = sum(1 for f in fields if f is not None)
        return extracted_count / len(fields)
    
    def parse_bill(self, file_bytes: bytes, file_type: str) -> ExtractedBillData:
        """
        Main method to parse electricity bill and extract data
        """
        # Extract text based on file type
        if file_type.lower() == "pdf":
            text = self.extract_text_from_pdf(file_bytes)
        else:
            text = self.extract_text_from_image(file_bytes)
        
        logger.info(f"Extracted text length: {len(text)}")
        
        # Clean text
        text = text.replace("\n", " ").replace("\t", " ")
        text = re.sub(r"\s{2,}", " ", text)
        
        # Extract fields
        consumer_name = self.extract_field(text, self.EXTRACTION_PATTERNS["consumer_name"])
        consumer_number = self.extract_field(text, self.EXTRACTION_PATTERNS["consumer_number"])
        bill_date = self.extract_field(text, self.EXTRACTION_PATTERNS["bill_date"])
        billing_period = self.extract_field(text, self.EXTRACTION_PATTERNS["billing_period"])
        
        # Extract numeric values
        units_str = self.extract_field(text, self.EXTRACTION_PATTERNS["units_consumed"])
        units_consumed = float(units_str.replace(",", "")) if units_str else None
        
        amount_str = self.extract_field(text, self.EXTRACTION_PATTERNS["total_amount"])
        total_amount = float(amount_str.replace(",", "")) if amount_str else None
        
        tariff_str = self.extract_field(text, self.EXTRACTION_PATTERNS["tariff_rate"])
        tariff_rate = float(tariff_str) if tariff_str else None
        
        demand_str = self.extract_field(text, self.EXTRACTION_PATTERNS["contract_demand"])
        contract_demand = float(demand_str) if demand_str else None
        
        load_str = self.extract_field(text, self.EXTRACTION_PATTERNS["connected_load"])
        connected_load = float(load_str) if load_str else None
        
        # Detect utility and location
        utility = self.detect_utility(text)
        city, state = self.extract_city_state(text)
        
        # Calculate tariff if we have both amount and units
        if tariff_rate is None and total_amount and units_consumed and units_consumed > 0:
            tariff_rate = round(total_amount / units_consumed, 2)
        
        # Create result
        result = ExtractedBillData(
            consumer_name=consumer_name,
            consumer_number=consumer_number,
            bill_date=bill_date,
            billing_period=billing_period,
            units_consumed=units_consumed,
            total_amount=total_amount,
            tariff_rate=tariff_rate,
            contract_demand=contract_demand,
            connected_load=connected_load,
            utility_company=utility,
            city=city,
            state=state
        )
        
        # Calculate confidence
        result.extraction_confidence = self.calculate_confidence(result)
        
        return result


# Singleton instance
ocr_service = OCRService()

