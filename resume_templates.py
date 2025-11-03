"""
Resume Templates System
Provides different professional resume templates optimized for various roles
"""

class ResumeTemplates:
    
    @staticmethod
    def get_template(role: str, template_name: str = "auto") -> dict:
        """Get the best template based on role and template preference"""
        
        role_lower = role.lower()
        
        # Auto-select template based on role
        if template_name == "auto":
            if any(word in role_lower for word in ['software', 'developer', 'engineer', 'programmer']):
                template_name = "technical"
            elif any(word in role_lower for word in ['manager', 'director', 'lead', 'executive']):
                template_name = "executive"
            elif any(word in role_lower for word in ['designer', 'creative', 'artist', 'ux', 'ui']):
                template_name = "creative"
            elif any(word in role_lower for word in ['data', 'analyst', 'scientist']):
                template_name = "analytical"
            else:
                template_name = "professional"
        
        templates = {
            "technical": ResumeTemplates.technical_template(),
            "executive": ResumeTemplates.executive_template(),
            "creative": ResumeTemplates.creative_template(),
            "analytical": ResumeTemplates.analytical_template(),
            "professional": ResumeTemplates.professional_template(),
        }
        
        return templates.get(template_name, templates["professional"])
    
    @staticmethod
    def technical_template():
        """Template optimized for technical/engineering roles"""
        return {
            "name": "Technical/Engineering",
            "section_order": ["summary", "skills", "experience", "projects", "education", "certifications"],
            "section_names": {
                "summary": "PROFESSIONAL SUMMARY",
                "skills": "TECHNICAL SKILLS",
                "experience": "WORK EXPERIENCE",
                "projects": "PROJECTS",
                "education": "EDUCATION",
                "certifications": "CERTIFICATIONS"
            },
            "skills_format": "categorized",  # Group by category
            "emphasis": "technical_skills",
            "highlight_projects": True,
            "colors": {
                "primary": "#2c3e50",
                "accent": "#3498db",
                "text": "#2c2c2c"
            }
        }
    
    @staticmethod
    def executive_template():
        """Template optimized for executive/management roles"""
        return {
            "name": "Executive/Leadership",
            "section_order": ["summary", "experience", "achievements", "education", "skills"],
            "section_names": {
                "summary": "EXECUTIVE PROFILE",
                "experience": "PROFESSIONAL EXPERIENCE",
                "achievements": "KEY ACHIEVEMENTS",
                "education": "EDUCATION",
                "skills": "CORE COMPETENCIES"
            },
            "skills_format": "compact",
            "emphasis": "achievements",
            "highlight_projects": False,
            "colors": {
                "primary": "#1a1a1a",
                "accent": "#2c3e50",
                "text": "#2c2c2c"
            }
        }
    
    @staticmethod
    def creative_template():
        """Template optimized for creative roles"""
        return {
            "name": "Creative/Design",
            "section_order": ["summary", "projects", "experience", "skills", "education"],
            "section_names": {
                "summary": "CREATIVE PROFILE",
                "projects": "PORTFOLIO & PROJECTS",
                "experience": "EXPERIENCE",
                "skills": "SKILLS & TOOLS",
                "education": "EDUCATION"
            },
            "skills_format": "visual",
            "emphasis": "projects",
            "highlight_projects": True,
            "colors": {
                "primary": "#e74c3c",
                "accent": "#9b59b6",
                "text": "#2c2c2c"
            }
        }
    
    @staticmethod
    def analytical_template():
        """Template optimized for data/analytical roles"""
        return {
            "name": "Data/Analytical",
            "section_order": ["summary", "skills", "experience", "projects", "education", "publications"],
            "section_names": {
                "summary": "PROFESSIONAL SUMMARY",
                "skills": "TECHNICAL EXPERTISE",
                "experience": "PROFESSIONAL EXPERIENCE",
                "projects": "DATA PROJECTS",
                "education": "EDUCATION",
                "publications": "PUBLICATIONS & RESEARCH"
            },
            "skills_format": "categorized",
            "emphasis": "technical_skills",
            "highlight_projects": True,
            "colors": {
                "primary": "#27ae60",
                "accent": "#16a085",
                "text": "#2c2c2c"
            }
        }
    
    @staticmethod
    def professional_template():
        """General professional template"""
        return {
            "name": "Professional",
            "section_order": ["summary", "experience", "skills", "education", "certifications"],
            "section_names": {
                "summary": "PROFESSIONAL SUMMARY",
                "experience": "WORK EXPERIENCE",
                "skills": "SKILLS",
                "education": "EDUCATION",
                "certifications": "CERTIFICATIONS"
            },
            "skills_format": "list",
            "emphasis": "balanced",
            "highlight_projects": True,
            "colors": {
                "primary": "#2c3e50",
                "accent": "#3498db",
                "text": "#2c2c2c"
            }
        }
    
    @staticmethod
    def get_all_templates():
        """Get list of all available templates"""
        return [
            {"id": "technical", "name": "Technical/Engineering", "best_for": "Software, Engineering roles"},
            {"id": "executive", "name": "Executive/Leadership", "best_for": "Management, Director roles"},
            {"id": "creative", "name": "Creative/Design", "best_for": "Design, Creative roles"},
            {"id": "analytical", "name": "Data/Analytical", "best_for": "Data Science, Analyst roles"},
            {"id": "professional", "name": "Professional", "best_for": "General professional roles"}
        ]
