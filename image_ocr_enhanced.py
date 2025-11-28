"""
Enhanced OCR for Image-based Resumes
Falls back to pytesseract if TrOCR not available
"""
from PIL import Image
import os
from typing import Dict

class EnhancedImageOCR:
    """Extract text from images with multiple OCR options"""
    
    def __init__(self):
        self.trocr_available = False
        self.tesseract_available = False
        
        # Try to load TrOCR (Hugging Face)
        try:
            from transformers import TrOCRProcessor, VisionEncoderDecoderModel
            print("Loading TrOCR model (microsoft/trocr-small-printed)...")
            self.processor = TrOCRProcessor.from_pretrained('microsoft/trocr-small-printed')
            self.model = VisionEncoderDecoderModel.from_pretrained('microsoft/trocr-small-printed')
            self.trocr_available = True
            print("✅ TrOCR loaded successfully!")
        except Exception as e:
            print(f"⚠️ TrOCR not available: {e}")
        
        # Try to load Tesseract (fallback)
        try:
            import pytesseract
            self.pytesseract = pytesseract
            # Test if tesseract is installed
            pytesseract.get_tesseract_version()
            self.tesseract_available = True
            print("✅ Tesseract OCR available as fallback")
        except:
            print("⚠️ Tesseract not installed")
            print("   Install with: sudo apt-get install tesseract-ocr")
    
    def extract_text_from_image(self, image_path: str) -> Dict:
        """Extract text from image using best available method"""
        
        if not os.path.exists(image_path):
            return {
                "success": False,
                "text": "",
                "method": "none",
                "error": "Image file not found"
            }
        
        # Try TrOCR first (best quality)
        if self.trocr_available:
            try:
                text = self._extract_with_trocr(image_path)
                return {
                    "success": True,
                    "text": text,
                    "method": "TrOCR (HuggingFace)",
                    "confidence": "high"
                }
            except Exception as e:
                print(f"⚠️ TrOCR failed: {e}, trying Tesseract...")
        
        # Fallback to Tesseract
        if self.tesseract_available:
            try:
                text = self._extract_with_tesseract(image_path)
                return {
                    "success": True,
                    "text": text,
                    "method": "Tesseract OCR",
                    "confidence": "medium"
                }
            except Exception as e:
                print(f"⚠️ Tesseract failed: {e}")
        
        # No OCR available
        return {
            "success": False,
            "text": "",
            "method": "none",
            "error": "No OCR engine available. Install TrOCR or Tesseract."
        }
    
    def _extract_with_trocr(self, image_path: str) -> str:
        """Extract text using TrOCR (Hugging Face Transformers)"""
        image = Image.open(image_path).convert("RGB")
        
        # Process image
        pixel_values = self.processor(image, return_tensors="pt").pixel_values
        
        # Generate text
        generated_ids = self.model.generate(pixel_values)
        generated_text = self.processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
        
        return generated_text
    
    def _extract_with_tesseract(self, image_path: str) -> str:
        """Extract text using Tesseract OCR"""
        image = Image.open(image_path)
        text = self.pytesseract.image_to_string(image)
        return text
    
    def is_available(self) -> bool:
        """Check if any OCR method is available"""
        return self.trocr_available or self.tesseract_available
    
    def get_method(self) -> str:
        """Get the available OCR method"""
        if self.trocr_available:
            return "TrOCR (HuggingFace)"
        elif self.tesseract_available:
            return "Tesseract"
        else:
            return "None"
