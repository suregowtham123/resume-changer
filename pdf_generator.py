from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.lib import colors
import pdfplumber

class PDFGenerator:
    def generate_pdf(self, content: str, output_path: str, original_pdf_path: str = None):
        """Generate PDF with professional formatting"""
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.6*inch,
            bottomMargin=0.6*inch
        )
        
        styles = getSampleStyleSheet()
        
        # Name/Header style - larger and centered
        name_style = ParagraphStyle(
            'NameStyle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=4,
            spaceBefore=0,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold',
            leading=22
        )
        
        # Contact info style
        contact_style = ParagraphStyle(
            'ContactStyle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#555555'),
            spaceAfter=14,
            alignment=TA_CENTER,
            fontName='Helvetica'
        )
        
        # Section heading style - bold with underline effect
        heading_style = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=11,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=8,
            spaceBefore=14,
            fontName='Helvetica-Bold',
            borderPadding=(0, 0, 2, 0),
            borderColor=colors.HexColor('#3498db'),
            borderWidth=1.5,
            leftIndent=0
        )
        
        # Normal text style
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#2c2c2c'),
            spaceAfter=4,
            alignment=TA_LEFT,
            fontName='Helvetica',
            leading=14
        )
        
        # Bullet/list item style
        bullet_style = ParagraphStyle(
            'BulletStyle',
            parent=normal_style,
            leftIndent=15,
            bulletIndent=5,
            spaceAfter=3
        )
        
        story = []
        lines = content.split('\n')
        
        is_first_line = True
        in_header = True
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                if not in_header:
                    story.append(Spacer(1, 0.08*inch))
                continue
            
            line_upper = line.upper()
            
            # Check if it's a section header
            section_headers = ['SUMMARY', 'PROFESSIONAL SUMMARY', 'OBJECTIVE', 'CAREER OBJECTIVE',
                             'EXPERIENCE', 'WORK EXPERIENCE', 'PROFESSIONAL EXPERIENCE',
                             'EDUCATION', 'ACADEMIC BACKGROUND', 
                             'SKILLS', 'TECHNICAL SKILLS', 'CORE COMPETENCIES',
                             'PROJECTS', 'KEY PROJECTS', 
                             'CERTIFICATIONS', 'CERTIFICATES', 'ACHIEVEMENTS']
            
            if line_upper in section_headers:
                in_header = False
                story.append(Spacer(1, 0.12*inch))
                safe_line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                story.append(Paragraph(f"<b>{safe_line.upper()}</b>", heading_style))
            
            # Skip "TARGET ROLE:" line completely
            elif line.startswith('TARGET ROLE:'):
                continue
            
            # First few lines are likely name and contact - format nicely
            elif is_first_line and in_header:
                safe_line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                story.append(Paragraph(safe_line, name_style))
                is_first_line = False
            
            elif in_header and ('@' in line or 'phone' in line.lower() or line.startswith('+') or line.startswith('(')):
                safe_line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                story.append(Paragraph(safe_line, contact_style))
            
            # Regular content
            else:
                in_header = False
                safe_line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                
                # Check if it looks like a bullet point or list item
                if line.startswith('•') or line.startswith('-') or line.startswith('*'):
                    story.append(Paragraph(safe_line, bullet_style))
                else:
                    story.append(Paragraph(safe_line, normal_style))
        
        doc.build(story)
