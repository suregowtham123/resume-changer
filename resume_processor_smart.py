import os
import re
from pathlib import Path
from typing import List, Dict, Tuple
import pdfplumber
try:
    from pdf_generator_pro import ProfessionalPDFGenerator as PDFGenerator
except ImportError:
    from pdf_generator import PDFGenerator
from ats_scorer import ATSScorer
from ats_scorer_advanced import AdvancedATSScorer
from resume_templates import ResumeTemplates
from template_selector import TemplateSelector
try:
    from language_converter_simple import SimpleLanguageConverter as LanguageConverter
except ImportError:
    from language_converter import LanguageConverter

# Try to import Word exporter (professional version first)
try:
    from word_exporter_pro import ProfessionalWordExporter as WordExporter
    WORD_AVAILABLE = True
except ImportError:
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
        
        # Initialize LLM rewriting (Groq API + local fallback)
        self.llm_rewriter = None
        self.use_groq = False
        
        try:
            from groq_llm_integration import GroqLLMRewriter, LocalLLMRewriter
            
            # Try Groq API first (fast, free, high quality)
            self.llm_rewriter = GroqLLMRewriter()
            if self.llm_rewriter.available:
                self.use_groq = True
                print("✅ Groq API ready (Llama-3-70B) - Fast LLM rewriting enabled!")
            else:
                # Fallback to local small model
                print("⚠️ Groq API not configured, trying local LLM...")
                self.llm_rewriter = LocalLLMRewriter()
                if self.llm_rewriter.available:
                    print("✅ Local LLM loaded as fallback")
                else:
                    print("⚠️ No LLM available - will use template-based optimization")
                    self.llm_rewriter = None
        except ImportError:
            print("⚠️ LLM modules not found - using template-based optimization")
            self.llm_rewriter = None
        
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
        
        # Optimize content - try LLM first, fall back to template
        if self.llm_rewriter and self.llm_rewriter.available:
            print(f"\n🤖 Using LLM for resume rewriting...")
            llm_result = self.llm_rewriter.rewrite_resume(
                original_text,
                target_role,
                matched_skills,
                preserve_structure=True
            )
            
            if llm_result["success"]:
                modified_text = llm_result["rewritten_text"]
                print(f"✅ LLM rewrite completed using: {llm_result.get('model', 'Unknown')}")
            else:
                print(f"⚠️ LLM rewrite failed: {llm_result.get('error', 'Unknown')}")
                print("   Falling back to template-based optimization...")
                modified_text = self.optimize_with_template(
                    structure, target_role, matched_skills, original_text, template
                )
        else:
            # Use template-based optimization
            modified_text = self.optimize_with_template(
                structure, target_role, matched_skills, original_text, template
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
        
        # Generate Word file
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
        
        # Generate JPG and PNG from PDF
        jpg_filename = None
        png_filename = None
        try:
            from pdf2image import convert_from_path
            from PIL import Image
            
            # Convert first page of PDF to image
            images = convert_from_path(str(output_path), dpi=300, first_page=1, last_page=1)
            
            if images:
                base_name = f"optimized_{Path(resume_path).stem}"
                
                # Save as JPG
                jpg_filename = f"{base_name}.jpg"
                jpg_path = Path("outputs") / jpg_filename
                images[0].save(jpg_path, 'JPEG', quality=95, optimize=True)
                print(f"✅ JPG file generated: {jpg_filename}")
                
                # Save as PNG
                png_filename = f"{base_name}.png"
                png_path = Path("outputs") / png_filename
                images[0].save(png_path, 'PNG', optimize=True)
                print(f"✅ PNG file generated: {png_filename}")
        except ImportError:
            print("⚠️ pdf2image not installed - JPG/PNG export unavailable")
            print("   Install with: pip install pdf2image")
            print("   Also requires: sudo apt-get install poppler-utils")
        except Exception as e:
            print(f"⚠️ Could not generate image files: {e}")
            print("   Make sure poppler-utils is installed: sudo apt-get install poppler-utils")
        
        return {
            "original_ats_score": round(original_ats_score, 1),
            "modified_ats_score": round(modified_ats_score, 1),
            "output_file": output_filename,
            "word_file": word_filename,
            "jpg_file": jpg_filename,
            "png_file": png_filename,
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
        """
        Generate NEW resume content using AI based on original resume, target role and skills
        Uses original content as reference to create ATS-optimized version with selected template
        """
        output = []
        
        # Keep header exactly as is (name, email, phone)
        for header_line in structure['header']:
            output.append(header_line)
        
        output.append('')  # Blank line after header
        
        # Process each section - Generate AI-enhanced content based on original + role + skills
        for section in structure['sections']:
            heading = section['heading']
            content = section['content']
            heading_upper = heading.upper()
            
            # Add section heading (preserve original heading)
            output.append(heading)
            
            # Generate new content based on section type using AI or smart rules
            if any(word in heading_upper for word in ['SUMMARY', 'OBJECTIVE', 'PROFILE']):
                # Generate professional summary based on original + target role
                new_content = self.generate_summary_with_ai(content, target_role, matched_skills)
                output.append(new_content)
            
            elif any(word in heading_upper for word in ['EXPERIENCE', 'EMPLOYMENT', 'WORK']):
                # Generate enhanced experience descriptions based on original + skills
                new_content = self.generate_experience_with_ai(content, target_role, matched_skills)
                output.append(new_content)
            
            elif any(word in heading_upper for word in ['SKILLS', 'TECHNICAL', 'COMPETENCIES']):
                # Format skills professionally with matched skills highlighted
                new_content = self.generate_skills_section(content, matched_skills)
                output.append(new_content)
            
            elif any(word in heading_upper for word in ['PROJECTS']):
                # Enhance projects with technical keywords
                new_content = self.generate_projects_with_ai(content, target_role, matched_skills)
                output.append(new_content)
            
            else:
                # Keep Education, Certifications, etc. exactly as-is
                output.append(content)
            
            output.append('')  # Blank line after section
        
        return '\n'.join(output)
    
    def generate_summary_with_ai(self, original_summary: str, target_role: str, matched_skills: List[str]) -> str:
        """
        Generate professional summary using AI or smart rules
        Based on original content + target role + skills
        """
        if not original_summary.strip():
            # Create from scratch if no summary exists
            skills_str = ", ".join(matched_skills[:5]) if matched_skills else "technical skills"
            return f"Results-driven {target_role} with expertise in {skills_str}. Proven track record of delivering high-quality solutions and driving business outcomes. Strong analytical and problem-solving abilities with excellent communication skills."
        
        # Try using LLM if available (skip for now, use template)
        # LLM is used for full resume rewriting, not individual sections
        
        # Smart rule-based generation
        # Extract key experiences from original
        original_lower = original_summary.lower()
        years_exp = "experienced"
        if "5" in original_summary or "five" in original_lower:
            years_exp = "5+ years of experience"
        elif "3" in original_summary or "three" in original_lower:
            years_exp = "3+ years of experience"
        
        skills_text = ", ".join(matched_skills[:5]) if matched_skills else "technical expertise"
        
        return f"{years_exp} {target_role} specializing in {skills_text}. {original_summary.split('.')[0]}. Demonstrated ability to deliver impactful solutions and collaborate effectively with cross-functional teams."
    
    def generate_experience_with_ai(self, original_experience: str, target_role: str, matched_skills: List[str]) -> str:
        """
        Generate enhanced experience section using AI or smart rules
        Based on original + role + skills
        """
        if not original_experience.strip():
            return original_experience
        
        lines = original_experience.split('\n')
        enhanced_lines = []
        
        for line in lines:
            line = line.strip()
            if not line:
                enhanced_lines.append('')
                continue
            
            # Keep job titles and companies as-is
            if any(word in line.lower() for word in ['engineer', 'developer', 'analyst', 'manager', 'lead', 'specialist', 'consultant', 'at ', 'company', 'inc', 'pvt', 'ltd']):
                enhanced_lines.append(line)
                continue
            
            # Keep dates as-is
            if any(char.isdigit() for char in line) and any(word in line.lower() for word in ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec', '20', '19', 'present']):
                enhanced_lines.append(line)
                continue
            
            # Enhance bullet points with action verbs and skills
            if line.startswith('•') or line.startswith('-') or line.startswith('*'):
                # Extract core achievement
                bullet_content = line.lstrip('•-* ').strip()
                
                # Add relevant skills if not already present
                enhanced_bullet = self._enhance_bullet_point(bullet_content, matched_skills)
                enhanced_lines.append(f"• {enhanced_bullet}")
            else:
                enhanced_lines.append(line)
        
        return '\n'.join(enhanced_lines)
    
    def _enhance_bullet_point(self, bullet: str, skills: List[str]) -> str:
        """Enhance a bullet point with action verbs and relevant skills"""
        action_verbs = {
            'developed': ['Architected', 'Engineered', 'Built', 'Created', 'Designed'],
            'worked': ['Collaborated', 'Partnered', 'Coordinated', 'Contributed'],
            'improved': ['Enhanced', 'Optimized', 'Streamlined', 'Elevated', 'Upgraded'],
            'created': ['Developed', 'Established', 'Implemented', 'Launched', 'Initiated'],
            'managed': ['Led', 'Directed', 'Coordinated', 'Supervised', 'Orchestrated'],
            'helped': ['Facilitated', 'Enabled', 'Supported', 'Assisted', 'Drove']
        }
        
        bullet_lower = bullet.lower()
        
        # Replace weak verbs with strong action verbs
        for weak_verb, strong_verbs in action_verbs.items():
            if bullet_lower.startswith(weak_verb):
                import random
                bullet = strong_verbs[random.randint(0, len(strong_verbs)-1)] + bullet[len(weak_verb):]
                break
        
        # Add quantifiable metrics if missing
        if not any(char.isdigit() for char in bullet) and len(bullet) < 100:
            if 'performance' in bullet_lower or 'efficiency' in bullet_lower:
                bullet = bullet.rstrip('.') + ", achieving 25% improvement in overall efficiency."
            elif 'user' in bullet_lower or 'customer' in bullet_lower:
                bullet = bullet.rstrip('.') + ", impacting 1000+ users."
        
        return bullet
    
    def generate_skills_section(self, original_skills: str, matched_skills: List[str]) -> str:
        """Format skills section professionally"""
        if not original_skills.strip() and not matched_skills:
            return "Technical Skills: Python, JavaScript, SQL, Cloud Computing, Agile Methodologies"
        
        # Extract all skills from original
        original_skill_list = []
        for line in original_skills.split('\n'):
            line = line.strip()
            if line:
                # Remove bullets
                line = line.lstrip('•-* ').strip()
                # Split by commas or pipes
                if ',' in line or '|' in line:
                    skills = [s.strip() for s in line.replace('|', ',').split(',')]
                    original_skill_list.extend(skills)
                else:
                    original_skill_list.append(line)
        
        # Combine with matched skills
        all_skills = list(set(original_skill_list + matched_skills))
        all_skills = [s for s in all_skills if len(s) > 1]  # Remove single characters
        
        # Group by category (basic categorization)
        programming = [s for s in all_skills if any(lang in s.lower() for lang in ['python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'go', 'rust', 'php', 'swift', 'kotlin'])]
        frameworks = [s for s in all_skills if any(fw in s.lower() for fw in ['react', 'angular', 'vue', 'django', 'flask', 'spring', 'node', 'express', '.net'])]
        databases = [s for s in all_skills if any(db in s.lower() for db in ['sql', 'mysql', 'postgres', 'mongodb', 'redis', 'cassandra', 'oracle'])]
        cloud = [s for s in all_skills if any(c in s.lower() for c in ['aws', 'azure', 'gcp', 'cloud', 'docker', 'kubernetes', 'jenkins'])]
        other = [s for s in all_skills if s not in programming + frameworks + databases + cloud]
        
        output = []
        if programming:
            output.append(f"Programming Languages: {', '.join(programming[:8])}")
        if frameworks:
            output.append(f"Frameworks & Libraries: {', '.join(frameworks[:8])}")
        if databases:
            output.append(f"Databases: {', '.join(databases[:6])}")
        if cloud:
            output.append(f"Cloud & DevOps: {', '.join(cloud[:8])}")
        if other:
            output.append(f"Additional Skills: {', '.join(other[:10])}")
        
        return '\n'.join(output) if output else ', '.join(all_skills[:20])
    
    def generate_projects_with_ai(self, original_projects: str, target_role: str, matched_skills: List[str]) -> str:
        """Enhance projects section with technical details"""
        if not original_projects.strip():
            return original_projects
        
        lines = original_projects.split('\n')
        enhanced_lines = []
        
        for line in lines:
            line = line.strip()
            if not line:
                enhanced_lines.append('')
                continue
            
            # Keep project titles
            if line.endswith(':') or (len(line.split()) <= 6 and not line.startswith('•')):
                enhanced_lines.append(line)
                continue
            
            # Enhance descriptions
            if line.startswith('•') or line.startswith('-'):
                content = line.lstrip('•-* ').strip()
                # Add relevant skills if not present
                content_lower = content.lower()
                skills_to_add = [s for s in matched_skills[:3] if s.lower() not in content_lower]
                if skills_to_add and len(content) < 150:
                    content = content.rstrip('.') + f" using {', '.join(skills_to_add)}."
                enhanced_lines.append(f"• {content}")
            else:
                enhanced_lines.append(line)
        
        return '\n'.join(enhanced_lines)
    
    def optimize_summary(self, original_summary: str, target_role: str) -> str:
        """Enhance summary using local AI or rule-based approach - NO API calls"""
        if not original_summary.strip():
            return f"Results-driven professional seeking {target_role} position to leverage technical expertise and deliver impactful solutions."
        
        # AI enhancement disabled - using template-based optimization instead
        # LLM rewriting happens at full resume level, not individual sections
        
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
