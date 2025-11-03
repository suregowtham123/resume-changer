"""
Voice Input Module
Converts speech to text using Whisper model
"""
import os
from pathlib import Path
from typing import Optional

class VoiceInputProcessor:
    """Process voice input and convert to text"""
    
    def __init__(self):
        self.model = None
        self.available = False
        
        print("Voice Input Processor initialized")
        
        # Try to load Whisper model
        try:
            import whisper
            print("📥 Loading Whisper model (first time ~150MB download)...")
            self.model = whisper.load_model("base")  # base model (~150MB)
            self.available = True
            print("✅ Whisper model loaded successfully!")
            print("   Supports 98 languages including:")
            print("   English, Hindi, Tamil, French, German, Spanish, etc.")
        except ImportError:
            print("⚠️ Whisper not installed")
            print("   Install with: pip install openai-whisper")
            self.available = False
        except Exception as e:
            print(f"⚠️ Could not load Whisper model: {e}")
            self.available = False
    
    def transcribe_audio(self, audio_file_path: str, language: Optional[str] = None) -> Dict:
        """
        Transcribe audio file to text
        
        Args:
            audio_file_path: Path to audio file (mp3, wav, m4a, etc.)
            language: Optional language code (e.g., 'en', 'hi', 'ta')
        
        Returns:
            Dict with transcribed text and metadata
        """
        if not self.available:
            return {
                "success": False,
                "text": "",
                "message": "Voice input not available. Install openai-whisper."
            }
        
        try:
            # Transcribe audio
            if language:
                result = self.model.transcribe(audio_file_path, language=language)
            else:
                result = self.model.transcribe(audio_file_path)
            
            return {
                "success": True,
                "text": result["text"],
                "language": result.get("language", "unknown"),
                "message": "Transcription successful"
            }
            
        except Exception as e:
            return {
                "success": False,
                "text": "",
                "message": f"Transcription failed: {str(e)}"
            }
    
    def is_available(self) -> bool:
        """Check if voice input is available"""
        return self.available
    
    def get_supported_languages(self) -> list:
        """Get list of supported languages"""
        # Whisper supports 98 languages
        return [
            {"code": "en", "name": "English"},
            {"code": "hi", "name": "Hindi"},
            {"code": "ta", "name": "Tamil"},
            {"code": "te", "name": "Telugu"},
            {"code": "bn", "name": "Bengali"},
            {"code": "mr", "name": "Marathi"},
            {"code": "fr", "name": "French"},
            {"code": "de", "name": "German"},
            {"code": "es", "name": "Spanish"},
            {"code": "it", "name": "Italian"},
            {"code": "pt", "name": "Portuguese"},
            {"code": "ru", "name": "Russian"},
            {"code": "zh", "name": "Chinese"},
            {"code": "ja", "name": "Japanese"},
            {"code": "ko", "name": "Korean"},
            {"code": "ar", "name": "Arabic"},
            # ... and 82 more languages
        ]
