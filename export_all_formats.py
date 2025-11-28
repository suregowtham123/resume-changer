"""
Export resume in multiple formats: PDF, DOCX, JPG, PNG
"""
from pathlib import Path
from typing import Dict
import os

class MultiFormatExporter:
    """Export resumes in PDF, DOCX, JPG, PNG formats"""
    
    def __init__(self):
        self.pdf2image_available = False
        
        # Check if pdf2image is available
        try:
            from pdf2image import convert_from_path
            self.convert_from_path = convert_from_path
            self.pdf2image_available = True
            print("✅ PDF to image conversion available")
        except ImportError:
            print("⚠️ pdf2image not installed")
            print("   Install with: pip install pdf2image")
            print("   Also requires: sudo apt-get install poppler-utils")
    
    def export_all_formats(
        self,
        content: str,
        base_filename: str,
        output_dir: str = "outputs"
    ) -> Dict[str, str]:
        """
        Export resume in all formats
        
        Returns dict with paths to generated files
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        results = {}
        
        # 1. Generate PDF (primary format)
        pdf_path = output_path / f"{base_filename}.pdf"
        try:
            from pdf_generator_pro import ProfessionalPDFGenerator
            generator = ProfessionalPDFGenerator()
            generator.generate_pdf(content, str(pdf_path))
            results['pdf'] = str(pdf_path)
            print(f"✅ PDF: {pdf_path}")
        except Exception as e:
            print(f"❌ PDF generation failed: {e}")
            results['pdf'] = None
        
        # 2. Generate DOCX
        docx_path = output_path / f"{base_filename}.docx"
        try:
            from word_exporter_pro import ProfessionalWordExporter
            exporter = ProfessionalWordExporter()
            exporter.generate_docx(content, str(docx_path))
            results['docx'] = str(docx_path)
            print(f"✅ DOCX: {docx_path}")
        except Exception as e:
            print(f"❌ DOCX generation failed: {e}")
            results['docx'] = None
        
        # 3. Generate JPG (from PDF)
        if results.get('pdf') and self.pdf2image_available:
            jpg_path = output_path / f"{base_filename}.jpg"
            try:
                images = self.convert_from_path(results['pdf'], dpi=300, first_page=1, last_page=1)
                if images:
                    images[0].save(jpg_path, 'JPEG', quality=95)
                    results['jpg'] = str(jpg_path)
                    print(f"✅ JPG: {jpg_path}")
            except Exception as e:
                print(f"❌ JPG generation failed: {e}")
                results['jpg'] = None
        else:
            results['jpg'] = None
            if not self.pdf2image_available:
                print("⚠️ JPG export requires pdf2image library")
        
        # 4. Generate PNG (from PDF)
        if results.get('pdf') and self.pdf2image_available:
            png_path = output_path / f"{base_filename}.png"
            try:
                images = self.convert_from_path(results['pdf'], dpi=300, first_page=1, last_page=1)
                if images:
                    images[0].save(png_path, 'PNG')
                    results['png'] = str(png_path)
                    print(f"✅ PNG: {png_path}")
            except Exception as e:
                print(f"❌ PNG generation failed: {e}")
                results['png'] = None
        else:
            results['png'] = None
            if not self.pdf2image_available:
                print("⚠️ PNG export requires pdf2image library")
        
        return results
    
    def get_download_urls(self, results: Dict[str, str], base_url: str = "/outputs") -> Dict[str, str]:
        """Convert file paths to download URLs"""
        urls = {}
        for format_name, file_path in results.items():
            if file_path:
                filename = Path(file_path).name
                urls[format_name] = f"{base_url}/{filename}"
        return urls
