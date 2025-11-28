from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import shutil
from pathlib import Path
try:
    from resume_processor_smart import SmartResumeProcessor as ResumeProcessor
except ImportError:
    try:
        from resume_processor import ResumeProcessor
    except ImportError:
        from resume_processor_simple import ResumeProcessor

# Import authentication manager
try:
    from auth_manager import AuthManager
    auth_manager = AuthManager()
    AUTH_AVAILABLE = True
except ImportError:
    AUTH_AVAILABLE = False
    print("⚠️ Authentication module not available")

app = FastAPI(title="Resume Changer API")

# Pydantic models for authentication
class RegisterRequest(BaseModel):
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class OTPRequest(BaseModel):
    email: str
    otp: str

class ResendOTPRequest(BaseModel):
    email: str

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

processor = ResumeProcessor()

@app.get("/")
async def root():
    # Try to serve professional dashboard first
    dashboard_pro_path = Path("static/dashboard_pro.html")
    dashboard_path = Path("static/dashboard.html")
    
    if dashboard_pro_path.exists():
        return FileResponse("static/dashboard_pro.html")
    elif dashboard_path.exists():
        return FileResponse("static/dashboard.html")
    return FileResponse("static/index.html")

# Authentication Endpoints
@app.post("/api/register")
async def register(request: RegisterRequest):
    """Register a new user"""
    if not AUTH_AVAILABLE:
        return JSONResponse({
            "success": False,
            "message": "Authentication not available"
        }, status_code=503)
    
    try:
        result = auth_manager.register_user(request.email, request.password)
        return JSONResponse(result)
    except Exception as e:
        return JSONResponse({
            "success": False,
            "message": f"Registration failed: {str(e)}"
        }, status_code=500)

@app.post("/api/verify-otp")
async def verify_otp(request: OTPRequest):
    """Verify OTP for user registration"""
    if not AUTH_AVAILABLE:
        return JSONResponse({
            "success": False,
            "message": "Authentication not available"
        }, status_code=503)
    
    try:
        result = auth_manager.verify_otp(request.email, request.otp)
        return JSONResponse(result)
    except Exception as e:
        return JSONResponse({
            "success": False,
            "message": f"Verification failed: {str(e)}"
        }, status_code=500)

@app.post("/api/login")
async def login(request: LoginRequest):
    """Login user"""
    if not AUTH_AVAILABLE:
        return JSONResponse({
            "success": False,
            "message": "Authentication not available"
        }, status_code=503)
    
    try:
        result = auth_manager.login(request.email, request.password)
        return JSONResponse(result)
    except Exception as e:
        return JSONResponse({
            "success": False,
            "message": f"Login failed: {str(e)}"
        }, status_code=500)

@app.post("/api/resend-otp")
async def resend_otp(request: ResendOTPRequest):
    """Resend OTP to user"""
    if not AUTH_AVAILABLE:
        return JSONResponse({
            "success": False,
            "message": "Authentication not available"
        }, status_code=503)
    
    try:
        result = auth_manager.resend_otp(request.email)
        return JSONResponse(result)
    except Exception as e:
        return JSONResponse({
            "success": False,
            "message": f"Resend failed: {str(e)}"
        }, status_code=500)

@app.post("/api/process-resume")
async def process_resume(
    role: str = Form(...),
    skills: str = Form(...),
    resume: UploadFile = File(...),
    source_lang: str = Form("en"),
    target_lang: str = Form("en")
):
    try:
        skills_list = [s.strip() for s in skills.split(",")]
        
        upload_path = UPLOAD_DIR / resume.filename
        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(resume.file, buffer)
        
        result = await processor.process_resume(
            resume_path=str(upload_path),
            target_role=role,
            target_skills=skills_list
        )
        
        # Prepare simplified response
        response_data = {
            "success": True,
            "original_ats_score": result["original_ats_score"],
            "modified_ats_score": result["modified_ats_score"],
            "output_file": result["output_file"],
            "word_file": result.get("word_file"),  # Word file if available
            "matched_skills": result["matched_skills"]
        }
        
        # Add advanced analysis if available (simplified)
        if result.get("original_analysis"):
            response_data["original_grade"] = result["original_analysis"].get("grade", "N/A")
            response_data["original_feedback"] = result["original_analysis"].get("feedback", [])[:5]  # First 5 items
            response_data["original_breakdown"] = result["original_analysis"].get("breakdown", {})
        
        if result.get("optimized_analysis"):
            response_data["optimized_grade"] = result["optimized_analysis"].get("grade", "N/A")
            response_data["optimized_feedback"] = result["optimized_analysis"].get("feedback", [])[:5]
            response_data["optimized_breakdown"] = result["optimized_analysis"].get("breakdown", {})
        
        if result.get("comparison"):
            response_data["improvement"] = result["comparison"].get("score_improvement", 0)
            response_data["passes_ats"] = result["comparison"].get("now_passes_ats", False)
        
        if result.get("template_used"):
            response_data["template_used"] = result["template_used"]
        
        # Add template comparison (which templates were tested)
        if result.get("template_comparison"):
            comp = result["template_comparison"]
            response_data["template_analysis"] = {
                "best_template": comp.get("best_template"),
                "best_score": comp.get("best_score"),
                "all_scores": {k: v["score"] for k, v in comp.get("all_templates", {}).items()},
                "recommendation": comp.get("recommendation")
            }
        
        # Add improvement explanation
        if result.get("improvement_explanation"):
            exp = result["improvement_explanation"]
            response_data["improvements_made"] = exp.get("improvements_made", [])
            response_data["remaining_issues"] = exp.get("remaining_issues", [])
            response_data["total_improvement"] = exp.get("total_improvement", "+0.0 points")
        
        return JSONResponse(content=response_data)
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )

@app.get("/api/download/{filename}")
async def download_resume(filename: str):
    file_path = OUTPUT_DIR / filename
    if file_path.exists():
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="application/pdf"
        )
    return JSONResponse(
        status_code=404,
        content={"error": "File not found"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
