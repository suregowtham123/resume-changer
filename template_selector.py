"""
Intelligent Template Selector
Analyzes resume content and chooses the best template for optimal ATS score
"""
from typing import Dict, List, Tuple
from resume_templates import ResumeTemplates
from ats_scorer_advanced import AdvancedATSScorer

class TemplateSelector:
    """Intelligently selects the best template based on resume analysis"""
    
    def __init__(self):
        self.templates = ResumeTemplates()
        self.scorer = AdvancedATSScorer()
    
    def select_best_template(
        self,
        original_text: str,
        extracted_structure: Dict,
        target_role: str,
        target_skills: List[str]
    ) -> Tuple[Dict, str, Dict]:
        """
        Test all templates and select the one that will give the best ATS score
        
        Returns:
            Tuple of (best_template, template_name, analysis_report)
        """
        print("\n🔍 Analyzing which template fits best for your resume...")
        
        # Get all available templates
        all_templates = [
            ("technical", "Technical/Engineering"),
            ("executive", "Executive/Leadership"),
            ("creative", "Creative/Design"),
            ("analytical", "Data/Analytical"),
            ("professional", "Professional")
        ]
        
        # Score each template
        template_scores = {}
        template_analyses = {}
        
        for template_id, template_name in all_templates:
            template = self.templates.get_template(target_role, template_id)
            
            # Simulate how resume would look with this template
            simulated_text = self._simulate_template_application(
                original_text,
                extracted_structure,
                template,
                target_role,
                target_skills
            )
            
            # Score the simulated result
            analysis = self.scorer.calculate_detailed_score(
                simulated_text,
                target_role,
                target_skills
            )
            
            template_scores[template_id] = analysis['total_score']
            template_analyses[template_id] = {
                'name': template_name,
                'score': analysis['total_score'],
                'grade': analysis['grade'],
                'breakdown': analysis['breakdown'],
                'feedback': analysis['feedback'][:3],  # Top 3 feedback items
                'passes_ats': analysis['pass_ats']
            }
            
            print(f"   {template_name}: {analysis['total_score']:.1f}/100 ({analysis['grade']})")
        
        # Find best template
        best_template_id = max(template_scores.items(), key=lambda x: x[1])[0]
        best_score = template_scores[best_template_id]
        best_template = self.templates.get_template(target_role, best_template_id)
        
        print(f"\n✅ Best Template: {template_analyses[best_template_id]['name']}")
        print(f"   Expected ATS Score: {best_score:.1f}/100")
        print(f"   Grade: {template_analyses[best_template_id]['grade']}")
        
        # Create comparison report
        comparison_report = {
            'all_templates': template_analyses,
            'best_template': best_template_id,
            'best_score': best_score,
            'score_range': {
                'lowest': min(template_scores.values()),
                'highest': max(template_scores.values()),
                'difference': max(template_scores.values()) - min(template_scores.values())
            },
            'recommendation': self._generate_recommendation(
                template_analyses[best_template_id],
                template_analyses
            )
        }
        
        return best_template, best_template_id, comparison_report
    
    def _simulate_template_application(
        self,
        original_text: str,
        structure: Dict,
        template: Dict,
        target_role: str,
        target_skills: List[str]
    ) -> str:
        """Simulate how text would look with this template"""
        
        # Get template's section order
        section_order = template.get('section_order', [])
        section_names = template.get('section_names', {})
        
        # Build simulated text
        simulated_parts = []
        
        # Add header
        if structure.get('header'):
            simulated_parts.extend(structure['header'])
        
        # Add summary with role mention
        summary_found = False
        for section in structure.get('sections', []):
            heading_lower = section['heading'].lower()
            if 'summary' in heading_lower or 'objective' in heading_lower or 'profile' in heading_lower:
                # Enhance summary to include role
                content = section['content']
                if target_role.lower() not in content.lower():
                    enhanced = f"Accomplished {target_role} with {content}"
                else:
                    enhanced = content
                simulated_parts.append(enhanced)
                summary_found = True
                break
        
        if not summary_found:
            simulated_parts.append(f"Professional {target_role} seeking opportunities to leverage expertise.")
        
        # Add skills section with target skills
        matched_skills = [skill for skill in target_skills if skill.lower() in original_text.lower()]
        if matched_skills:
            simulated_parts.append(f"Skills: {', '.join(matched_skills)}")
        
        # Add role keywords throughout
        simulated_parts.append(f"Experience as {target_role}")
        simulated_parts.append(f"Expertise in {target_role} technologies")
        
        # Add rest of content
        for section in structure.get('sections', []):
            heading_lower = section['heading'].lower()
            if 'experience' in heading_lower or 'education' in heading_lower:
                simulated_parts.append(section['content'])
        
        return ' '.join(simulated_parts)
    
    def _generate_recommendation(
        self,
        best_template: Dict,
        all_analyses: Dict
    ) -> str:
        """Generate recommendation explanation"""
        
        best_name = best_template['name']
        best_score = best_template['score']
        
        # Find why this template is best
        reasons = []
        
        if best_score >= 80:
            reasons.append(f"Achieves excellent ATS score ({best_score:.1f}/100)")
        
        if best_template['passes_ats']:
            reasons.append("Passes ATS screening threshold")
        
        # Compare with others
        score_differences = []
        for template_id, analysis in all_analyses.items():
            if analysis['name'] != best_name:
                diff = best_score - analysis['score']
                if diff > 5:
                    score_differences.append(f"{diff:.1f} points better than {analysis['name']}")
        
        if score_differences:
            reasons.append(score_differences[0])  # Mention top difference
        
        recommendation = f"{best_name} template is recommended because: " + "; ".join(reasons)
        
        return recommendation
    
    def explain_improvements_needed(
        self,
        original_analysis: Dict,
        optimized_analysis: Dict,
        template_used: str
    ) -> Dict:
        """Explain what improvements were made and what still needs work"""
        
        improvements_made = []
        remaining_issues = []
        
        # Compare scores
        original_score = original_analysis['total_score']
        optimized_score = optimized_analysis['total_score']
        improvement = optimized_score - original_score
        
        # Analyze what improved
        for category, original_val in original_analysis['breakdown'].items():
            optimized_val = optimized_analysis['breakdown'].get(category, 0)
            diff = optimized_val - original_val
            
            if diff > 0:
                improvements_made.append({
                    'category': category.replace('_', ' ').title(),
                    'improvement': f"+{diff:.1f} points",
                    'before': original_val,
                    'after': optimized_val
                })
        
        # Analyze remaining issues
        for category, score in optimized_analysis['breakdown'].items():
            max_scores = {
                'role_keywords': 25,
                'skills_match': 30,
                'content_quality': 20,
                'formatting': 15,
                'action_verbs': 10
            }
            
            max_possible = max_scores.get(category, 10)
            if score < max_possible * 0.8:  # Less than 80% of max
                gap = max_possible - score
                remaining_issues.append({
                    'category': category.replace('_', ' ').title(),
                    'current': score,
                    'max_possible': max_possible,
                    'gap': f"{gap:.1f} points to gain"
                })
        
        return {
            'total_improvement': f"+{improvement:.1f} points",
            'improvements_made': improvements_made,
            'remaining_issues': remaining_issues,
            'template_used': template_used,
            'original_score': original_score,
            'optimized_score': optimized_score,
            'original_grade': original_analysis['grade'],
            'optimized_grade': optimized_analysis['grade'],
            'now_passes_ats': optimized_analysis['pass_ats'] and not original_analysis['pass_ats']
        }
