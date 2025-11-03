from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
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

app = FastAPI(title="Resume Changer API")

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

processor = ResumeProcessor()

@app.get("/")
async def root():
    return FileResponse("static/index.html")

@app.post("/api/process-resume")
async def process_resume(
    role: str = Form(...),
    skills: str = Form(...),
    resume: UploadFile = File(...)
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
        
        return JSONResponse(content={
            "success": True,
            "original_ats_score": result["original_ats_score"],
            "modified_ats_score": result["modified_ats_score"],
            "output_file": result["output_file"],
            "matched_skills": result["matched_skills"],
            "original_analysis": result.get("original_analysis"),
            "optimized_analysis": result.get("optimized_analysis"),
            "comparison": result.get("comparison"),
            "template_used": result.get("template_used")
        })
    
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
