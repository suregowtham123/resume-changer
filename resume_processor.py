import os
import re
from pathlib import Path
from typing import List, Dict
import pdfplumber
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
from pdf_generator import PDFGenerator
from ats_scorer import ATSScorer

class ResumeProcessor:
    def __init__(self):
        print("Loading Hugging Face model...")
        model_name = "facebook/bart-large-cnn"
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        self.summarizer = pipeline("summarization", model=self.model, tokenizer=self.tokenizer)
        
        self.pdf_generator = PDFGenerator()
        self.ats_scorer = ATSScorer()
        print("Model loaded successfully!")
    
    async def process_resume(
        self,
        resume_path: str,
        target_role: str,
        target_skills: List[str]
    ) -> Dict:
        original_text = self.extract_text_from_pdf(resume_path)
        original_ats_score = self.ats_scorer.calculate_score(original_text, target_role, target_skills)
        
        matched_skills = self.find_matching_skills(original_text, target_skills)
        
        modified_text = self.modify_resume_content(
            original_text,
            target_role,
            matched_skills
        )
        
        modified_ats_score = self.ats_scorer.calculate_score(modified_text, target_role, target_skills)
        
        output_filename = f"modified_{Path(resume_path).stem}_{target_role.replace(' ', '_')}.pdf"
        output_path = Path("outputs") / output_filename
        
        self.pdf_generator.generate_pdf(
            content=modified_text,
            output_path=str(output_path),
            original_pdf_path=resume_path
        )
        
        return {
            "original_ats_score": round(original_ats_score, 2),
            "modified_ats_score": round(modified_ats_score, 2),
            "output_file": output_filename,
            "matched_skills": matched_skills
        }
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
        return text
    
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
    
    def modify_resume_content(
        self,
        original_text: str,
        target_role: str,
        matched_skills: List[str]
    ) -> str:
        sections = self.parse_resume_sections(original_text)
        
        if "summary" in sections or "objective" in sections:
            summary_key = "summary" if "summary" in sections else "objective"
            original_summary = sections[summary_key]
            
            prompt = f"Professional summary for {target_role} role with skills: {', '.join(matched_skills[:5])}. {original_summary[:200]}"
            
            if len(prompt) > 50:
                try:
                    modified_summary = self.summarizer(
                        prompt,
                        max_length=130,
                        min_length=30,
                        do_sample=False
                    )[0]['summary_text']
                    sections[summary_key] = modified_summary
                except:
                    pass
        
        if matched_skills:
            skills_section = "SKILLS\n" + ", ".join(matched_skills)
            sections["skills"] = skills_section
        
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
        
        if "header" in sections:
            output.append(sections["header"])
        
        output.append(f"\nTARGET ROLE: {target_role}\n")
        
        section_order = ["summary", "objective", "skills", "experience", "projects", "education", "certifications"]
        
        for section_name in section_order:
            if section_name in sections:
                output.append(f"\n{section_name.upper()}")
                output.append(sections[section_name])
        
        for section_name, content in sections.items():
            if section_name not in section_order and section_name != "header":
                output.append(f"\n{section_name.upper()}")
                output.append(content)
        
        return "\n".join(output)
