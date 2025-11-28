"""
Groq API Integration for Fast LLM Resume Rewriting
Uses Llama-3-70B via Groq's free API (14,400 requests/day)
"""
import os
import json
from typing import Dict, List
import requests

class GroqLLMRewriter:
    """Resume rewriting using Groq API (Llama-3-70B)"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('GROQ_API_KEY')
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = "llama-3.1-70b-versatile"  # Fast and powerful
        self.available = self.api_key is not None
        
        if not self.available:
            print("⚠️ Groq API key not set")
            print("   Get free key at: https://console.groq.com/keys")
            print("   Set with: export GROQ_API_KEY='your-key-here'")
        else:
            print("✅ Groq API ready (Llama-3-70B)")
    
    def rewrite_resume(
        self,
        resume_text: str,
        target_role: str,
        target_skills: List[str],
        preserve_structure: bool = True
    ) -> Dict:
        """Rewrite entire resume for target role and skills"""
        
        if not self.available:
            return {
                "success": False,
                "error": "Groq API key not configured",
                "rewritten_text": resume_text  # Return original
            }
        
        # Create comprehensive prompt
        prompt = self._create_resume_prompt(
            resume_text, target_role, target_skills, preserve_structure
        )
        
        try:
            response = self._call_groq_api(prompt)
            
            if response and "choices" in response:
                rewritten = response["choices"][0]["message"]["content"]
                
                return {
                    "success": True,
                    "rewritten_text": rewritten,
                    "model": self.model,
                    "tokens_used": response.get("usage", {}).get("total_tokens", 0)
                }
            else:
                return {
                    "success": False,
                    "error": "Invalid API response",
                    "rewritten_text": resume_text
                }
                
        except Exception as e:
            print(f"❌ Groq API error: {e}")
            return {
                "success": False,
                "error": str(e),
                "rewritten_text": resume_text
            }
    
    def enhance_section(
        self,
        section_name: str,
        section_content: str,
        target_role: str,
        keywords: List[str]
    ) -> str:
        """Enhance a single resume section"""
        
        if not self.available:
            return section_content
        
        prompt = f"""You are an expert resume writer. Enhance this resume section for an ATS system.

Target Role: {target_role}
Keywords to include: {', '.join(keywords)}

Current {section_name} Section:
{section_content}

Instructions:
1. Rewrite to match the target role
2. Naturally incorporate these keywords: {', '.join(keywords)}
3. Make it ATS-friendly (no tables, clean format)
4. Use strong action verbs
5. Add metrics where possible
6. Keep it concise and impactful
7. Maintain professional tone

Enhanced {section_name} Section:"""
        
        try:
            response = self._call_groq_api(prompt, max_tokens=800)
            if response and "choices" in response:
                return response["choices"][0]["message"]["content"].strip()
            return section_content
        except:
            return section_content
    
    def _create_resume_prompt(
        self,
        resume_text: str,
        target_role: str,
        target_skills: List[str],
        preserve_structure: bool
    ) -> str:
        """Create comprehensive resume rewriting prompt"""
        
        skills_str = ", ".join(target_skills)
        
        prompt = f"""You are an expert ATS resume writer. Rewrite this resume to optimize it for the target role and pass ATS systems.

TARGET ROLE: {target_role}
REQUIRED SKILLS: {skills_str}

CURRENT RESUME:
{resume_text}

INSTRUCTIONS:
1. Rewrite the ENTIRE resume optimized for: {target_role}
2. Naturally incorporate these skills: {skills_str}
3. Use strong action verbs and metrics
4. Make it ATS-friendly:
   - No tables or graphics
   - Clear section headers
   - Simple formatting
   - Keyword-rich but natural
5. Maintain these sections:
   - Professional Summary
   - Skills
   - Work Experience
   - Projects (if applicable)
   - Education
6. Add industry-specific keywords related to: {target_role}
7. Improve grammar and clarity
8. Keep factual information accurate
9. Make it concise and impactful
10. Use bullet points for achievements

{"IMPORTANT: Preserve the original structure and section order." if preserve_structure else ""}

OPTIMIZED RESUME:"""
        
        return prompt
    
    def _call_groq_api(self, prompt: str, max_tokens: int = 2000) -> Dict:
        """Make API call to Groq"""
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert resume writer and ATS optimization specialist. Write professional, impactful resumes that pass ATS systems."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": max_tokens,
            "temperature": 0.7,
            "top_p": 0.9
        }
        
        response = requests.post(
            self.api_url,
            headers=headers,
            json=payload,
            timeout=30
        )
        
        response.raise_for_status()
        return response.json()
    
    def test_connection(self) -> bool:
        """Test if API is working"""
        if not self.available:
            return False
        
        try:
            response = self._call_groq_api("Say 'API Working'", max_tokens=10)
            return "choices" in response
        except:
            return False


# Alternative: Local small LLM (fallback)
class LocalLLMRewriter:
    """Fallback: Use small local model if Groq unavailable"""
    
    def __init__(self):
        self.model = None
        self.available = False
        
        try:
            from transformers import pipeline
            print("Loading local LLM (google/flan-t5-small)...")
            self.model = pipeline(
                "text2text-generation",
                model="google/flan-t5-small",
                max_length=512
            )
            self.available = True
            print("✅ Local LLM loaded (fallback)")
        except Exception as e:
            print(f"⚠️ Local LLM not available: {e}")
    
    def rewrite_resume(
        self,
        resume_text: str,
        target_role: str,
        target_skills: List[str],
        preserve_structure: bool = True
    ) -> Dict:
        """Simple rewriting with local model"""
        
        if not self.available:
            return {
                "success": False,
                "error": "No LLM available",
                "rewritten_text": resume_text
            }
        
        try:
            # Process in smaller chunks
            prompt = f"Rewrite this resume for {target_role}: {resume_text[:500]}"
            result = self.model(prompt, max_length=512)
            
            return {
                "success": True,
                "rewritten_text": result[0]["generated_text"],
                "model": "flan-t5-small (local)",
                "note": "Using small local model - quality may be lower"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "rewritten_text": resume_text
            }
