"""
Advanced ATS Scorer with detailed feedback
Provides comprehensive scoring and improvement suggestions
"""
import re
from typing import List, Dict, Tuple

class AdvancedATSScorer:
    
    def calculate_detailed_score(self, text: str, role: str, skills: List[str]) -> Dict:
        """Calculate ATS score with detailed breakdown and suggestions"""
        
        text_lower = text.lower()
        role_lower = role.lower()
        
        # Initialize scoring components
        scores = {}
        feedback = []
        improvements = []
        
        # 1. ROLE KEYWORD MATCHING (25 points)
        role_score, role_feedback = self._score_role_keywords(text_lower, role_lower)
        scores['role_keywords'] = role_score
        feedback.extend(role_feedback)
        
        # 2. SKILLS MATCHING (30 points)
        skills_score, skills_feedback, skills_improvements = self._score_skills(text_lower, skills)
        scores['skills_match'] = skills_score
        feedback.extend(skills_feedback)
        improvements.extend(skills_improvements)
        
        # 3. CONTENT QUALITY (20 points)
        quality_score, quality_feedback = self._score_content_quality(text)
        scores['content_quality'] = quality_score
        feedback.extend(quality_feedback)
        
        # 4. FORMATTING & STRUCTURE (15 points)
        format_score, format_feedback = self._score_formatting(text)
        scores['formatting'] = format_score
        feedback.extend(format_feedback)
        
        # 5. ACTION VERBS & IMPACT (10 points)
        action_score, action_feedback = self._score_action_verbs(text_lower)
        scores['action_verbs'] = action_score
        feedback.extend(action_feedback)
        
        # Calculate total score
        total_score = sum(scores.values())
        
        # Generate overall grade
        grade = self._get_grade(total_score)
        
        return {
            'total_score': round(total_score, 1),
            'max_score': 100,
            'grade': grade,
            'breakdown': scores,
            'feedback': feedback,
            'improvements': improvements,
            'pass_ats': total_score >= 70
        }
    
    def _score_role_keywords(self, text: str, role: str) -> Tuple[float, List[str]]:
        """Score based on role keyword presence"""
        score = 0
        feedback = []
        
        role_words = role.split()
        matches = sum(1 for word in role_words if word in text)
        
        if matches == len(role_words):
            score = 25
            feedback.append("✅ Excellent: Role keywords found throughout resume")
        elif matches > 0:
            score = (matches / len(role_words)) * 25
            feedback.append(f"⚠️ Moderate: Only {matches}/{len(role_words)} role keywords found")
        else:
            score = 0
            feedback.append(f"❌ Poor: Role '{role}' not mentioned in resume")
        
        return score, feedback
    
    def _score_skills(self, text: str, skills: List[str]) -> Tuple[float, List[str], List[str]]:
        """Score based on skills matching"""
        if not skills:
            return 30, ["ℹ️ No target skills provided"], []
        
        matched = []
        missing = []
        
        for skill in skills:
            skill_lower = skill.lower()
            variations = [
                skill_lower,
                skill_lower.replace(" ", ""),
                skill_lower.replace("-", " "),
                skill_lower.replace(".", "")
            ]
            
            if any(var in text for var in variations):
                matched.append(skill)
            else:
                missing.append(skill)
        
        match_percentage = (len(matched) / len(skills)) * 100
        score = (len(matched) / len(skills)) * 30
        
        feedback = []
        improvements = []
        
        if match_percentage >= 80:
            feedback.append(f"✅ Excellent: {len(matched)}/{len(skills)} skills matched ({match_percentage:.0f}%)")
        elif match_percentage >= 50:
            feedback.append(f"⚠️ Good: {len(matched)}/{len(skills)} skills matched ({match_percentage:.0f}%)")
        else:
            feedback.append(f"❌ Poor: Only {len(matched)}/{len(skills)} skills matched ({match_percentage:.0f}%)")
        
        if missing:
            improvements.append(f"🔧 Add these skills to your resume: {', '.join(missing[:5])}")
            improvements.append(f"   OR gain experience in these skills before applying")
        
        return score, feedback, improvements
    
    def _score_content_quality(self, text: str) -> Tuple[float, List[str]]:
        """Score based on content quality and length"""
        score = 0
        feedback = []
        
        word_count = len(text.split())
        
        # Optimal length: 400-800 words
        if 400 <= word_count <= 800:
            score = 20
            feedback.append(f"✅ Perfect: Resume length is optimal ({word_count} words)")
        elif 300 <= word_count < 400:
            score = 15
            feedback.append(f"⚠️ Good: Resume is slightly short ({word_count} words, aim for 400-800)")
        elif 800 < word_count <= 1000:
            score = 15
            feedback.append(f"⚠️ Good: Resume is slightly long ({word_count} words, aim for 400-800)")
        elif word_count < 300:
            score = 10
            feedback.append(f"❌ Too Short: Resume is too brief ({word_count} words, aim for 400-800)")
        else:
            score = 10
            feedback.append(f"❌ Too Long: Resume is too lengthy ({word_count} words, aim for 400-800)")
        
        # Check for quantifiable achievements
        numbers = re.findall(r'\d+%|\d+\+|[$£€]\d+|\d+ [a-z]+', text.lower())
        if len(numbers) >= 5:
            feedback.append("✅ Great: Resume includes quantifiable achievements")
        elif len(numbers) >= 2:
            feedback.append("⚠️ Add more quantifiable achievements (numbers, percentages, metrics)")
        else:
            feedback.append("❌ Add quantifiable achievements with numbers and metrics")
        
        return score, feedback
    
    def _score_formatting(self, text: str) -> Tuple[float, List[str]]:
        """Score based on formatting and structure"""
        score = 0
        feedback = []
        
        # Check for standard sections
        required_sections = ['experience', 'education', 'skills']
        found_sections = []
        
        text_lower = text.lower()
        for section in required_sections:
            if section in text_lower:
                found_sections.append(section)
        
        section_score = (len(found_sections) / len(required_sections)) * 10
        score += section_score
        
        if len(found_sections) == len(required_sections):
            feedback.append("✅ All standard sections present")
        else:
            missing = [s for s in required_sections if s not in found_sections]
            feedback.append(f"⚠️ Missing sections: {', '.join(missing)}")
        
        # Check for bullet points
        bullets = text.count('•') + text.count('-') + text.count('*')
        if bullets >= 10:
            score += 5
            feedback.append("✅ Good use of bullet points for readability")
        else:
            feedback.append("⚠️ Use more bullet points to improve scannability")
        
        return score, feedback
    
    def _score_action_verbs(self, text: str) -> Tuple[float, List[str]]:
        """Score based on strong action verbs"""
        action_verbs = [
            'achieved', 'improved', 'managed', 'developed', 'created', 'implemented',
            'designed', 'built', 'led', 'increased', 'reduced', 'optimized',
            'streamlined', 'delivered', 'launched', 'spearheaded', 'established',
            'drove', 'executed', 'coordinated', 'facilitated', 'accelerated'
        ]
        
        score = 0
        feedback = []
        
        found_verbs = [verb for verb in action_verbs if verb in text]
        verb_count = len(found_verbs)
        
        if verb_count >= 10:
            score = 10
            feedback.append(f"✅ Excellent: {verb_count} strong action verbs found")
        elif verb_count >= 5:
            score = 7
            feedback.append(f"⚠️ Good: {verb_count} action verbs found, add more for impact")
        else:
            score = 3
            feedback.append(f"❌ Poor: Only {verb_count} action verbs found")
            feedback.append("   Use verbs like: achieved, implemented, developed, led, optimized")
        
        return score, feedback
    
    def _get_grade(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return "A+ (Excellent - High ATS pass rate)"
        elif score >= 80:
            return "A (Very Good - Will likely pass ATS)"
        elif score >= 70:
            return "B (Good - Should pass ATS)"
        elif score >= 60:
            return "C (Fair - May struggle with ATS)"
        elif score >= 50:
            return "D (Poor - Likely to be filtered)"
        else:
            return "F (Failing - Will not pass ATS)"
    
    def compare_scores(self, original_result: Dict, optimized_result: Dict) -> Dict:
        """Compare original vs optimized scores"""
        return {
            'score_improvement': optimized_result['total_score'] - original_result['total_score'],
            'grade_change': f"{original_result['grade']} → {optimized_result['grade']}",
            'improvements_applied': len(optimized_result['feedback']) - len(original_result['feedback']),
            'now_passes_ats': optimized_result['pass_ats'] and not original_result['pass_ats']
        }
