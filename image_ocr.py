"""
Image OCR Module
Extract text from image resumes using TrOCR or Tesseract
"""
from pathlib import Path
from typing import Dict, Optional
from PIL import Image

class ImageOCRProcessor:
    """Extract text from image files"""
    
    def __init__(self):
        self.trocr_available = False
        self.tesseract_available = False
        self.model = None
        self.processor = None
        
        print("Image OCR Processor initialized")
        
        # Try to load TrOCR (Hugging Face Transformers)
        try:
            from transformers import TrOCRProcessor, VisionEncoderDecoderModel
            print("📥 Loading TrOCR model (first time ~300MB download)...")
            self.processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-handwritten")
            self.model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-handwritten")
            self.trocr_available = True
            print("✅ TrOCR model loaded successfully!")
        except Exception as e:
            print(f"⚠️ TrOCR not available: {e}")
        
        # Fallback to Tesseract
        if not self.trocr_available:
            try:
                import pytesseract
                self.tesseract = pytesseract
                self.tesseract_available = True
                print("✅ Tesseract OCR available")
            except:
                print("⚠️ Tesseract not available")
                print("   Install with: pip install pytesseract")
                print("   And install Tesseract binary")
    
    def extract_text_from_image(self, image_path: str, language: str = "eng") -> Dict:
        """
        Extract text from image file
        
        Args:
            image_path: Path to image file (jpg, png, etc.)
            language: Language code for OCR (default: eng)
        
        Returns:
            Dict with extracted text
        """
        try:
            image = Image.open(image_path).convert("RGB")
            
            # Try TrOCR first (better quality)
            if self.trocr_available:
                return self._extract_with_trocr(image)
            
            # Fallback to Tesseract
            elif self.tesseract_available:
                return self._extract_with_tesseract(image, language)
            
            else:
                return {
                    "success": False,
                    "text": "",
                    "message": "No OCR engine available"
                }
                
        except Exception as e:
            return {
                "success": False,
                "text": "",
                "message": f"OCR failed: {str(e)}"
            }
    
    def _extract_with_trocr(self, image: Image) -> Dict:
        """Extract text using TrOCR model"""
        try:
            pixel_values = self.processor(image, return_tensors="pt").pixel_values
            generated_ids = self.model.generate(pixel_values)
            text = self.processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
            
            return {
                "success": True,
                "text": text,
                "method": "TrOCR",
                "message": "Text extracted successfully"
            }
        except Exception as e:
            return {
                "success": False,
                "text": "",
                "message": f"TrOCR extraction failed: {str(e)}"
            }
    
    def _extract_with_tesseract(self, image: Image, language: str) -> Dict:
        """Extract text using Tesseract OCR"""
        try:
            text = self.tesseract.image_to_string(image, lang=language)
            
            return {
                "success": True,
                "text": text,
                "method": "Tesseract",
                "message": "Text extracted successfully"
            }
        except Exception as e:
            return {
                "success": False,
                "text": "",
                "message": f"Tesseract extraction failed: {str(e)}"
            }
    
    def is_available(self) -> bool:
        """Check if OCR is available"""
        return self.trocr_available or self.tesseract_available
