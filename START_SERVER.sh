#!/bin/bash
echo "🚀 Starting Resume Changer Application..."
echo ""
cd "$(dirname "$0")"

# Activate virtual environment
source venv/bin/activate

# Start the server
echo "✅ Server starting at http://localhost:8000"
echo "📝 Press Ctrl+C to stop the server"
echo ""
python main.py
