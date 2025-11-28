"""
Professional PDF Generator with Beautiful Formatting
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.lib import colors
import re

class ProfessionalPDFGenerator:
    """Generate beautiful, ATS-friendly PDF resumes"""
    
    def __init__(self):
        self.primary_color = colors.HexColor('#2C3E50')  # Dark blue-gray
        self.secondary_color = colors.HexColor('#3498DB')  # Bright blue
        self.text_color = colors.HexColor('#2C2C2C')  # Almost black
        self.light_gray = colors.HexColor('#95A5A6')  # Light gray
    
    def generate_pdf(self, content: str, output_path: str, original_pdf_path: str = None):
        """Generate professional PDF with clean formatting"""
        
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.6*inch,
            bottomMargin=0.6*inch
        )
        
        # Create custom styles
        styles = self._create_styles()
        
        story = []
        lines = content.split('\n')
        
        is_first_section = True
        is_header = True
        section_count = 0
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # Skip TARGET ROLE line
            if line.startswith('TARGET ROLE:'):
                continue
            
            line_upper = line.upper()
            
            # Check if this is a section header
            if self._is_section_header(line_upper):
                is_header = False
                section_count += 1
                
                # Add spacing before section (except first one)
                if not is_first_section:
                    story.append(Spacer(1, 0.2*inch))
                is_first_section = False
                
                # Add horizontal line above section
                story.append(HRFlowable(
                    width="100%",
                    thickness=1.5,
                    color=self.secondary_color,
                    spaceBefore=3,
                    spaceAfter=8
                ))
                
                # Section heading
                para = Paragraph(line.upper(), styles['ResumeSectionHeading'])
                story.append(para)
                
            # First line is name
            elif i == 0 or (is_header and '@' not in line and not any(c.isdigit() for c in line)):
                para = Paragraph(self._clean_text(line), styles['ResumeName'])
                story.append(para)
                story.append(Spacer(1, 0.05*inch))
                
            # Contact information
            elif is_header and ('@' in line or any(c.isdigit() for c in line)):
                para = Paragraph(self._clean_text(line), styles['ResumeContact'])
                story.append(para)
                
            # Regular content
            else:
                is_header = False
                
                # Check if it's a bullet point
                if line.startswith('•') or line.startswith('-') or line.startswith('*'):
                    para = Paragraph(self._clean_text(line), styles['ResumeBullet'])
                    story.append(para)
                
                # Check if it's a job title or date line (usually has years)
                elif re.search(r'\b(20\d{2}|19\d{2})\b', line) or ' - ' in line:
                    para = Paragraph(self._clean_text(line), styles['ResumeJobTitle'])
                    story.append(para)
                
                # Regular text
                else:
                    para = Paragraph(self._clean_text(line), styles['ResumeNormal'])
                    story.append(para)
        
        # Build PDF
        doc.build(story)
        print(f"✅ Professional PDF generated: {output_path}")
    
    def _create_styles(self):
        """Create professional paragraph styles"""
        styles = getSampleStyleSheet()
        
        # Name style - bold, large, centered
        styles.add(ParagraphStyle(
            name='ResumeName',
            parent=styles['Heading1'],
            fontSize=20,
            textColor=self.primary_color,
            alignment=TA_CENTER,
            spaceAfter=4,
            spaceBefore=0,
            fontName='Helvetica-Bold',
            leading=24
        ))
        
        # Contact info - small, centered, gray
        styles.add(ParagraphStyle(
            name='ResumeContact',
            parent=styles['Normal'],
            fontSize=10,
            textColor=self.light_gray,
            alignment=TA_CENTER,
            spaceAfter=3,
            fontName='Helvetica'
        ))
        
        # Section headings - uppercase, bold, blue
        styles.add(ParagraphStyle(
            name='ResumeSectionHeading',
            parent=styles['Heading2'],
            fontSize=12,
            textColor=self.secondary_color,
            spaceAfter=10,
            spaceBefore=4,
            fontName='Helvetica-Bold',
            leading=14
        ))
        
        # Job title / emphasis
        styles.add(ParagraphStyle(
            name='ResumeJobTitle',
            parent=styles['Normal'],
            fontSize=11,
            textColor=self.primary_color,
            spaceAfter=6,
            spaceBefore=8,
            fontName='Helvetica-Bold',
            leading=13
        ))
        
        # Normal text - use different name to avoid conflict
        styles.add(ParagraphStyle(
            name='ResumeNormal',
            parent=styles['BodyText'],
            fontSize=10,
            textColor=self.text_color,
            spaceAfter=6,
            spaceBefore=2,
            alignment=TA_LEFT,
            fontName='Helvetica',
            leading=14,
            wordWrap='LTR'
        ))
        
        # Bullet points
        styles.add(ParagraphStyle(
            name='ResumeBullet',
            parent=styles['BodyText'],
            fontSize=10,
            textColor=self.text_color,
            leftIndent=20,
            bulletIndent=8,
            spaceAfter=4,
            spaceBefore=2,
            fontName='Helvetica',
            leading=14
        ))
        
        return styles
    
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
    
    def _clean_text(self, text: str) -> str:
        """Clean and escape text for PDF generation"""
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        # Escape XML special characters
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        
        return text.strip()
