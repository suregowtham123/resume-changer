# Deployment Guide for Resume Changer

## Option 1: Docker Deployment (Recommended)

### Prerequisites
- Docker installed
- Docker Compose installed

### Steps
```bash
cd resume-changer
docker-compose up --build
```

Access at: `http://localhost:8000`

## Option 2: Manual Local Deployment

### Prerequisites
- Python 3.11+
- pip

### Steps
```bash
cd resume-changer

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create directories
mkdir -p uploads outputs

# Run application
python main.py
```

Access at: `http://localhost:8000`

## Option 3: Cloud Deployment

### Railway (Free Tier Available)
1. Push code to GitHub
2. Go to railway.app
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Railway will auto-detect and deploy

### Render (Free Tier Available)
1. Push code to GitHub
2. Go to render.com
3. Click "New +" → "Web Service"
4. Connect your GitHub repository
5. Use these settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### Fly.io
```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Deploy
fly launch
fly deploy
```

## Option 4: Heroku

```bash
# Install Heroku CLI, then:
heroku create your-app-name
git push heroku main
```

Add `Procfile`:
```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

## Notes

- First run will download Hugging Face model (~1.6GB)
- Ensure adequate disk space and memory (minimum 4GB RAM recommended)
- Free cloud tiers may have limitations on model size and execution time
