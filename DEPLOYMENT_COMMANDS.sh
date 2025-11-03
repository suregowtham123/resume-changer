#!/bin/bash
# Complete Deployment Commands for Resume Changer

echo "======================================"
echo "Resume Changer - Deployment Script"
echo "======================================"
echo ""

# Get current directory
PROJECT_DIR="/home/suregowtham/Documents/demo/resume-changer"
cd "$PROJECT_DIR"

echo "📋 Choose your deployment option:"
echo ""
echo "1. Deploy to Render.com (Free, Recommended)"
echo "2. Deploy to Railway.app (Free)"
echo "3. Deploy to Fly.io"
echo "4. Run locally only"
echo "5. Create GitHub repository only"
echo ""
read -p "Enter your choice (1-5): " choice

case $choice in
    1)
        echo ""
        echo "🎯 Deploying to Render.com"
        echo "======================================"
        echo ""
        echo "Step 1: Create GitHub repository"
        read -p "Enter your GitHub username: " github_user
        read -p "Enter repository name (default: resume-changer): " repo_name
        repo_name=${repo_name:-resume-changer}
        
        echo ""
        echo "Creating repository..."
        echo "Please create a new repository on GitHub first:"
        echo "https://github.com/new"
        echo ""
        read -p "Press Enter after creating the repository..."
        
        git remote add origin "https://github.com/$github_user/$repo_name.git" 2>/dev/null || git remote set-url origin "https://github.com/$github_user/$repo_name.git"
        git branch -M main
        git push -u origin main
        
        echo ""
        echo "✅ Code pushed to GitHub!"
        echo ""
        echo "Step 2: Deploy on Render"
        echo "1. Go to: https://dashboard.render.com"
        echo "2. Click 'New +' → 'Web Service'"
        echo "3. Connect GitHub and select: $github_user/$repo_name"
        echo "4. Render will auto-detect configuration"
        echo "5. Click 'Create Web Service'"
        echo ""
        echo "Your app will be live in 5-10 minutes!"
        ;;
        
    2)
        echo ""
        echo "🎯 Deploying to Railway.app"
        echo "======================================"
        echo ""
        read -p "Enter your GitHub username: " github_user
        read -p "Enter repository name (default: resume-changer): " repo_name
        repo_name=${repo_name:-resume-changer}
        
        git remote add origin "https://github.com/$github_user/$repo_name.git" 2>/dev/null || git remote set-url origin "https://github.com/$github_user/$repo_name.git"
        git branch -M main
        git push -u origin main
        
        echo ""
        echo "✅ Code pushed to GitHub!"
        echo ""
        echo "Next steps:"
        echo "1. Go to: https://railway.app/dashboard"
        echo "2. Click 'New Project' → 'Deploy from GitHub repo'"
        echo "3. Select: $github_user/$repo_name"
        echo "4. Railway will auto-build and deploy"
        echo ""
        ;;
        
    3)
        echo ""
        echo "🎯 Deploying to Fly.io"
        echo "======================================"
        echo ""
        
        if ! command -v flyctl &> /dev/null; then
            echo "Installing Fly CLI..."
            curl -L https://fly.io/install.sh | sh
            export FLYCTL_INSTALL="$HOME/.fly"
            export PATH="$FLYCTL_INSTALL/bin:$PATH"
        fi
        
        echo "Logging in to Fly.io..."
        flyctl auth login
        
        echo "Launching app..."
        flyctl launch --name resume-changer-app
        
        echo "Deploying..."
        flyctl deploy
        
        echo ""
        echo "✅ Deployment complete!"
        flyctl open
        ;;
        
    4)
        echo ""
        echo "🎯 Running locally"
        echo "======================================"
        echo ""
        echo "Starting server at http://localhost:8000"
        echo "Press Ctrl+C to stop"
        echo ""
        source venv/bin/activate
        python main.py
        ;;
        
    5)
        echo ""
        echo "🎯 Creating GitHub repository"
        echo "======================================"
        echo ""
        read -p "Enter your GitHub username: " github_user
        read -p "Enter repository name (default: resume-changer): " repo_name
        repo_name=${repo_name:-resume-changer}
        
        echo ""
        echo "Please create a new repository on GitHub:"
        echo "https://github.com/new"
        echo "Repository name: $repo_name"
        echo ""
        read -p "Press Enter after creating the repository..."
        
        git remote add origin "https://github.com/$github_user/$repo_name.git" 2>/dev/null || git remote set-url origin "https://github.com/$github_user/$repo_name.git"
        git branch -M main
        git push -u origin main
        
        echo ""
        echo "✅ Code pushed to GitHub!"
        echo "Repository: https://github.com/$github_user/$repo_name"
        ;;
        
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "======================================"
echo "Deployment process complete!"
echo "======================================"
