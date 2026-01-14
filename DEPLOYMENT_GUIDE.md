# 🚀 Quick Deployment Guide

## Option 1: Railway.app (Recommended - Easiest)

### Step 1: Create Railway Account
1. Go to https://railway.app/
2. Sign up with GitHub (free)

### Step 2: Create New Project
1. Click "New Project"
2. Select "Deploy from GitHub repo"
3. Connect your GitHub account
4. Push this code to a GitHub repository

### Step 3: Configure Environment Variables
In Railway dashboard, add these variables:
```
OPENAI_API_KEY=your_openai_key_here
NEWS_API_KEY=your_news_api_key_here
COMPANY_NAME=Your EdTech Company
COMPANY_FOCUS=digital education, K-12
DATABASE_URL=${{Postgres.DATABASE_URL}}
```

### Step 4: Add PostgreSQL Database
1. Click "New" → "Database" → "Add PostgreSQL"
2. Railway will automatically set DATABASE_URL

### Step 5: Deploy
1. Push code to GitHub
2. Railway auto-deploys
3. Get your public URL: `https://your-app.railway.app`

---

## Option 2: Render.com (Also Free)

### Step 1: Create Render Account
1. Go to https://render.com/
2. Sign up with GitHub

### Step 2: Create New Web Service
1. Click "New +" → "Web Service"
2. Connect your GitHub repo
3. Set:
   - Name: `news-agent`
   - Environment: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn web_app:app --host 0.0.0.0 --port $PORT`

### Step 3: Add PostgreSQL Database
1. Click "New +" → "PostgreSQL"
2. Copy DATABASE_URL

### Step 4: Set Environment Variables
```
OPENAI_API_KEY=your_key
NEWS_API_KEY=your_key
COMPANY_NAME=Your Company
COMPANY_FOCUS=digital education
DATABASE_URL=postgresql://...
```

### Step 5: Deploy
Render auto-deploys from GitHub!

---

## Option 3: Quick Deploy with GitHub

### Step 1: Create GitHub Repository
```bash
cd "/Users/personal/Desktop/Coursor apps/News agent"
git init
git add .
git commit -m "Initial commit"
git branch -M main
```

### Step 2: Push to GitHub
1. Create new repo on GitHub.com
2. Run:
```bash
git remote add origin https://github.com/YOUR_USERNAME/news-agent.git
git push -u origin main
```

### Step 3: Deploy to Railway/Render
Follow steps above using your GitHub repo!

---

## Important Notes

### Database Migration
After deployment, initialize database:
```bash
# Railway/Render will run this automatically if you add it to start command
python init_db.py && uvicorn web_app:app --host 0.0.0.0 --port $PORT
```

### Environment Variables
NEVER commit your .env file!
Always set env vars in the hosting platform dashboard.

### Monitoring
- Railway: Check logs in dashboard
- Render: Check logs in dashboard

### Cost
- Railway: $5 free credits/month (enough for this app)
- Render: Free tier with some limitations
- Both upgrade to paid if you need more resources

---

## After Deployment

1. **Run the agent:** Set up cron job or scheduled task in platform
2. **Access web interface:** https://your-app.railway.app
3. **Share with team:** Everyone can access the URL!

---

## Troubleshooting

### Database Connection Issues
Make sure DATABASE_URL is set correctly in environment variables.

### Import Errors
Check that all packages are in requirements.txt

### Port Errors
Use `$PORT` environment variable (Railway/Render set this automatically)

---

Good luck! 🚀

