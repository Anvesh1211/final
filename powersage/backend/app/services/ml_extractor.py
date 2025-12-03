"""
ML-based bill data extraction service
"""
import re
import logging
import numpy as np
from typing import Dict, Any, List, Tuple
from ..models.schemas import ExtractedBillData

logger = logging.getLogger(__name__)

class MLExtractor:
    """ML-based bill data extraction service"""
    
    def __init__(self):
        """Initialize the ML extractor"""
        self.available = False
        try:
            # Import ML libraries
            import nltk
            import spacy
            from sklearn.feature_extraction.text import TfidfVectorizer
            
            # Download necessary NLTK data
            try:
                nltk.data.find('tokenizers/punkt')
            except LookupError:
                nltk.download('punkt', quiet=True)
            
            try:
                nltk.data.find('corpora/stopwords')
            except LookupError:
                nltk.download('stopwords', quiet=True)
            
            # Load spaCy model
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except:
                # If model not found, download it
                import subprocess
                subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"], 
                               capture_output=True)
                self.nlp = spacy.load("en_core_web_sm")
            
            self.available = True
            logger.info("ML extractor initialized successfully")
        except Exception as e:
            logger.error(f"ML extractor initialization error: {e}")
    
    def extract_bill_data(self, text: str, regex_data: ExtractedBillData) -> ExtractedBillData:
        """
        Extract bill data using ML techniques and combine with regex results
        
        Args:
            text: The OCR text from the bill
            regex_data: Data already extracted using regex
            
        Returns:
            Enhanced ExtractedBillData
        """
        if not self.available or not text:
            return regex_data
        
        try:
            # Create a copy of the regex data
            data = ExtractedBillData(**regex_data.model_dump())
            
            # Apply NLP processing
            doc = self.nlp(text)
            
            # Extract entities
            self._extract_entities(doc, data)
            
            # Extract numerical values with context
            self._extract_numerical_values(text, data)
            
            # Extract key-value pairs
            self._extract_key_value_pairs(text, data)
            
            # Calculate confidence score
            self._calculate_confidence(data)
            
            return data
        except Exception as e:
            logger.error(f"ML extraction error: {e}")
            return regex_data
    
    def _extract_entities(self, doc, data: ExtractedBillData):
        """Extract named entities from the document"""
        try:
            # Extract person names
            if not data.consumer_name:
                person_entities = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
                if person_entities:
                    # Use the longest person name as it's likely the full name
                    data.consumer_name = max(person_entities, key=len)
                    logger.info(f"ML extracted consumer name: {data.consumer_name}")
            
            # Extract locations (city, state)
            if not data.city or not data.state:
                location_entities = [ent.text for ent in doc.ents if ent.label_ in ["GPE", "LOC"]]
                
                # Check against known cities and states
                from .location_data import CITIES, STATES
                
                for loc in location_entities:
                    loc_lower = loc.lower()
                    
                    # Check if it's a city
                    if not data.city and any(city.lower() in loc_lower or loc_lower in city.lower() for city in CITIES):
                        data.city = loc
                        logger.info(f"ML extracted city: {data.city}")
                    
                    # Check if it's a state
                    if not data.state and any(state.lower() in loc_lower or loc_lower in state.lower() for state in STATES):
                        data.state = loc
                        logger.info(f"ML extracted state: {data.state}")
            
            # Extract organizations
            org_entities = [ent.text for ent in doc.ents if ent.label_ == "ORG"]
            if org_entities:
                # Store in extraction_metadata
                if not hasattr(data, "extraction_metadata"):
                    data.extraction_metadata = {}
                data.extraction_metadata["organizations"] = org_entities
        except Exception as e:
            logger.error(f"Entity extraction error: {e}")
    
    def _extract_numerical_values(self, text: str, data: ExtractedBillData):
        """Extract numerical values with context"""
        try:
            # Find all numbers with their surrounding context
            number_matches = list(re.finditer(r'(\w+(?:\s+\w+){0,5})\s*[:\-]?\s*(\d+(?:,\d+)*(?:\.\d+)?)\s*(?:kwh|units|rs\.?|₹|inr)?', text.lower()))
            
            # Process each match
            for match in number_matches:
                context = match.group(1).strip()
                value_str = match.group(2).replace(',', '')
                
                try:
                    value = float(value_str)
                    
                    # Check context for different fields
                    if not data.units_consumed and any(keyword in context for keyword in ["unit", "consum", "usage", "kwh", "electricity"]):
                        if 10 <= value <= 10000:  # Reasonable range for units consumed
                            data.units_consumed = value
                            logger.info(f"ML extracted units consumed: {value} from context '{context}'")
                    
                    elif not data.total_amount and any(keyword in context for keyword in ["total", "amount", "bill", "pay", "due"]):
                        if value >= 100:  # Reasonable range for bill amount
                            data.total_amount = value
                            logger.info(f"ML extracted total amount: {value} from context '{context}'")
                    
                    elif not data.tariff_rate and any(keyword in context for keyword in ["rate", "tariff", "per", "charge"]):
                        if 1 <= value <= 20:  # Reasonable range for tariff rate
                            data.tariff_rate = value
                            logger.info(f"ML extracted tariff rate: {value} from context '{context}'")
                    
                    elif not data.consumer_number and any(keyword in context for keyword in ["account", "consumer", "customer", "number", "no", "connection"]):
                        # This might be a consumer number (store as string)
                        data.consumer_number = value_str
                        logger.info(f"ML extracted consumer number: {value_str} from context '{context}'")
                except ValueError:
                    pass
        except Exception as e:
            logger.error(f"Numerical extraction error: {e}")
    
    def _extract_key_value_pairs(self, text: str, data: ExtractedBillData):
        """Extract key-value pairs from the text"""
        try:
            # Split text into lines
            lines = text.split('\n')
            
            # Process each line
            for line in lines:
                # Look for key-value patterns
                match = re.search(r'([A-Za-z\s]+)[:\-]\s*(.+)', line)
                if match:
                    key = match.group(1).strip().lower()
                    value = match.group(2).strip()
                    
                    # Check for different fields
                    if not data.consumer_name and any(keyword in key for keyword in ["consumer name", "customer name", "name"]):
                        data.consumer_name = value
                        logger.info(f"KV extracted consumer name: {value}")
                    
                    elif not data.consumer_number and any(keyword in key for keyword in ["consumer no", "customer no", "account no", "connection id"]):
                        data.consumer_number = value
                        logger.info(f"KV extracted consumer number: {value}")
                    
                    elif not data.units_consumed and any(keyword in key for keyword in ["units consumed", "consumption", "energy used"]):
                        try:
                            # Extract numeric value
                            num_match = re.search(r'(\d+(?:\.\d+)?)', value)
                            if num_match:
                                data.units_consumed = float(num_match.group(1))
                                logger.info(f"KV extracted units consumed: {data.units_consumed}")
                        except ValueError:
                            pass
                    
                    elif not data.total_amount and any(keyword in key for keyword in ["total amount", "amount due", "bill amount"]):
                        try:
                            # Extract numeric value
                            num_match = re.search(r'(\d+(?:,\d+)*(?:\.\d+)?)', value)
                            if num_match:
                                data.total_amount = float(num_match.group(1).replace(',', ''))
                                logger.info(f"KV extracted total amount: {data.total_amount}")
                        except ValueError:
                            pass
                    
                    elif not data.tariff_rate and any(keyword in key for keyword in ["tariff rate", "rate per unit", "energy charge"]):
                        try:
                            # Extract numeric value
                            num_match = re.search(r'(\d+(?:\.\d+)?)', value)
                            if num_match:
                                data.tariff_rate = float(num_match.group(1))
                                logger.info(f"KV extracted tariff rate: {data.tariff_rate}")
                        except ValueError:
                            pass
        except Exception as e:
            logger.error(f"Key-value extraction error: {e}")
    
    def _calculate_confidence(self, data: ExtractedBillData):
        """Calculate confidence score based on extracted fields"""
        confidence = 0.0
        
        # Assign weights to different fields
        if data.units_consumed:
            confidence += 0.3
        if data.total_amount:
            confidence += 0.2
        if data.tariff_rate:
            confidence += 0.15
        if data.consumer_name:
            confidence += 0.1
        if data.consumer_number:
            confidence += 0.1
        if data.city:
            confidence += 0.075
        if data.state:
            confidence += 0.075
        
        # Cap at 1.0
        data.extraction_confidence = min(1.0, confidence)
        logger.info(f"ML calculated confidence: {data.extraction_confidence}")

# Create a singleton instance
ml_extractor = MLExtractor()
