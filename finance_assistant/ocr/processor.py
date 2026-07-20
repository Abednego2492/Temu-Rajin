"""OCR processing for receipt images."""
import cv2
import numpy as np
import pytesseract
from PIL import Image
import re
from typing import Dict, Any, Optional, Tuple
import logging
import os

from finance_assistant.config import get_settings

logger = logging.getLogger(__name__)

class OCRProcessor:
    def __init__(self):
        self.settings = get_settings()
        # Configure tesseract path if needed (for Windows)
        # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """Preprocess image for better OCR results."""
        # Read image
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not read image at {image_path}")
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply adaptive thresholding
        processed = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        # Denoise
        processed = cv2.medianBlur(processed, 3)
        
        return processed
    
    def extract_text(self, image_path: str) -> str:
        """Extract text from image using OCR."""
        try:
            # Preprocess image
            processed_img = self.preprocess_image(image_path)
            
            # Configure tesseract for better accuracy
            custom_config = r'--oem 3 --psm 6 -l ind+eng'
            text = pytesseract.image_to_string(processed_img, config=custom_config)
            
            return text.strip()
        except Exception as e:
            logger.error(f"Error in OCR processing: {e}")
            return ""
    
    def parse_receipt_info(self, text: str) -> Dict[str, Any]:
        """Parse extracted text to find transaction information."""
        result = {
            'amount': None,
            'merchant': None,
            'date': None,
            'confidence': 0.0
        }
        
        if not text:
            return result
        
        # Common patterns for amounts in Indonesian Rupiah
        amount_patterns = [
            r'(?:Rp\.?\s*)?(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2}))',  # Rp. 1.000,00 or 1,000.00
            r'(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2}))\s*(?:rupiah|IDR|Rp)',  # 1.000,00 rupiah
            r'(?:total|total\s+belanja|jumlah|amount|amount due).*?(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2}))',  # total: 100.000
        ]
        
        # Date patterns
        date_patterns = [
            r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',  # dd/mm/yyyy or dd-mm-yyyy
            r'(\d{4}[/-]\d{1,2}[/-]\d{1,2})',    # yyyy/mm/dd
            r'(?:tanggal|date|tgl)[\s:]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',  # tanggal: 12/05/2024
        ]
        
        # Merchant patterns (usually at the top)
        lines = text.split('\n')
        merchant_candidates = []
        
        # Look for amount
        for pattern in amount_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                # Take the largest amount (likely the total)
                amounts = []
                for match in matches:
                    # Clean the amount string
                    clean_amount = re.sub(r'[.,]', '', match.replace('.', '').replace(',', '.'))
                    try:
                        amount = float(clean_amount)
                        amounts.append(amount)
                    except ValueError:
                        continue
                
                if amounts:
                    result['amount'] = max(amounts)  # Assume largest is total
                    result['confidence'] += 0.3
                    break
        
        # Look for date
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                result['date'] = matches[0]  # Take first match
                result['confidence'] += 0.2
                break
        
        # Try to find merchant name (usually first few lines that aren't empty)
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            if line and len(line) > 3 and not re.search(r'\d{1,3}[.,]\d{3}', line):
                # Likely a merchant name if it's not just numbers
                result['merchant'] = line
                result['confidence'] += 0.2
                break
        
        # Normalize confidence
        result['confidence'] = min(result['confidence'], 1.0)
        
        return result
    
    def process_receipt(self, image_path: str) -> Dict[str, Any]:
        """Process a receipt image and extract transaction info."""
        try:
            # Extract text
            text = self.extract_text(image_path)
            
            # Parse information
            info = self.parse_receipt_info(text)
            
            # Add raw text for debugging
            info['raw_text'] = text[:500]  # Limit length
            
            return info
        except Exception as e:
            logger.error(f"Error processing receipt: {e}")
            return {
                'amount': None,
                'merchant': None,
                'date': None,
                'confidence': 0.0,
                'raw_text': '',
                'error': str(e)
            }

# Global instance
ocr_processor = OCRProcessor()

def process_receipt_image(image_path: str) -> Dict[str, Any]:
    """Process a receipt image and return transaction information."""
    return ocr_processor.process_receipt(image_path)

def extract_text_from_image(image_path: str) -> str:
    """Extract text from image using OCR."""
    return ocr_processor.extract_text(image_path)