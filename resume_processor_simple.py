import os
import re
from pathlib import Path
from typing import List, Dict

class ResumeProcessor:
    """Simplified resume processor without AI dependencies"""
    
    def __init__(self):
        print("Resume Processor initialized (simplified mode)")
        try:
            import pdfplumber
            from pdf_generator import PDFGenerator
            from ats_scorer import ATSScorer
            self.pdf_available = True
            self.pdf_generator = PDFGenerator()
            self.ats_scorer = ATSScorer()
            print("PDF libraries loaded successfully")
        except ImportError as e:
            print(f"PDF libraries not available: {e}, using text-only mode")
            self.pdf_available = False
    
    async def process_resume(
        self,
        resume_path: str,
        target_role: str,
        target_skills: List[str]
    ) -> Dict:
        try:
            original_text = self.extract_text_from_pdf(resume_path)
        except:
            # Fallback: return error
            return {
                "original_ats_score": 0,
                "modified_ats_score": 0,
                "output_file": "",
                "matched_skills": [],
                "error": "Could not process PDF. Please ensure all dependencies are installed."
            }
        
        if self.pdf_available:
            original_ats_score = self.ats_scorer.calculate_score(original_text, target_role, target_skills)
        else:
            original_ats_score = self.simple_score(original_text, target_role, target_skills)
        
        matched_skills = self.find_matching_skills(original_text, target_skills)
        
        # Simple text modification without AI
        modified_text = self.modify_resume_content_simple(
            original_text,
            target_role,
            matched_skills
        )
        
        if self.pdf_available:
            modified_ats_score = self.ats_scorer.calculate_score(modified_text, target_role, target_skills)
        else:
            modified_ats_score = self.simple_score(modified_text, target_role, target_skills)
        
        output_filename = f"modified_{Path(resume_path).stem}_{target_role.replace(' ', '_')}.pdf"
        output_path = Path("outputs") / output_filename
        
        if self.pdf_available:
            try:
                self.pdf_generator.generate_pdf(
                    content=modified_text,
                    output_path=str(output_path),
                    original_pdf_path=resume_path
                )
            except:
                # Write as text file if PDF generation fails
                with open(str(output_path).replace('.pdf', '.txt'), 'w') as f:
                    f.write(modified_text)
                output_filename = output_filename.replace('.pdf', '.txt')
        
        return {
            "original_ats_score": round(original_ats_score, 2),
            "modified_ats_score": round(modified_ats_score, 2),
            "output_file": output_filename,
            "matched_skills": matched_skills
        }
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        if self.pdf_available:
            import pdfplumber
            text = ""
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() + "\n"
            return text
        else:
            raise ImportError("pdfplumber not available")
    
    def find_matching_skills(self, resume_text: str, target_skills: List[str]) -> List[str]:
        resume_lower = resume_text.lower()
        matched = []
        
        for skill in target_skills:
            skill_variations = [
                skill.lower(),
                skill.lower().replace(" ", ""),
                skill.lower().replace("-", " ")
            ]
            
            if any(variation in resume_lower for variation in skill_variations):
                matched.append(skill)
        
        return matched
    
    def modify_resume_content_simple(
        self,
        original_text: str,
        target_role: str,
        matched_skills: List[str]
    ) -> str:
        """Simple text modification without AI"""
        sections = self.parse_resume_sections(original_text)
        
        # Enhance summary/objective to mention target role naturally
        if "summary" in sections or "objective" in sections:
            summary_key = "summary" if "summary" in sections else "objective"
            original_summary = sections[summary_key].strip()
            
            # Only enhance if it doesn't already mention the role
            if target_role.lower() not in original_summary.lower():
                # Add role mention naturally at the beginning
                enhanced_summary = f"Results-driven {target_role} with {original_summary[0].lower() + original_summary[1:]}"
            else:
                enhanced_summary = original_summary
            
            sections[summary_key] = enhanced_summary
        else:
            # Create a professional summary if none exists
            sections["summary"] = f"Motivated {target_role} with strong expertise in {', '.join(matched_skills[:3]) if matched_skills else 'multiple technologies'}. Seeking to leverage skills and experience to drive success."
        
        # Update skills section with matched skills only
        if matched_skills:
            sections["skills"] = ", ".join(matched_skills)
        
        modified_text = self.reconstruct_resume(sections, target_role)
        return modified_text
    
    def parse_resume_sections(self, text: str) -> Dict[str, str]:
        sections = {}
        common_headers = [
            r"(SUMMARY|PROFESSIONAL SUMMARY|OBJECTIVE|CAREER OBJECTIVE)",
            r"(EXPERIENCE|WORK EXPERIENCE|PROFESSIONAL EXPERIENCE)",
            r"(EDUCATION|ACADEMIC BACKGROUND)",
            r"(SKILLS|TECHNICAL SKILLS|CORE COMPETENCIES)",
            r"(PROJECTS|KEY PROJECTS)",
            r"(CERTIFICATIONS|CERTIFICATES)"
        ]
        
        lines = text.split("\n")
        current_section = "header"
        current_content = []
        
        for line in lines:
            line_upper = line.strip().upper()
            is_header = False
            
            for header_pattern in common_headers:
                if re.match(header_pattern, line_upper):
                    if current_content:
                        sections[current_section] = "\n".join(current_content)
                    current_section = line_upper.lower().split()[0]
                    current_content = []
                    is_header = True
                    break
            
            if not is_header:
                current_content.append(line)
        
        if current_content:
            sections[current_section] = "\n".join(current_content)
        
        return sections
    
    def reconstruct_resume(self, sections: Dict[str, str], target_role: str) -> str:
        output = []
        
        # Add header (name and contact info) without any extra formatting
        if "header" in sections:
            header_content = sections["header"].strip()
            output.append(header_content)
        
        # Add sections in professional order without repeating section names
        section_order = ["summary", "objective", "skills", "experience", "projects", "education", "certifications"]
        
        for section_name in section_order:
            if section_name in sections:
                content = sections[section_name].strip()
                # Only add section header if content doesn't already have it
                if not content.upper().startswith(section_name.upper()):
                    output.append(f"\n{section_name.upper()}")
                output.append(content)
        
        # Add any remaining sections
        for section_name, content in sections.items():
            if section_name not in section_order and section_name != "header":
                content = content.strip()
                if not content.upper().startswith(section_name.upper()):
                    output.append(f"\n{section_name.upper()}")
                output.append(content)
        
        return "\n".join(output)
    
    def simple_score(self, text: str, role: str, skills: List[str]) -> float:
        """Simple ATS scoring without external dependencies"""
        score = 0.0
        text_lower = text.lower()
        role_lower = role.lower()
        
        # Role matching (30 points)
        if role_lower in text_lower:
            score += 30
        
        # Skills matching (40 points)
        matched = sum(1 for skill in skills if skill.lower() in text_lower)
        if skills:
            score += (matched / len(skills)) * 40
        
        # Length score (20 points)
        word_count = len(text.split())
        if 300 <= word_count <= 800:
            score += 20
        elif 200 <= word_count < 300 or 800 < word_count <= 1000:
            score += 10
        
        # Formatting score (10 points)
        if any(keyword in text_lower for keyword in ['experience', 'education', 'skills']):
            score += 10
        
        return min(score, 100.0)
