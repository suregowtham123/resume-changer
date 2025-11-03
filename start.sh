#!/bin/bash

echo "🚀 Starting Resume Changer Application..."
echo ""

if command -v docker &> /dev/null && command -v docker-compose &> /dev/null; then
    echo "✅ Docker found. Building and starting with Docker Compose..."
    docker-compose up --build
elif command -v docker &> /dev/null; then
    echo "✅ Docker found. Building and starting with Docker..."
    docker build -t resume-changer .
    docker run -p 8000:8000 -v $(pwd)/uploads:/app/uploads -v $(pwd)/outputs:/app/outputs resume-changer
else
    echo "❌ Docker not found. Attempting local installation..."
    echo ""
    
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python3 is required but not found."
        exit 1
    fi
    
    echo "📦 Setting up Python virtual environment..."
    python3 -m venv venv
    
    if [ ! -d "venv" ]; then
        echo "❌ Failed to create virtual environment."
        echo "Please install python3-venv: sudo apt install python3-venv"
        exit 1
    fi
    
    source venv/bin/activate
    
    echo "📦 Installing dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    echo "🎯 Creating required directories..."
    mkdir -p uploads outputs
    
    echo ""
    echo "✨ Starting application..."
    python main.py
fi
