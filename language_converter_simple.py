"""
Simple Language Converter using googletrans (free Google Translate API)
Fast, no large model downloads required
"""
from typing import Dict, List
import re

class SimpleLanguageConverter:
    """Convert resume content between languages using Google Translate"""
    
    SUPPORTED_LANGUAGES = {
        'en': 'English', 'fr': 'French', 'de': 'German', 'es': 'Spanish',
        'it': 'Italian', 'pt': 'Portuguese', 'nl': 'Dutch', 'ru': 'Russian',
        'zh-cn': 'Chinese', 'ja': 'Japanese', 'ko': 'Korean', 'ar': 'Arabic',
        'hi': 'Hindi', 'ta': 'Tamil', 'te': 'Telugu', 'bn': 'Bengali', 'mr': 'Marathi'
    }
    
    def __init__(self):
        self.translator = None
        self.available = False
        
        try:
            from googletrans import Translator
            self.translator = Translator()
            self.available = True
            print("✅ Google Translate initialized - translation available!")
        except ImportError:
            print("⚠️ googletrans not installed")
            print("   Install with: pip install googletrans==4.0.0-rc1")
    
    def translate_text(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate text from source to target language"""
        
        if source_lang == target_lang:
            return text
        
        if not self.available or not text.strip():
            return text
        
        try:
            # Handle Chinese language code
            if target_lang == 'zh':
                target_lang = 'zh-cn'
            if source_lang == 'zh':
                source_lang = 'zh-cn'
            
            # Translate
            result = self.translator.translate(text, src=source_lang, dest=target_lang)
            return result.text if result else text
            
        except Exception as e:
            print(f"⚠️ Translation failed: {e}")
            return text
    
    def translate_resume_structure(
        self,
        resume_structure: Dict,
        source_lang: str,
        target_lang: str,
        preserve_sections: List[str] = None
    ) -> Dict:
        """Translate entire resume while preserving structure"""
        
        if source_lang == target_lang:
            return resume_structure
        
        if preserve_sections is None:
            preserve_sections = []
        
        translated_structure = {
            'header': [],
            'sections': []
        }
        
        print(f"\n🌐 Translating resume from {self.SUPPORTED_LANGUAGES.get(source_lang, source_lang)} "
              f"to {self.SUPPORTED_LANGUAGES.get(target_lang, target_lang)}...")
        
        # Translate header (keep name and contact info)
        for i, header_line in enumerate(resume_structure.get('header', [])):
            if i == 0:  # Name - keep it
                translated_structure['header'].append(header_line)
            elif '@' in header_line or any(c.isdigit() for c in header_line):  # Contact
                translated_structure['header'].append(header_line)
            else:  # Job titles, etc.
                translated = self.translate_text(header_line, source_lang, target_lang)
                translated_structure['header'].append(translated)
        
        # Translate sections
        for section in resume_structure.get('sections', []):
            heading = section['heading']
            content = section['content']
            
            # Translate heading and content
            translated_heading = self.translate_text(heading, source_lang, target_lang)
            translated_content = self.translate_text(content, source_lang, target_lang)
            
            translated_structure['sections'].append({
                'heading': translated_heading,
                'content': translated_content
            })
            print(f"   Translated: {heading} → {translated_heading}")
        
        print("✅ Translation complete!")
        return translated_structure
    
    def is_available(self) -> bool:
        """Check if translation is available"""
        return self.available
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get list of supported languages"""
        return self.SUPPORTED_LANGUAGES.copy()
