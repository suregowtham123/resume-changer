"""
Word Document Exporter
Generate .docx resume files
"""
from pathlib import Path
from typing import Dict
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

class WordExporter:
    """Export resume to Word document"""
    
    def __init__(self):
        print("Word Exporter initialized")
    
    def generate_docx(self, content: str, output_path: str, structure: Dict = None) -> bool:
        """
        Generate Word document from resume content
        
        Args:
            content: Resume text content
            output_path: Path to save .docx file
            structure: Optional structure dict with sections
        
        Returns:
            Success boolean
        """
        try:
            doc = Document()
            
            # Set margins
            sections = doc.sections
            for section in sections:
                section.top_margin = Inches(0.5)
                section.bottom_margin = Inches(0.5)
                section.left_margin = Inches(0.75)
                section.right_margin = Inches(0.75)
            
            lines = content.split('\n')
            is_first_line = True
            is_header = True
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Skip TARGET ROLE line
                if line.startswith('TARGET ROLE:'):
                    continue
                
                line_upper = line.upper()
                
                # Clean line - ensure proper spacing
                import re
                line = re.sub(r'\s+', ' ', line)  # Multiple spaces to single space
                
                # Check if section header - ONLY bold these
                if self._is_section_header(line_upper):
                    is_header = False
                    # Add section heading - ONLY place with bold
                    heading = doc.add_paragraph()
                    heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    run = heading.add_run(line.upper())
                    run.font.size = Pt(12)
                    run.font.bold = True  # Only headers are bold
                    run.font.color.rgb = RGBColor(44, 62, 80)  # Dark blue
                    heading.space_after = Pt(8)
                    heading.space_before = Pt(12)
                
                # First line is name
                elif is_first_line and is_header:
                    name_para = doc.add_paragraph()
                    name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    run = name_para.add_run(line)
                    run.font.size = Pt(18)
                    run.font.bold = True
                    name_para.space_after = Pt(6)
                    is_first_line = False
                
                # Contact info
                elif is_header and ('@' in line or any(char.isdigit() for char in line)):
                    contact_para = doc.add_paragraph()
                    contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    run = contact_para.add_run(line)
                    run.font.size = Pt(10)
                    run.font.color.rgb = RGBColor(85, 85, 85)  # Gray
                    contact_para.space_after = Pt(4)
                
                # Regular content - NO BOLD, NO HIGHLIGHTING
                else:
                    is_header = False
                    para = doc.add_paragraph()
                    # Check if bullet point
                    if line.startswith('•') or line.startswith('-') or line.startswith('*'):
                        para.paragraph_format.left_indent = Pt(20)
                        para.paragraph_format.first_line_indent = Pt(-10)
                    
                    run = para.add_run(line)
                    run.font.size = Pt(10)
                    run.font.name = 'Calibri'
                    run.font.color.rgb = RGBColor(0, 0, 0)  # Black text
                    # NO BOLD - regular text should not be bold
                    para.space_after = Pt(6)
                    para.space_before = Pt(2)
            
            # Save document
            doc.save(output_path)
            print(f"✅ Word document saved: {output_path}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to generate Word document: {e}")
            return False
    
    def _is_section_header(self, line: str) -> bool:
        """Check if line is a section header - EXACT match only"""
        headers = [
            'SUMMARY', 'PROFESSIONAL SUMMARY', 'OBJECTIVE', 'CAREER OBJECTIVE', 'PROFILE',
            'EXPERIENCE', 'WORK EXPERIENCE', 'PROFESSIONAL EXPERIENCE', 'EMPLOYMENT HISTORY', 'EMPLOYMENT',
            'EDUCATION', 'ACADEMIC BACKGROUND', 'ACADEMIC', 'QUALIFICATIONS',
            'SKILLS', 'TECHNICAL SKILLS', 'CORE COMPETENCIES', 'CORE SKILLS', 'COMPETENCIES',
            'PROJECTS', 'KEY PROJECTS', 'PERSONAL PROJECTS',
            'CERTIFICATIONS', 'CERTIFICATES', 'ACHIEVEMENTS', 'AWARDS'
        ]
        # Exact match - line must be exactly one of these headers
        return line.strip() in headers
