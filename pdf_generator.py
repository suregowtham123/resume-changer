from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER
import pdfplumber

class PDFGenerator:
    def generate_pdf(self, content: str, output_path: str, original_pdf_path: str = None):
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            textColor='#2C3E50',
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=12,
            textColor='#34495E',
            spaceAfter=6,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            textColor='#2C3E50',
            spaceAfter=6,
            alignment=TA_LEFT
        )
        
        story = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                story.append(Spacer(1, 0.1*inch))
                continue
            
            line_upper = line.upper()
            if line_upper in ['SUMMARY', 'PROFESSIONAL SUMMARY', 'OBJECTIVE', 
                             'EXPERIENCE', 'WORK EXPERIENCE', 'EDUCATION', 
                             'SKILLS', 'TECHNICAL SKILLS', 'PROJECTS', 
                             'CERTIFICATIONS', 'CERTIFICATES']:
                story.append(Spacer(1, 0.15*inch))
                story.append(Paragraph(line.upper(), heading_style))
            elif line.startswith('TARGET ROLE:'):
                story.append(Paragraph(line, title_style))
            else:
                safe_line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                story.append(Paragraph(safe_line, normal_style))
        
        doc.build(story)
