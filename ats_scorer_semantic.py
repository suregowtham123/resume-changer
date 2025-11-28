"""
Enhanced ATS Scorer with Semantic Similarity
Uses lightweight sentence embeddings for better keyword matching
"""
import re
from typing import List, Dict
from collections import Counter

class SemanticATSScorer:
    """Calculate ATS score with semantic understanding"""
    
    def __init__(self):
        self.encoder = None
        self.use_semantic = False
        
        # Try to load sentence-transformers (optional)
        try:
            from sentence_transformers import SentenceTransformer
            print("Loading sentence-transformers model...")
            self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
            self.use_semantic = True
            print("✅ Semantic ATS scoring enabled!")
        except ImportError:
            print("⚠️ sentence-transformers not installed")
            print("   Install with: pip install sentence-transformers")
            print("   Using keyword-based scoring (still accurate!)")
        except Exception as e:
            print(f"⚠️ Could not load semantic model: {e}")
            print("   Using keyword-based scoring")
    
    def calculate_score(
        self,
        resume_text: str,
        target_role: str,
        target_skills: List[str]
    ) -> Dict:
        """Calculate comprehensive ATS score"""
        
        resume_lower = resume_text.lower()
        
        # 1. Skills Match (40 points)
        skills_score, matched_skills = self._score_skills(resume_lower, target_skills)
        
        # 2. Role Match (30 points)
        role_score = self._score_role(resume_lower, target_role)
        
        # 3. Keyword Density (15 points)
        keyword_score = self._score_keyword_density(resume_text, target_skills)
        
        # 4. Semantic Similarity (15 points) - if available
        if self.use_semantic:
            semantic_score = self._score_semantic_similarity(
                resume_text, target_role, target_skills
            )
        else:
            semantic_score = keyword_score  # Fallback to keyword score
        
        # Total score
        total_score = min(100, skills_score + role_score + keyword_score + semantic_score)
        
        # Grade
        grade = self._get_grade(total_score)
        
        return {
            "total_score": round(total_score, 1),
            "grade": grade,
            "breakdown": {
                "skills_match": round(skills_score, 1),
                "role_match": round(role_score, 1),
                "keyword_density": round(keyword_score, 1),
                "semantic_match": round(semantic_score, 1)
            },
            "matched_skills": matched_skills,
            "feedback": self._generate_feedback(skills_score, role_score, keyword_score, semantic_score)
        }
    
    def _score_skills(self, resume_text: str, target_skills: List[str]) -> tuple:
        """Score based on skills match"""
        matched = []
        for skill in target_skills:
            if skill.lower() in resume_text:
                matched.append(skill)
        
        match_percentage = (len(matched) / len(target_skills)) * 100 if target_skills else 0
        score = (match_percentage / 100) * 40  # 40 points max
        
        return score, matched
    
    def _score_role(self, resume_text: str, target_role: str) -> float:
        """Score based on role keywords"""
        role_keywords = target_role.lower().split()
        matches = sum(1 for keyword in role_keywords if keyword in resume_text)
        
        match_percentage = (matches / len(role_keywords)) * 100 if role_keywords else 0
        score = (match_percentage / 100) * 30  # 30 points max
        
        return score
    
    def _score_keyword_density(self, resume_text: str, target_skills: List[str]) -> float:
        """Score based on keyword frequency"""
        words = re.findall(r'\b\w+\b', resume_text.lower())
        word_count = Counter(words)
        
        skill_words = [word.lower() for skill in target_skills for word in skill.split()]
        total_occurrences = sum(word_count.get(word, 0) for word in skill_words)
        
        # Good density is 2-3% of total words
        density = (total_occurrences / len(words)) * 100 if words else 0
        
        # Score: optimal at 2-3%, max 15 points
        if density >= 2 and density <= 3:
            score = 15
        elif density > 3:
            score = max(0, 15 - (density - 3) * 2)  # Penalty for keyword stuffing
        else:
            score = (density / 2) * 15
        
        return score
    
    def _score_semantic_similarity(
        self,
        resume_text: str,
        target_role: str,
        target_skills: List[str]
    ) -> float:
        """Score using semantic embeddings (if available)"""
        if not self.use_semantic:
            return 0
        
        try:
            # Get embeddings
            resume_embedding = self.encoder.encode(resume_text)
            role_embedding = self.encoder.encode(target_role)
            skills_text = ", ".join(target_skills)
            skills_embedding = self.encoder.encode(skills_text)
            
            # Calculate cosine similarity
            from numpy import dot
            from numpy.linalg import norm
            
            role_similarity = dot(resume_embedding, role_embedding) / (
                norm(resume_embedding) * norm(role_embedding)
            )
            skills_similarity = dot(resume_embedding, skills_embedding) / (
                norm(resume_embedding) * norm(skills_embedding)
            )
            
            # Average similarity, convert to score (15 points max)
            avg_similarity = (role_similarity + skills_similarity) / 2
            score = max(0, min(15, avg_similarity * 15))
            
            return score
        except Exception as e:
            print(f"⚠️ Semantic scoring failed: {e}")
            return 0
    
    def _get_grade(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return "A+ (Excellent)"
        elif score >= 80:
            return "A (Very Good)"
        elif score >= 70:
            return "B+ (Good)"
        elif score >= 60:
            return "B (Above Average)"
        elif score >= 50:
            return "C+ (Average)"
        elif score >= 40:
            return "C (Below Average)"
        else:
            return "D (Needs Improvement)"
    
    def _generate_feedback(
        self,
        skills_score: float,
        role_score: float,
        keyword_score: float,
        semantic_score: float
    ) -> List[str]:
        """Generate actionable feedback"""
        feedback = []
        
        if skills_score < 30:
            feedback.append("⚠️ Low skills match - add more relevant technical skills")
        elif skills_score < 35:
            feedback.append("✓ Good skills coverage - consider adding 2-3 more keywords")
        else:
            feedback.append("✅ Excellent skills match!")
        
        if role_score < 20:
            feedback.append("⚠️ Role keywords missing - emphasize job title in summary")
        elif role_score < 25:
            feedback.append("✓ Decent role alignment - mention role in experience section")
        else:
            feedback.append("✅ Strong role alignment!")
        
        if keyword_score < 10:
            feedback.append("⚠️ Low keyword density - add more industry-specific terms")
        elif keyword_score > 13:
            feedback.append("⚠️ Possible keyword stuffing - keep it natural")
        else:
            feedback.append("✅ Optimal keyword usage!")
        
        if self.use_semantic:
            if semantic_score < 10:
                feedback.append("⚠️ Content doesn't align semantically - rephrase experience")
            else:
                feedback.append("✅ Content semantically aligned with role!")
        
        return feedback
