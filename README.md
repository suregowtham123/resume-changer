# Resume Changer - AI-Powered Resume Optimization

Transform your resume to match specific job roles and skills using Hugging Face AI models.

## Features

- 🤖 **AI-Powered**: Uses Hugging Face's BART model for intelligent content modification
- 📊 **ATS Score**: Calculates and improves ATS (Applicant Tracking System) scores
- 🎯 **Smart Matching**: Only includes skills from your resume that match the target role
- 📄 **PDF Output**: Generates formatted PDF with preserved styling
- 🎨 **Modern UI**: Clean, user-friendly web interface

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

Note: First run will download the Hugging Face model (~1.6GB)

## Usage

1. Start the server:
```bash
python main.py
```

2. Open browser at: `http://localhost:8000`

3. Fill in:
   - Target Role (e.g., "Software Engineer")
   - Target Skills (comma-separated, e.g., "Python, React, AWS")
   - Upload your resume PDF

4. Click "Transform My Resume" and download the optimized version

## How It Works

1. **Extract**: Reads text from your PDF resume
2. **Analyze**: Identifies skills that match your target role
3. **Optimize**: Uses AI to rewrite sections for better ATS compatibility
4. **Score**: Calculates before/after ATS scores
5. **Generate**: Creates new PDF with optimized content

## Technology Stack

- **Backend**: FastAPI (Python)
- **AI Model**: facebook/bart-large-cnn (Hugging Face)
- **PDF Processing**: pdfplumber, reportlab
- **Frontend**: HTML/CSS/JavaScript

## Project Structure

```
resume-changer/
├── main.py                 # FastAPI application
├── resume_processor.py     # Core resume processing logic
├── ats_scorer.py          # ATS score calculation
├── pdf_generator.py       # PDF generation
├── static/
│   └── index.html         # Web interface
├── uploads/               # Temporary uploaded resumes
└── outputs/              # Generated resumes
```

## ATS Scoring Algorithm

Score is based on:
- Role keyword matching (30%)
- Skills matching (40%)
- Resume formatting (20%)
- Content length optimization (10%)

## License

MIT
