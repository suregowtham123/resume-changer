import re
from typing import List

class ATSScorer:
    def calculate_score(self, resume_text: str, target_role: str, target_skills: List[str]) -> float:
        score = 0.0
        max_score = 100.0
        
        resume_lower = resume_text.lower()
        
        role_keywords = self.extract_role_keywords(target_role)
        role_matches = sum(1 for keyword in role_keywords if keyword.lower() in resume_lower)
        role_score = (role_matches / len(role_keywords)) * 30 if role_keywords else 0
        score += role_score
        
        skill_matches = sum(1 for skill in target_skills if skill.lower() in resume_lower)
        skill_score = (skill_matches / len(target_skills)) * 40 if target_skills else 0
        score += skill_score
        
        formatting_score = 0
        if re.search(r'(EXPERIENCE|WORK EXPERIENCE)', resume_text, re.IGNORECASE):
            formatting_score += 5
        if re.search(r'(EDUCATION|ACADEMIC)', resume_text, re.IGNORECASE):
            formatting_score += 5
        if re.search(r'(SKILLS|TECHNICAL SKILLS)', resume_text, re.IGNORECASE):
            formatting_score += 5
        if re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', resume_text):
            formatting_score += 2.5
        if re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', resume_text):
            formatting_score += 2.5
        score += formatting_score
        
        word_count = len(resume_text.split())
        if 300 <= word_count <= 800:
            length_score = 10
        elif 200 <= word_count < 300 or 800 < word_count <= 1000:
            length_score = 7
        else:
            length_score = 4
        score += length_score
        
        return min(score, max_score)
    
    def extract_role_keywords(self, role: str) -> List[str]:
        role_keywords_map = {
            "software engineer": ["software", "engineer", "development", "code", "programming"],
            "data scientist": ["data", "scientist", "machine learning", "analytics", "python"],
            "product manager": ["product", "manager", "strategy", "roadmap", "stakeholder"],
            "frontend developer": ["frontend", "react", "javascript", "html", "css", "ui"],
            "backend developer": ["backend", "api", "server", "database", "node"],
            "devops engineer": ["devops", "ci/cd", "kubernetes", "docker", "cloud"],
            "full stack developer": ["full stack", "frontend", "backend", "web development"],
        }
        
        role_lower = role.lower()
        for key, keywords in role_keywords_map.items():
            if key in role_lower:
                return keywords
        
        return role.lower().split()
