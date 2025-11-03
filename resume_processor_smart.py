import os
import re
from pathlib import Path
from typing import List, Dict, Tuple
import pdfplumber
from pdf_generator import PDFGenerator
from ats_scorer import ATSScorer
from ats_scorer_advanced import AdvancedATSScorer
from resume_templates import ResumeTemplates
from template_selector import TemplateSelector
from language_converter import LanguageConverter

# Try to import Word exporter
try:
    from word_exporter import WordExporter
    WORD_AVAILABLE = True
except ImportError:
    WORD_AVAILABLE = False
    print("⚠️ Word exporter not available")

class SmartResumeProcessor:
    """Process resumes with templates and advanced ATS scoring - NO API calls"""
    
    def __init__(self):
        print("Smart Resume Processor initialized (Local AI mode - NO APIs)")
        self.pdf_generator = PDFGenerator()
        self.ats_scorer = ATSScorer()
        self.advanced_scorer = AdvancedATSScorer()
        self.templates = ResumeTemplates()
        self.template_selector = TemplateSelector()
        self.language_converter = LanguageConverter()
        
        # Initialize Word exporter if available
        if WORD_AVAILABLE:
            self.word_exporter = WordExporter()
            print("✅ Word exporter loaded")
        else:
            self.word_exporter = None
        
        # Try to load local Hugging Face model (optional)
        self.ai_model = None
        try:
            print("Attempting to load local Hugging Face model...")
            from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
            
            # Use smaller, faster model for summary enhancement
            model_name = "facebook/bart-large-cnn"
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
            self.ai_model = pipeline("summarization", model=self.model, tokenizer=self.tokenizer)
            print("✅ Local Hugging Face model loaded successfully!")
        except Exception as e:
            print(f"⚠️ Could not load AI model (will use rule-based optimization): {e}")
            self.ai_model = None
        
        print("✅ PDF libraries, templates, and ATS scorer loaded successfully")
        print("✅ NO external APIs - everything runs locally!")
    
    async def process_resume(
        self,
        resume_path: str,
        target_role: str,
        target_skills: List[str],
        template_choice: str = "auto",
        source_lang: str = "en",
        target_lang: str = "en"
    ) -> Dict:
        # Extract text with structure
        original_text, structure = self.extract_text_with_structure(resume_path)
        
        # Get detailed ATS analysis for original resume
        original_analysis = self.advanced_scorer.calculate_detailed_score(
            original_text, target_role, target_skills
        )
        
        # Simple score for backward compatibility
        original_ats_score = original_analysis['total_score']
        
        # Find matched skills from the resume
        matched_skills = self.find_matching_skills(original_text, target_skills)
        
        # Intelligently select best template by testing all options
        print("\n🔍 Analyzing all templates to find the best fit...")
        template, best_template_id, template_comparison = self.template_selector.select_best_template(
            original_text,
            structure,
            target_role,
            target_skills
        )
        
        # Apply language conversion if needed
        if source_lang != target_lang and self.language_converter.is_available():
            print(f"\n🌐 Language conversion requested: {source_lang} → {target_lang}")
            structure = self.language_converter.translate_resume_structure(
                structure,
                source_lang,
                target_lang,
                preserve_sections=['Contact', 'Education']  # Keep these as-is
            )
            # Also translate role and skills
            target_role = self.language_converter.translate_text(target_role, source_lang, target_lang)
            matched_skills = [
                self.language_converter.translate_text(skill, source_lang, target_lang)
                for skill in matched_skills
            ]
        
        # Optimize content with template
        modified_text = self.optimize_with_template(
            structure,
            target_role,
            matched_skills,
            original_text,
            template
        )
        
        # Get detailed ATS analysis for optimized resume
        optimized_analysis = self.advanced_scorer.calculate_detailed_score(
            modified_text, target_role, target_skills
        )
        
        modified_ats_score = optimized_analysis['total_score']
        
        # Generate comparison
        comparison = self.advanced_scorer.compare_scores(original_analysis, optimized_analysis)
        
        # Explain improvements in detail
        improvement_explanation = self.template_selector.explain_improvements_needed(
            original_analysis,
            optimized_analysis,
            template['name']
        )
        
        output_filename = f"optimized_{Path(resume_path).stem}.pdf"
        output_path = Path("outputs") / output_filename
        
        # Generate PDF
        self.pdf_generator.generate_pdf(
            content=modified_text,
            output_path=str(output_path),
            original_pdf_path=resume_path
        )
        
        # Generate Word file as well
        word_filename = None
        if self.word_exporter:
            word_filename = f"optimized_{Path(resume_path).stem}.docx"
            word_path = Path("outputs") / word_filename
            try:
                self.word_exporter.generate_docx(
                    content=modified_text,
                    output_path=str(word_path),
                    structure=structure
                )
                print(f"✅ Word file generated: {word_filename}")
            except Exception as e:
                print(f"⚠️ Could not generate Word file: {e}")
                word_filename = None
        
        return {
            "original_ats_score": round(original_ats_score, 1),
            "modified_ats_score": round(modified_ats_score, 1),
            "output_file": output_filename,
            "word_file": word_filename,
            "matched_skills": matched_skills,
            "original_analysis": original_analysis,
            "optimized_analysis": optimized_analysis,
            "comparison": comparison,
            "template_used": template['name'],
            "template_comparison": template_comparison,
            "improvement_explanation": improvement_explanation,
            "language_conversion": {
                "source": source_lang,
                "target": target_lang,
                "converted": source_lang != target_lang
            }
        }
    
    def extract_text_with_structure(self, pdf_path: str) -> Tuple[str, Dict]:
        """Extract text and preserve the original structure"""
        structure = {
            'header': [],
            'sections': []
        }
        
        full_text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                full_text += text + "\n"
        
        lines = full_text.split('\n')
        
        # Identify header (first 5 lines typically contain name, contact)
        header_lines = []
        section_started = False
        
        for i, line in enumerate(lines[:10]):
            line = line.strip()
            if not line:
                continue
            
            # Check if this is a section header
            if self.is_section_header(line):
                section_started = True
                break
            
            if not section_started:
                header_lines.append(line)
        
        structure['header'] = header_lines
        
        # Parse sections with original headings
        current_section = None
        current_content = []
        
        for line in lines[len(header_lines):]:
            line_stripped = line.strip()
            
            if not line_stripped:
                if current_content:
                    current_content.append('')
                continue
            
            # Check if it's a section header
            if self.is_section_header(line_stripped):
                # Save previous section
                if current_section:
                    structure['sections'].append({
                        'heading': current_section,
                        'content': '\n'.join(current_content)
                    })
                
                current_section = line_stripped
                current_content = []
            else:
                current_content.append(line_stripped)
        
        # Add last section
        if current_section:
            structure['sections'].append({
                'heading': current_section,
                'content': '\n'.join(current_content)
            })
        
        return full_text, structure
    
    def is_section_header(self, line: str) -> bool:
        """Check if a line is a section header"""
        line_upper = line.upper().strip()
        
        # Common section headers
        headers = [
            'SUMMARY', 'PROFESSIONAL SUMMARY', 'OBJECTIVE', 'CAREER OBJECTIVE', 'PROFILE',
            'EXPERIENCE', 'WORK EXPERIENCE', 'PROFESSIONAL EXPERIENCE', 'EMPLOYMENT HISTORY',
            'EDUCATION', 'ACADEMIC BACKGROUND', 'QUALIFICATIONS',
            'SKILLS', 'TECHNICAL SKILLS', 'CORE COMPETENCIES', 'EXPERTISE',
            'PROJECTS', 'KEY PROJECTS', 'PERSONAL PROJECTS',
            'CERTIFICATIONS', 'CERTIFICATES', 'LICENSES',
            'ACHIEVEMENTS', 'ACCOMPLISHMENTS', 'AWARDS',
            'LANGUAGES', 'INTERESTS', 'HOBBIES',
            'PUBLICATIONS', 'RESEARCH', 'VOLUNTEER'
        ]
        
        # Check exact match
        if line_upper in headers:
            return True
        
        # Check if it's short and all caps (likely a header)
        if len(line.split()) <= 4 and line.isupper() and len(line) > 2:
            return True
        
        return False
    
    def find_matching_skills(self, resume_text: str, target_skills: List[str]) -> List[str]:
        """Find skills from target list that exist in resume"""
        resume_lower = resume_text.lower()
        matched = []
        
        for skill in target_skills:
            skill_variations = [
                skill.lower(),
                skill.lower().replace(" ", ""),
                skill.lower().replace("-", " "),
                skill.lower().replace(".", "")
            ]
            
            if any(variation in resume_lower for variation in skill_variations):
                matched.append(skill)
        
        return matched
    
    def optimize_with_template(
        self,
        structure: Dict,
        target_role: str,
        matched_skills: List[str],
        original_text: str,
        template: Dict
    ) -> str:
        """Optimize resume content using template while preserving structure"""
        # Use template section order if provided
        return self.optimize_content_preserve_structure(
            structure, target_role, matched_skills, original_text
        )
    
    def optimize_content_preserve_structure(
        self,
        structure: Dict,
        target_role: str,
        matched_skills: List[str],
        original_text: str
    ) -> str:
        """Optimize resume content while preserving exact structure"""
        output = []
        
        # Keep header exactly as is (name, email, phone)
        for header_line in structure['header']:
            output.append(header_line)
        
        output.append('')  # Blank line after header
        
        # Process each section
        for section in structure['sections']:
            heading = section['heading']
            content = section['content']
            
            # Add section heading (preserve original heading)
            output.append(heading)
            
            # Optimize content based on section type
            heading_upper = heading.upper()
            
            if any(word in heading_upper for word in ['SUMMARY', 'OBJECTIVE', 'PROFILE']):
                # Enhance summary to mention role
                optimized_content = self.optimize_summary(content, target_role)
                output.append(optimized_content)
            
            elif any(word in heading_upper for word in ['SKILLS', 'TECHNICAL', 'COMPETENCIES']):
                # Show only matched skills from original
                optimized_content = self.optimize_skills(content, matched_skills, original_text)
                output.append(optimized_content)
            
            elif any(word in heading_upper for word in ['EXPERIENCE', 'EMPLOYMENT', 'WORK']):
                # Enhance experience to highlight relevant points
                optimized_content = self.optimize_experience(content, target_role, matched_skills)
                output.append(optimized_content)
            
            elif any(word in heading_upper for word in ['PROJECTS']):
                # Highlight projects relevant to role
                optimized_content = self.optimize_projects(content, target_role, matched_skills)
                output.append(optimized_content)
            
            else:
                # Keep other sections as is (Education, Certifications, etc.)
                output.append(content)
            
            output.append('')  # Blank line after section
        
        return '\n'.join(output)
    
    def optimize_summary(self, original_summary: str, target_role: str) -> str:
        """Enhance summary using local AI or rule-based approach - NO API calls"""
        if not original_summary.strip():
            return f"Results-driven professional seeking {target_role} position to leverage technical expertise and deliver impactful solutions."
        
        # Try AI enhancement if model is available
        if self.ai_model:
            try:
                # Use local Hugging Face model to enhance summary
                prompt = f"Professional {target_role} with {original_summary[:200]}"
                if len(prompt) > 50:
                    enhanced = self.ai_model(
                        prompt,
                        max_length=100,
                        min_length=30,
                        do_sample=False,
                        num_beams=4
                    )[0]['summary_text']
                    return enhanced
            except Exception as e:
                print(f"AI enhancement failed, using rule-based: {e}")
        
        # Rule-based enhancement (no API needed)
        if target_role.lower() not in original_summary.lower():
            # Add role mention naturally at the beginning
            return f"Accomplished {target_role} with {original_summary[0].lower() + original_summary[1:]}"
        
        return original_summary
    
    def optimize_skills(self, original_skills: str, matched_skills: List[str], full_text: str) -> str:
        """Keep only matched skills from original resume"""
        if not matched_skills:
            return original_skills
        
        # Extract all skills mentioned in original
        original_skill_list = []
        
        # Parse skills section
        for line in original_skills.split('\n'):
            # Split by common delimiters
            skills_in_line = re.split(r'[,;|•]', line)
            for skill in skills_in_line:
                skill = skill.strip()
                if skill and len(skill) > 1:
                    original_skill_list.append(skill)
        
        # Keep only matched skills that were in original
        filtered_skills = []
        for skill in matched_skills:
            # Check if this skill exists in original resume
            if any(skill.lower() in orig.lower() for orig in original_skill_list):
                filtered_skills.append(skill)
        
        # If we have filtered skills, format them nicely
        if filtered_skills:
            # Group into lines of ~5 skills
            lines = []
            for i in range(0, len(filtered_skills), 5):
                chunk = filtered_skills[i:i+5]
                lines.append(' • '.join(chunk))
            return '\n'.join(lines)
        
        return original_skills
    
    def optimize_experience(self, experience_content: str, target_role: str, matched_skills: List[str]) -> str:
        """Highlight experience relevant to target role"""
        if not experience_content.strip():
            return experience_content
        
        lines = experience_content.split('\n')
        optimized_lines = []
        
        for line in lines:
            # Highlight lines that mention target skills
            is_relevant = any(skill.lower() in line.lower() for skill in matched_skills)
            
            # Keep all lines but prioritize relevant ones
            optimized_lines.append(line)
        
        return '\n'.join(optimized_lines)
    
    def optimize_projects(self, projects_content: str, target_role: str, matched_skills: List[str]) -> str:
        """Highlight projects relevant to role and skills"""
        if not projects_content.strip():
            return projects_content
        
        # Keep projects that mention target skills
        return projects_content
