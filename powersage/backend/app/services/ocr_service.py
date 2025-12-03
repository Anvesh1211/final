"""OCR Service"""
import re
import io
import logging
import re
from typing import Dict, Any, Optional
from ..models.schemas import ExtractedBillData
from .ml_extractor import ml_extractor

logger = logging.getLogger(__name__)


class OCRService:
    def __init__(self):
        self.available = False
        self.tesseract_available = False
        self.poppler_available = False
        
        # Check for Tesseract
        try:
            import pytesseract
            # Set Tesseract path explicitly for Windows
            pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
            pytesseract.get_tesseract_version()
            self.tesseract_available = True
            logger.info("Tesseract OCR initialized successfully")
        except Exception as e:
            logger.error(f"Tesseract OCR initialization error: {e}")
            
        # Check for Poppler
        try:
            from pdf2image.pdf2image import pdfinfo_from_path
            import shutil
            
            # Check if poppler is in PATH
            pdftoppm_path = shutil.which('pdftoppm')
            pdfinfo_path = shutil.which('pdfinfo')
            
            if pdftoppm_path and pdfinfo_path:
                self.poppler_available = True
                logger.info(f"Poppler found in PATH: {pdftoppm_path}")
            else:
                # Try common installation paths
                poppler_paths = [
                    r'C:\Program Files\poppler-23.08.0\Library\bin',
                    r'C:\Program Files\poppler\bin',
                    r'C:\poppler\bin',
                    r'C:\Program Files (x86)\poppler\bin',
                    r'C:\Users\user\AppData\Local\Programs\poppler\bin'
                ]
                
                for path in poppler_paths:
                    try:
                        # Just check if the directory exists
                        import os
                        if os.path.exists(path):
                            self.poppler_path = path
                            self.poppler_available = True
                            logger.info(f"Poppler found at: {path}")
                            break
                    except Exception:
                        pass
        except Exception as e:
            logger.error(f"Poppler check error: {e}")
            
        self.available = self.tesseract_available
    
    def parse_bill(self, content: bytes, file_type: str = "image") -> ExtractedBillData:
        if not self.available:
            logger.error("OCR service is not available. Tesseract OCR is not properly installed.")
            return ExtractedBillData()
        
        # For PDF files, check if Poppler is available
        if file_type == "pdf":
            if not self.poppler_available:
                logger.error("PDF processing is not available. Poppler is not properly installed.")
                logger.info("Attempting to process PDF without Poppler (may not work well)")
                # Continue anyway - we'll try to handle it in _extract
        
        try:
            # Extract text using OCR
            text = self._extract(content, file_type)
            
            # First pass: extract data using regex patterns
            regex_result = self._parse(text)
            logger.info(f"Regex extracted bill data with confidence: {regex_result.extraction_confidence}")
            
            # Second pass: enhance with ML extraction if available
            if ml_extractor.available:
                logger.info("Enhancing extraction with ML techniques")
                result = ml_extractor.extract_bill_data(text, regex_result)
                logger.info(f"ML enhanced extraction with confidence: {result.extraction_confidence}")
            else:
                logger.info("ML extractor not available, using regex results only")
                result = regex_result
            
            # Store the raw OCR text for debugging
            result.extraction_metadata = result.extraction_metadata or {}
            result.extraction_metadata["raw_ocr_text"] = text[:1000] if len(text) > 1000 else text
            
            return result
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            # Try to extract some basic information even if OCR fails
            try:
                if file_type == "image":
                    # For images, try with different settings
                    import pytesseract
                    from PIL import Image, ImageEnhance
                    
                    img = Image.open(io.BytesIO(content))
                    
                    # Try enhancing the image
                    enhancer = ImageEnhance.Contrast(img)
                    img_enhanced = enhancer.enhance(2.0)
                    
                    # Try with different configurations
                    text = pytesseract.image_to_string(img_enhanced, config='--psm 4')
                    result = self._parse(text)
                    
                    # Try ML enhancement if available
                    if ml_extractor.available:
                        result = ml_extractor.extract_bill_data(text, result)
                    
                    return result
                else:
                    # For PDFs, just return empty data
                    return ExtractedBillData()
            except Exception as e2:
                logger.error(f"Fallback extraction failed: {e2}")
                return ExtractedBillData()
    
    def _extract(self, content: bytes, file_type: str) -> str:
        import pytesseract
        from PIL import Image, ImageEnhance, ImageFilter
        import os
        import numpy as np
        import cv2
        
        # Set Tesseract path explicitly for Windows
        tesseract_paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe'
        ]
        
        # Try to find Tesseract
        for path in tesseract_paths:
            if os.path.exists(path):
                logger.info(f"Using Tesseract at: {path}")
                pytesseract.pytesseract.tesseract_cmd = path
                break
        
        # Helper function for image preprocessing
        def preprocess_image(img):
            # Convert PIL Image to OpenCV format
            img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
            
            # Apply various preprocessing techniques
            # 1. Convert to grayscale
            gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
            
            # 2. Apply adaptive thresholding
            thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                          cv2.THRESH_BINARY, 11, 2)
            
            # 3. Noise removal
            kernel = np.ones((1, 1), np.uint8)
            opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
            
            # 4. Dilation to make text thicker
            kernel = np.ones((1, 1), np.uint8)
            dilated = cv2.dilate(opening, kernel, iterations=1)
            
            # Convert back to PIL Image
            return Image.fromarray(dilated)
        
        # Helper function for advanced OCR with multiple configurations
        def advanced_ocr(img):
            results = []
            
            # Original image OCR
            results.append(pytesseract.image_to_string(img))
            
            # Try different preprocessing techniques
            # 1. Enhance contrast
            enhancer = ImageEnhance.Contrast(img)
            img_enhanced = enhancer.enhance(2.0)
            results.append(pytesseract.image_to_string(img_enhanced))
            
            # 2. Sharpen image
            img_sharp = img.filter(ImageFilter.SHARPEN)
            results.append(pytesseract.image_to_string(img_sharp))
            
            # 3. Advanced preprocessing with OpenCV
            try:
                img_processed = preprocess_image(img)
                results.append(pytesseract.image_to_string(img_processed))
            except Exception as e:
                logger.warning(f"OpenCV preprocessing failed: {e}")
            
            # 4. Try different PSM modes
            for psm in [3, 4, 6, 11]:
                try:
                    results.append(pytesseract.image_to_string(img, config=f'--psm {psm}'))
                except Exception:
                    pass
            
            # 5. Try different OCR engines
            for oem in [1, 2, 3]:
                try:
                    results.append(pytesseract.image_to_string(img, config=f'--oem {oem}'))
                except Exception:
                    pass
            
            # Combine results (longest text is usually best)
            results = [r for r in results if r.strip()]
            if not results:
                return ""
            
            # Return the longest result as it likely contains the most information
            return max(results, key=len)
        
        # Handle PDF files
        if file_type == "pdf":
            try:
                from pdf2image import convert_from_bytes
                
                # Try multiple approaches to convert PDF
                pdf_converted = False
                images = []
                
                # Method 1: Try using poppler from PATH
                try:
                    logger.info("Attempting to convert PDF using Poppler from PATH")
                    images = convert_from_bytes(content)
                    pdf_converted = True
                    logger.info("Successfully converted PDF using Poppler from PATH")
                except Exception as e1:
                    logger.warning(f"Failed to convert PDF using PATH: {e1}")
                
                # Method 2: Try with explicit poppler path if available
                if not pdf_converted and hasattr(self, 'poppler_path'):
                    try:
                        logger.info(f"Attempting to convert PDF using explicit Poppler path: {self.poppler_path}")
                        images = convert_from_bytes(content, poppler_path=self.poppler_path)
                        pdf_converted = True
                        logger.info(f"Successfully converted PDF using explicit path: {self.poppler_path}")
                    except Exception as e2:
                        logger.warning(f"Failed to convert PDF using explicit path: {e2}")
                
                # Method 3: Try common paths
                if not pdf_converted:
                    poppler_paths = [
                        r'D:\Release-25.11.0-0\poppler-25.11.0\Library\bin',  # Path from test_ocr.py output
                        r'C:\Program Files\poppler-23.08.0\Library\bin',
                        r'C:\Program Files\poppler\bin',
                        r'C:\poppler\bin',
                        r'C:\poppler\Library\bin',
                        r'C:\Program Files (x86)\poppler\bin',
                        r'C:\Users\user\AppData\Local\Programs\poppler\bin'
                    ]
                    
                    for path in poppler_paths:
                        try:
                            logger.info(f"Trying Poppler path: {path}")
                            if os.path.exists(path):
                                images = convert_from_bytes(content, poppler_path=path)
                                # If successful, save this path for future use
                                self.poppler_path = path
                                self.poppler_available = True
                                pdf_converted = True
                                logger.info(f"Successfully found Poppler at: {path}")
                                break
                        except Exception as e3:
                            logger.warning(f"Failed with path {path}: {e3}")
                            continue
                
                # Method 4: Try without specifying poppler path as last resort
                if not pdf_converted:
                    try:
                        logger.info("Last resort: trying PDF conversion without specifying Poppler path")
                        images = convert_from_bytes(content, use_pdftocairo=True)
                        pdf_converted = True
                        logger.info("Successfully converted PDF without explicit path")
                    except Exception as e4:
                        logger.error(f"All PDF conversion methods failed: {e4}")
                
                # Process the images with OCR if we have any
                if pdf_converted and images:
                    logger.info(f"Successfully converted PDF to {len(images)} images")
                    # Apply advanced OCR to each page
                    results = []
                    for i, img in enumerate(images):
                        try:
                            logger.info(f"Processing PDF page {i+1}/{len(images)}")
                            
                            # Get image dimensions and resize if needed
                            width, height = img.size
                            
                            # Resize if image is too large (improves OCR performance)
                            if width > 2000 or height > 2000:
                                scale_factor = min(2000/width, 2000/height)
                                new_width = int(width * scale_factor)
                                new_height = int(height * scale_factor)
                                img = img.resize((new_width, new_height), Image.LANCZOS)
                            
                            # Apply advanced OCR with multiple techniques
                            text = advanced_ocr(img)
                            if text.strip():
                                results.append(text)
                                logger.info(f"Successfully extracted text from page {i+1}")
                            else:
                                logger.warning(f"No text extracted from page {i+1}")
                        except Exception as e:
                            logger.error(f"Error processing PDF page {i+1} with OCR: {e}")
                    
                    if results:
                        combined_text = "\n\n".join(results)
                        logger.info(f"Total text extracted from PDF: {len(combined_text)} characters")
                        return combined_text
                    else:
                        raise Exception("Failed to extract text from PDF pages")
                else:
                    raise Exception("Failed to convert PDF to images")
                    
            except Exception as e:
                logger.error(f"PDF processing error: {e}")
                # Return empty string instead of raising to allow processing to continue
                return ""
        
        # Handle image files
        try:
            logger.info("Processing image with OCR")
            img = Image.open(io.BytesIO(content))
            
            # Get image dimensions and resize if too large or too small
            width, height = img.size
            logger.info(f"Image dimensions: {width}x{height}")
            
            # Resize if image is too large (improves OCR performance)
            if width > 2000 or height > 2000:
                scale_factor = min(2000/width, 2000/height)
                new_width = int(width * scale_factor)
                new_height = int(height * scale_factor)
                img = img.resize((new_width, new_height), Image.LANCZOS)
                logger.info(f"Resized image to {new_width}x{new_height}")
            
            # Resize if image is too small (improves OCR performance)
            elif width < 800 or height < 800:
                scale_factor = max(800/width, 800/height)
                new_width = int(width * scale_factor)
                new_height = int(height * scale_factor)
                img = img.resize((new_width, new_height), Image.LANCZOS)
                logger.info(f"Resized image to {new_width}x{new_height}")
            
            # Apply advanced OCR with multiple techniques
            text = advanced_ocr(img)
            logger.info(f"OCR extracted {len(text)} characters of text")
            
            return text
        except Exception as e:
            logger.error(f"Image processing error: {e}")
            return ""
    
    def _parse(self, text: str) -> ExtractedBillData:
        data = ExtractedBillData()
        if not text or not text.strip():
            logger.warning("Empty text provided to _parse method")
            return data
            
        text_lower = text.lower()
        logger.debug(f"Parsing text: {text_lower[:200]}...")
        
        # Initialize extraction metadata
        data.extraction_metadata = {"extraction_method": "regex"}
        
        # Extract units consumed with multiple patterns
        units_patterns = [
            r'units?\s*consumed\s*[:\-]?\s*(\d+(?:\.\d+)?)',
            r'(\d+(?:\.\d+)?)\s*kwh',
            r'electricity\s*consumed\s*[:\-]?\s*(\d+(?:\.\d+)?)',
            r'consumption\s*[:\-]?\s*(\d+(?:\.\d+)?)',
            r'energy\s*charges\s*[:\-]?\s*(?:for)?\s*(\d+(?:\.\d+)?)\s*(?:units|kwh)',
            r'total\s*units\s*[:\-]?\s*(\d+(?:\.\d+)?)',
            r'units\s*[:\-]?\s*(\d+(?:\.\d+)?)',
        ]
        
        for pattern in units_patterns:
            match = re.search(pattern, text_lower)
            if match:
                try:
                    data.units_consumed = float(match.group(1))
                    logger.info(f"Extracted units consumed: {data.units_consumed} using pattern: {pattern}")
                    break
                except (ValueError, IndexError) as e:
                    logger.warning(f"Failed to convert units: {e}")
        
        # Extract total amount with multiple patterns
        amount_patterns = [
            r'total\s*amount\s*[:\-]?\s*(?:rs\.?|₹)?\s*(\d+(?:,\d+)*(?:\.\d+)?)',
            r'amount\s*due\s*[:\-]?\s*(?:rs\.?|₹)?\s*(\d+(?:,\d+)*(?:\.\d+)?)',
            r'total\s*[:\-]?\s*(?:rs\.?|₹)?\s*(\d+(?:,\d+)*(?:\.\d+)?)',
            r'bill\s*amount\s*[:\-]?\s*(?:rs\.?|₹)?\s*(\d+(?:,\d+)*(?:\.\d+)?)',
            r'(?:rs\.?|₹)\s*(\d+(?:,\d+)*(?:\.\d+)?)',
        ]
        
        for pattern in amount_patterns:
            match = re.search(pattern, text_lower)
            if match:
                try:
                    # Remove commas from the number
                    amount_str = match.group(1).replace(',', '')
                    data.total_amount = float(amount_str)
                    logger.info(f"Extracted total amount: {data.total_amount} using pattern: {pattern}")
                    break
                except (ValueError, IndexError) as e:
                    logger.warning(f"Failed to convert amount: {e}")
        
        # Extract tariff rate with multiple patterns
        rate_patterns = [
            r'(?:rate|tariff)\s*[:\-]?\s*(?:rs\.?|₹)?\s*(\d+(?:\.\d+)?)',
            r'(?:rate|tariff)\s*per\s*(?:unit|kwh)\s*[:\-]?\s*(?:rs\.?|₹)?\s*(\d+(?:\.\d+)?)',
            r'(?:rs\.?|₹)?\s*(\d+(?:\.\d+)?)\s*per\s*(?:unit|kwh)',
            r'energy\s*charge\s*[:\-]?\s*(?:rs\.?|₹)?\s*(\d+(?:\.\d+)?)',
        ]
        
        for pattern in rate_patterns:
            match = re.search(pattern, text_lower)
            if match:
                try:
                    data.tariff_rate = float(match.group(1))
                    logger.info(f"Extracted tariff rate: {data.tariff_rate} using pattern: {pattern}")
                    break
                except (ValueError, IndexError) as e:
                    logger.warning(f"Failed to convert rate: {e}")
        
        # Calculate tariff rate if not found but we have units and amount
        if not data.tariff_rate and data.units_consumed and data.total_amount and data.units_consumed > 0:
            data.tariff_rate = round(data.total_amount / data.units_consumed, 2)
            logger.info(f"Calculated tariff rate: {data.tariff_rate}")
        
        # Extract consumer name
        name_patterns = [
            r'consumer\s*name\s*[:\-]?\s*([\w\s]+)',
            r'customer\s*name\s*[:\-]?\s*([\w\s]+)',
            r'name\s*[:\-]?\s*([\w\s]+)',
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, text_lower)
            if match:
                data.consumer_name = match.group(1).strip().title()
                logger.info(f"Extracted consumer name: {data.consumer_name}")
                break
        
        # Extract consumer number
        number_patterns = [
            r'consumer\s*(?:no|number)\s*[:\-]?\s*([\w\d]+)',
            r'customer\s*(?:no|number)\s*[:\-]?\s*([\w\d]+)',
            r'account\s*(?:no|number)\s*[:\-]?\s*([\w\d]+)',
            r'connection\s*(?:no|number)\s*[:\-]?\s*([\w\d]+)',
        ]
        
        for pattern in number_patterns:
            match = re.search(pattern, text_lower)
            if match:
                data.consumer_number = match.group(1).strip()
                logger.info(f"Extracted consumer number: {data.consumer_number}")
                break
        
        # Try to extract state
        states = [
            "maharashtra", "gujarat", "karnataka", "tamil nadu", "delhi", "punjab",
            "haryana", "uttar pradesh", "rajasthan", "madhya pradesh", "andhra pradesh",
            "telangana", "kerala", "west bengal", "odisha", "bihar", "jharkhand",
            "chhattisgarh", "assam", "uttarakhand", "himachal pradesh", "jammu and kashmir"
        ]
        
        for state in states:
            if state in text_lower:
                data.state = state.title()
                logger.info(f"Extracted state: {data.state}")
                break
        
        # Try to extract city
        cities = [
            "mumbai", "delhi", "bangalore", "hyderabad", "ahmedabad", "chennai", "kolkata",
            "surat", "pune", "jaipur", "lucknow", "kanpur", "nagpur", "indore", "thane",
            "bhopal", "visakhapatnam", "patna", "vadodara", "ghaziabad", "ludhiana", "agra",
            "nashik", "faridabad", "meerut", "rajkot", "kalyan", "vasai", "varanasi"
        ]
        
        for city in cities:
            if city in text_lower:
                data.city = city.title()
                logger.info(f"Extracted city: {data.city}")
                break
        
        # Set confidence based on how many fields we extracted
        confidence = 0
        if data.units_consumed:
            confidence += 0.3
        if data.total_amount:
            confidence += 0.1
        if data.tariff_rate:
            confidence += 0.1
        if data.state:
            confidence += 0.05
        if data.city:
            confidence += 0.05
        if data.consumer_name:
            confidence += 0.1
        if data.consumer_number:
            confidence += 0.1
        
        data.extraction_confidence = min(1.0, confidence)
        logger.info(f"Extraction confidence: {data.extraction_confidence}")
        
        # If we couldn't extract anything useful, try a fallback approach
        if data.extraction_confidence < 0.3:
            logger.warning("Low confidence extraction, trying fallback approach")
            # Look for any numbers in the text that might be units consumed
            numbers = re.findall(r'\b(\d+(?:\.\d+)?)\b', text)
            if numbers:
                # Try to find a reasonable number for units consumed (between 10 and 2000)
                for num_str in numbers:
                    try:
                        num = float(num_str)
                        if 10 <= num <= 2000:
                            data.units_consumed = num
                            data.extraction_confidence = 0.3
                            logger.info(f"Fallback: extracted units consumed: {data.units_consumed}")
                            break
                    except ValueError:
                        pass
        
        return data

ocr_service = OCRService()
