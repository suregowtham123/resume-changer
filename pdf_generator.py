from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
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
        
        # Normal text style - with proper word spacing
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#2c2c2c'),
            spaceAfter=6,
            spaceBefore=2,
            alignment=TA_LEFT,
            fontName='Helvetica',
            leading=15,
            wordWrap='LTR'
        )
        
        # Bullet/list item style
        bullet_style = ParagraphStyle(
            'BulletStyle',
            parent=normal_style,
            leftIndent=20,
            bulletIndent=8,
            spaceAfter=4,
            spaceBefore=2,
            leading=15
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
            
            # Check if it's a section header - ONLY these should be highlighted
            section_headers = ['SUMMARY', 'PROFESSIONAL SUMMARY', 'OBJECTIVE', 'CAREER OBJECTIVE',
                             'EXPERIENCE', 'WORK EXPERIENCE', 'PROFESSIONAL EXPERIENCE', 'EMPLOYMENT HISTORY',
                             'EDUCATION', 'ACADEMIC BACKGROUND', 'QUALIFICATIONS',
                             'SKILLS', 'TECHNICAL SKILLS', 'CORE COMPETENCIES', 'CORE SKILLS',
                             'PROJECTS', 'KEY PROJECTS', 'PERSONAL PROJECTS',
                             'CERTIFICATIONS', 'CERTIFICATES', 'ACHIEVEMENTS', 'AWARDS']
            
            # Check if entire line is a section header (exact match)
            is_section_header = line_upper.strip() in section_headers
            
            if is_section_header:
                in_header = False
                story.append(Spacer(1, 0.15*inch))
                # Escape special characters properly
                safe_line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
                # Only bold section headers - no other highlighting
                story.append(Paragraph(safe_line.upper(), heading_style))
            
            # Skip "TARGET ROLE:" line completely
            elif line.startswith('TARGET ROLE:'):
                continue
            
            # First few lines are likely name and contact - format nicely
            elif is_first_line and in_header:
                # Properly escape and ensure word spacing
                safe_line = self._escape_and_clean(line)
                story.append(Paragraph(safe_line, name_style))
                is_first_line = False
            
            elif in_header and ('@' in line or 'phone' in line.lower() or line.startswith('+') or line.startswith('(') or any(char.isdigit() for char in line)):
                safe_line = self._escape_and_clean(line)
                story.append(Paragraph(safe_line, contact_style))
            
            # Regular content - NO HIGHLIGHTING except section headers
            else:
                in_header = False
                # Clean and escape the line - ensure proper word spacing
                safe_line = self._escape_and_clean(line)
                
                # Check if it looks like a bullet point or list item
                if line.startswith('•') or line.startswith('-') or line.startswith('*') or line.startswith('◦'):
                    story.append(Paragraph(safe_line, bullet_style))
                else:
                    # Regular text - no bold, no highlighting, just clean text with proper spacing
                    story.append(Paragraph(safe_line, normal_style))
        
        doc.build(story)
    
    def _escape_and_clean(self, text: str) -> str:
        """
        Properly escape HTML characters and ensure proper word spacing
        """
        # Replace multiple spaces with single space
        import re
        text = re.sub(r'\s+', ' ', text)
        
        # Escape special characters
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        text = text.replace('"', '&quot;')
        
        # Remove any bold/italic tags that might have been added
        text = text.replace('<b>', '').replace('</b>', '')
        text = text.replace('<i>', '').replace('</i>', '')
        text = text.replace('<u>', '').replace('</u>', '')
        
        # Ensure proper spacing around punctuation
        text = re.sub(r'(\w)([,;:])(\w)', r'\1\2 \3', text)
        text = re.sub(r'(\w)([.!?])(\w)', r'\1\2 \3', text)
        
        return text.strip()
