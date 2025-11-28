"""
Professional Word Document Exporter with Beautiful Formatting
"""
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import re

class ProfessionalWordExporter:
    """Export resume to beautiful Word document"""
    
    def __init__(self):
        print("Professional Word Exporter initialized")
    
    def generate_docx(self, content: str, output_path: str, structure: dict = None) -> bool:
        """Generate professional Word document"""
        
        try:
            doc = Document()
            
            # Set narrow margins for modern look
            for section in doc.sections:
                section.top_margin = Inches(0.5)
                section.bottom_margin = Inches(0.5)
                section.left_margin = Inches(0.7)
                section.right_margin = Inches(0.7)
            
            lines = content.split('\n')
            is_header = True
            is_first_line = True
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Skip TARGET ROLE line
                if line.startswith('TARGET ROLE:'):
                    continue
                
                line_upper = line.upper()
                
                # Section headers
                if self._is_section_header(line_upper):
                    is_header = False
                    
                    # Add section with horizontal line
                    para = doc.add_paragraph()
                    para.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    
                    run = para.add_run(line.upper())
                    run.font.size = Pt(13)
                    run.font.bold = True
                    run.font.color.rgb = RGBColor(52, 152, 219)  # Blue
                    
                    # Add bottom border to section heading
                    self._add_bottom_border(para)
                    
                    para.space_after = Pt(10)
                    para.space_before = Pt(14)
                
                # Name (first line)
                elif is_first_line and is_header:
                    para = doc.add_paragraph()
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    run = para.add_run(line)
                    run.font.size = Pt(22)
                    run.font.bold = True
                    run.font.color.rgb = RGBColor(44, 62, 80)  # Dark blue
                    para.space_after = Pt(6)
                    is_first_line = False
                
                # Contact info
                elif is_header and ('@' in line or any(c.isdigit() for c in line)):
                    para = doc.add_paragraph()
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    run = para.add_run(line)
                    run.font.size = Pt(10)
                    run.font.color.rgb = RGBColor(127, 140, 141)  # Gray
                    para.space_after = Pt(4)
                
                # Regular content
                else:
                    is_header = False
                    para = doc.add_paragraph()
                    
                    # Bullet points
                    if line.startswith('•') or line.startswith('-') or line.startswith('*'):
                        para.paragraph_format.left_indent = Inches(0.25)
                        para.paragraph_format.first_line_indent = Inches(-0.15)
                        run = para.add_run(line)
                        run.font.size = Pt(10)
                    
                    # Job titles or dates (has years)
                    elif re.search(r'\b(20\d{2}|19\d{2})\b', line) or ' - ' in line:
                        run = para.add_run(line)
                        run.font.size = Pt(11)
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(44, 62, 80)
                        para.space_before = Pt(8)
                        para.space_after = Pt(4)
                    
                    # Regular text
                    else:
                        run = para.add_run(line)
                        run.font.size = Pt(10)
                        run.font.color.rgb = RGBColor(0, 0, 0)
                    
                    run.font.name = 'Calibri'
                    para.space_after = Pt(6)
            
            doc.save(output_path)
            print(f"✅ Professional Word document saved: {output_path}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to generate Word document: {e}")
            return False
    
    def _is_section_header(self, line: str) -> bool:
        """Check if line is a section header"""
        headers = [
            'SUMMARY', 'PROFESSIONAL SUMMARY', 'OBJECTIVE', 'CAREER OBJECTIVE', 'PROFILE',
            'EXPERIENCE', 'WORK EXPERIENCE', 'PROFESSIONAL EXPERIENCE', 'EMPLOYMENT HISTORY',
            'EDUCATION', 'ACADEMIC BACKGROUND', 'ACADEMIC', 'QUALIFICATIONS',
            'SKILLS', 'TECHNICAL SKILLS', 'CORE COMPETENCIES', 'CORE SKILLS',
            'PROJECTS', 'KEY PROJECTS', 'PERSONAL PROJECTS',
            'CERTIFICATIONS', 'CERTIFICATES', 'ACHIEVEMENTS', 'AWARDS', 'HONORS'
        ]
        return line.strip() in headers
    
    def _add_bottom_border(self, paragraph):
        """Add bottom border to paragraph (for section headings)"""
        p = paragraph._element
        pPr = p.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '12')  # Border thickness
        bottom.set(qn('w:space'), '1')
        bottom.set(qn('w:color'), '3498DB')  # Blue color
        
        pBdr.append(bottom)
        pPr.append(pBdr)
