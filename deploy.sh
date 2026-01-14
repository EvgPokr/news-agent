#!/bin/bash

echo "🚀 News Agent Deployment Script"
echo "================================"
echo ""

# Check if git is initialized
if [ ! -d .git ]; then
    echo "📦 Initializing Git repository..."
    git init
    git add .
    git commit -m "Initial commit - News Agent for EdTech Grant Monitoring"
    git branch -M main
    echo "✅ Git repository initialized!"
else
    echo "✅ Git repository already exists"
fi

echo ""
echo "📋 Next steps:"
echo ""
echo "1️⃣  Create a GitHub repository:"
echo "   - Go to: https://github.com/new"
echo "   - Name: news-agent"
echo "   - Don't initialize with README"
echo ""
echo "2️⃣  Push code to GitHub:"
echo "   git remote add origin https://github.com/YOUR_USERNAME/news-agent.git"
echo "   git push -u origin main"
echo ""
echo "3️⃣  Deploy to Railway:"
echo "   - Go to: https://railway.app/"
echo "   - Sign up with GitHub"
echo "   - Click 'New Project' → 'Deploy from GitHub repo'"
echo "   - Select your 'news-agent' repository"
echo ""
echo "4️⃣  Add Environment Variables in Railway:"
echo "   OPENAI_API_KEY=your_openai_key"
echo "   NEWS_API_KEY=your_news_api_key"
echo "   COMPANY_NAME=Your EdTech Company"
echo "   COMPANY_FOCUS=digital education, K-12"
echo ""
echo "5️⃣  Add PostgreSQL Database:"
echo "   - In Railway: Click 'New' → 'Database' → 'Add PostgreSQL'"
echo "   - DATABASE_URL will be set automatically"
echo ""
echo "6️⃣  Your app will be live at:"
echo "   https://your-app-name.up.railway.app"
echo ""
echo "📚 Full guide: See DEPLOYMENT_GUIDE.md"
echo ""

