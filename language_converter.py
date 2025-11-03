"""
Multilingual Language Converter
Converts resume content between languages using Hugging Face MarianMT models
NO external APIs - 100% local processing
"""
from typing import Dict, List, Optional, Tuple
import re

class LanguageConverter:
    """Convert resume content between multiple languages using local models"""
    
    # Available language pairs
    SUPPORTED_LANGUAGES = {
        'en': 'English',
        'fr': 'French',
        'de': 'German',
        'es': 'Spanish',
        'it': 'Italian',
        'pt': 'Portuguese',
        'nl': 'Dutch',
        'ru': 'Russian',
        'zh': 'Chinese',
        'ja': 'Japanese',
        'ko': 'Korean',
        'ar': 'Arabic',
        'hi': 'Hindi',
        'ta': 'Tamil',
        'te': 'Telugu',
        'bn': 'Bengali',
        'mr': 'Marathi'
    }
    
    def __init__(self):
        print("Language Converter initialized (Local MarianMT models)")
        self.translation_model = None
        self.translation_tokenizer = None
        self.current_lang_pair = None
        
        # Try to load translation libraries
        try:
            from transformers import MarianMTModel, MarianTokenizer
            self.MarianMTModel = MarianMTModel
            self.MarianTokenizer = MarianTokenizer
            self.available = True
            print("✅ Translation models available (will load on demand)")
        except ImportError:
            print("⚠️ transformers not installed - translation unavailable")
            print("   Install with: pip install transformers torch sentencepiece")
            self.available = False
    
    def detect_language(self, text: str) -> str:
        """Auto-detect source language (optional)"""
        try:
            import langdetect
            detected = langdetect.detect(text)
            return detected if detected in self.SUPPORTED_LANGUAGES else 'en'
        except:
            # If langdetect not available, assume English
            return 'en'
    
    def get_model_name(self, source_lang: str, target_lang: str) -> str:
        """Get the appropriate MarianMT model name"""
        # MarianMT uses language group codes
        # Map to appropriate model
        
        # For major European languages, use direct models
        if source_lang == 'en':
            # English to other languages
            model_map = {
                'fr': 'en-fr', 'de': 'en-de', 'es': 'en-es',
                'it': 'en-it', 'pt': 'en-roa', 'nl': 'en-nl',
                'ru': 'en-ru', 'zh': 'en-zh', 'ja': 'en-jap',
                'ar': 'en-ar', 'hi': 'en-hi', 'ta': 'en-dra',
                'te': 'en-dra', 'bn': 'en-bn', 'mr': 'en-mr'
            }
            pair = model_map.get(target_lang, f'en-{target_lang}')
        elif target_lang == 'en':
            # Other languages to English
            model_map = {
                'fr': 'fr-en', 'de': 'de-en', 'es': 'es-en',
                'it': 'it-en', 'pt': 'roa-en', 'nl': 'nl-en',
                'ru': 'ru-en', 'zh': 'zh-en', 'ja': 'jap-en',
                'ar': 'ar-en', 'hi': 'hi-en', 'ta': 'dra-en',
                'te': 'dra-en', 'bn': 'bn-en', 'mr': 'mr-en'
            }
            pair = model_map.get(source_lang, f'{source_lang}-en')
        else:
            # For other pairs, go through English (two-step translation)
            return None  # Will use two-step translation
        
        return f"Helsinki-NLP/opus-mt-{pair}"
    
    def load_translation_model(self, source_lang: str, target_lang: str) -> bool:
        """Load the translation model for specified language pair"""
        if not self.available:
            return False
        
        lang_pair = f"{source_lang}-{target_lang}"
        
        # If already loaded for this pair, return
        if self.current_lang_pair == lang_pair and self.translation_model:
            return True
        
        try:
            model_name = self.get_model_name(source_lang, target_lang)
            
            if not model_name:
                print(f"⚠️ No direct model for {source_lang}→{target_lang}, will use two-step")
                return False
            
            print(f"📥 Loading translation model: {model_name}")
            print("   (First time will download ~300MB, then cached locally)")
            
            self.translation_tokenizer = self.MarianTokenizer.from_pretrained(model_name)
            self.translation_model = self.MarianMTModel.from_pretrained(model_name)
            self.current_lang_pair = lang_pair
            
            print(f"✅ Translation model loaded: {source_lang}→{target_lang}")
            return True
            
        except Exception as e:
            print(f"❌ Could not load model {model_name}: {e}")
            return False
    
    def translate_text(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate text from source to target language"""
        
        if source_lang == target_lang:
            return text  # No translation needed
        
        if not self.available:
            print("⚠️ Translation not available - returning original text")
            return text
        
        # Load model for this language pair
        if not self.load_translation_model(source_lang, target_lang):
            # Try two-step translation through English
            if source_lang != 'en' and target_lang != 'en':
                print(f"Using two-step translation: {source_lang}→en→{target_lang}")
                intermediate = self.translate_text(text, source_lang, 'en')
                return self.translate_text(intermediate, 'en', target_lang)
            else:
                return text
        
        try:
            # Split into chunks if text is too long
            max_length = 512
            if len(text) > max_length:
                return self._translate_long_text(text, max_length)
            
            # Tokenize and translate
            inputs = self.translation_tokenizer(text, return_tensors="pt", padding=True)
            translated_tokens = self.translation_model.generate(**inputs)
            translated_text = self.translation_tokenizer.decode(
                translated_tokens[0], 
                skip_special_tokens=True
            )
            
            return translated_text
            
        except Exception as e:
            print(f"❌ Translation failed: {e}")
            return text
    
    def _translate_long_text(self, text: str, max_length: int) -> str:
        """Translate long text by splitting into chunks"""
        # Split by sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        translated_parts = []
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) < max_length:
                current_chunk += sentence + " "
            else:
                # Translate current chunk
                if current_chunk:
                    inputs = self.translation_tokenizer(
                        current_chunk.strip(), 
                        return_tensors="pt", 
                        padding=True
                    )
                    translated_tokens = self.translation_model.generate(**inputs)
                    translated = self.translation_tokenizer.decode(
                        translated_tokens[0], 
                        skip_special_tokens=True
                    )
                    translated_parts.append(translated)
                
                current_chunk = sentence + " "
        
        # Translate remaining chunk
        if current_chunk:
            inputs = self.translation_tokenizer(
                current_chunk.strip(), 
                return_tensors="pt", 
                padding=True
            )
            translated_tokens = self.translation_model.generate(**inputs)
            translated = self.translation_tokenizer.decode(
                translated_tokens[0], 
                skip_special_tokens=True
            )
            translated_parts.append(translated)
        
        return " ".join(translated_parts)
    
    def translate_resume_structure(
        self,
        resume_structure: Dict,
        source_lang: str,
        target_lang: str,
        preserve_sections: List[str] = None
    ) -> Dict:
        """
        Translate entire resume while preserving structure
        
        Args:
            resume_structure: Dict with 'header' and 'sections'
            source_lang: Source language code (e.g., 'en')
            target_lang: Target language code (e.g., 'fr')
            preserve_sections: List of section names to NOT translate (e.g., contact info)
        
        Returns:
            Translated resume structure
        """
        
        if preserve_sections is None:
            preserve_sections = []  # Email, phone numbers stay as-is
        
        translated_structure = {
            'header': [],
            'sections': []
        }
        
        print(f"\n🌐 Translating resume from {self.SUPPORTED_LANGUAGES.get(source_lang, source_lang)} "
              f"to {self.SUPPORTED_LANGUAGES.get(target_lang, target_lang)}...")
        
        # Translate header (name stays same, but titles can be translated)
        for i, header_line in enumerate(resume_structure.get('header', [])):
            # First line is usually name - keep it
            if i == 0:
                translated_structure['header'].append(header_line)
            # Contact info (email, phone) - keep as is
            elif '@' in header_line or any(char.isdigit() for char in header_line):
                translated_structure['header'].append(header_line)
            else:
                # Translate other header elements (like job titles)
                translated = self.translate_text(header_line, source_lang, target_lang)
                translated_structure['header'].append(translated)
        
        # Translate sections
        for section in resume_structure.get('sections', []):
            heading = section['heading']
            content = section['content']
            
            # Check if this section should be preserved
            should_preserve = any(
                preserve.lower() in heading.lower() 
                for preserve in preserve_sections
            )
            
            if should_preserve:
                # Keep as is
                translated_structure['sections'].append({
                    'heading': heading,
                    'content': content
                })
                print(f"   Preserved: {heading}")
            else:
                # Translate both heading and content
                translated_heading = self.translate_text(heading, source_lang, target_lang)
                translated_content = self.translate_text(content, source_lang, target_lang)
                
                translated_structure['sections'].append({
                    'heading': translated_heading,
                    'content': translated_content
                })
                print(f"   Translated: {heading} → {translated_heading}")
        
        print("✅ Translation complete!")
        return translated_structure
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get list of supported languages"""
        return self.SUPPORTED_LANGUAGES.copy()
    
    def is_available(self) -> bool:
        """Check if translation is available"""
        return self.available
    
    def get_language_pairs(self) -> List[Dict[str, str]]:
        """Get list of available language pairs"""
        pairs = []
        
        # Most common pairs (through English)
        for lang_code, lang_name in self.SUPPORTED_LANGUAGES.items():
            if lang_code != 'en':
                pairs.append({
                    'from': 'en',
                    'to': lang_code,
                    'from_name': 'English',
                    'to_name': lang_name
                })
                pairs.append({
                    'from': lang_code,
                    'to': 'en',
                    'from_name': lang_name,
                    'to_name': 'English'
                })
        
        return pairs
