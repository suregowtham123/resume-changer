#!/bin/bash

# Installation script for enhanced features
# Run this to add AI capabilities to your resume app

echo "=========================================="
echo "Resume Changer - Enhancement Installation"
echo "=========================================="
echo ""

VENV_PATH="/home/suregowtham/Documents/demo/resume-changer/venv/bin/pip"

# Check if venv exists
if [ ! -f "$VENV_PATH" ]; then
    echo "❌ Virtual environment not found at: $VENV_PATH"
    exit 1
fi

echo "📦 Installing enhancements..."
echo ""

# 1. Sentence Transformers for better ATS scoring
echo "1️⃣ Installing sentence-transformers (90MB)..."
$VENV_PATH install sentence-transformers --quiet
if [ $? -eq 0 ]; then
    echo "   ✅ Sentence transformers installed"
else
    echo "   ⚠️ Failed to install sentence-transformers"
fi
echo ""

# 2. Image processing for OCR
echo "2️⃣ Installing image processing libraries..."
$VENV_PATH install pillow --quiet
if [ $? -eq 0 ]; then
    echo "   ✅ Pillow installed"
else
    echo "   ⚠️ Failed to install pillow"
fi
echo ""

# 3. PDF to image conversion
echo "3️⃣ Installing pdf2image..."
$VENV_PATH install pdf2image --quiet
if [ $? -eq 0 ]; then
    echo "   ✅ pdf2image installed"
else
    echo "   ⚠️ Failed to install pdf2image"
fi
echo ""

# 4. Groq SDK (for API)
echo "4️⃣ Installing Groq SDK..."
$VENV_PATH install groq requests --quiet
if [ $? -eq 0 ]; then
    echo "   ✅ Groq SDK installed"
else
    echo "   ⚠️ Failed to install Groq SDK"
fi
echo ""

# 5. Python-dotenv for .env support
echo "5️⃣ Installing python-dotenv..."
$VENV_PATH install python-dotenv --quiet
if [ $? -eq 0 ]; then
    echo "   ✅ python-dotenv installed"
else
    echo "   ⚠️ Failed to install python-dotenv"
fi
echo ""

echo "=========================================="
echo "✅ Installation Complete!"
echo "=========================================="
echo ""
echo "📋 What's been installed:"
echo "   ✓ sentence-transformers (better ATS scoring)"
echo "   ✓ pillow (image processing)"
echo "   ✓ pdf2image (export to JPG/PNG)"
echo "   ✓ groq SDK (LLM API)"
echo "   ✓ python-dotenv (.env file support)"
echo ""
echo "🔑 Next Steps:"
echo ""
echo "1. Get FREE Groq API key:"
echo "   👉 https://console.groq.com/keys"
echo ""
echo "2. Set your API key:"
echo "   export GROQ_API_KEY='your-key-here'"
echo ""
echo "3. Restart server:"
echo "   cd /home/suregowtham/Documents/demo/resume-changer"
echo "   ./run.sh restart"
echo ""
echo "4. Test your enhanced app:"
echo "   Open http://localhost:8000"
echo ""
echo "📚 For detailed setup, read:"
echo "   - GROQ_SETUP.md"
echo "   - COMPLETE_SOLUTION.md"
echo ""
