# 🚀 Deployment Guide - Make Your App Live Globally

## Option 1: Railway.app (Recommended - Fastest)

Railway.app automatically deploys your GitHub repo with a public URL in minutes!

### Steps:

1. **Push your code to GitHub** (if not already done):
   ```bash
   git push origin main
   ```

2. **Go to Railway.app**:
   - Visit: https://railway.app
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Connect your GitHub account and select `Harichandan660/IIT_Hackathon`

3. **Configure Environment**:
   - Railway auto-detects Python/Flask
   - Set environment variables if needed:
     ```
     ENVIRONMENT=production
     ```

4. **Deploy**:
   - Click "Deploy Now"
   - Wait 2-3 minutes for deployment
   - Your live URL will appear in the format: `https://your-app-name.railway.app`

---

## Option 2: Render.com

1. Visit: https://render.com
2. Click "New Web Service"
3. Select "Public Git repository"
4. Paste: `https://github.com/Harichandan660/IIT_Hackathon`
5. Set build command: `pip install -r requirements.txt`
6. Set start command: `python app.py`
7. Deploy!

Your live URL: `https://your-app-name.onrender.com`

---

## Option 3: PythonAnywhere.com

1. Visit: https://www.pythonanywhere.com
2. Sign up (free tier available)
3. Upload your code
4. Create a Web App with Flask
5. Configure WSGI file
6. Your live URL: `https://yourusername.pythonanywhere.com`

---

## Option 4: Heroku (Requires Credit Card)

Heroku free tier was discontinued, but paid dynos from $7/month available.

---

## 🎯 Quickest Setup: Railway.app

**Time: 5 minutes | Cost: FREE**

1. Go to https://railway.app
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Done! Get your public URL

Railway automatically:
- ✅ Detects your Python app
- ✅ Installs requirements from requirements.txt
- ✅ Runs the Procfile command
- ✅ Assigns public URL
- ✅ Auto-deploys on Git push

---

## 📝 After Deployment

Your app will be live at:
```
https://your-app-name-xxxx.railway.app
```

You can then:
- ✅ Share the link publicly
- ✅ Access from anywhere in the world
- ✅ Monitor usage in dashboard
- ✅ Auto-redeploy on Git push

---

## Troubleshooting

**If app doesn't start:**
- Check build logs in Railway dashboard
- Ensure PORT environment variable is used (already configured in app.py)
- Verify requirements.txt is complete: `pip freeze > requirements.txt`

**GitHub integration not working:**
- Authorize Railway to access your GitHub account
- Repository must be public or Railway must have access

---

## 🌍 Your Application Features

Once deployed, your app provides:
- 📊 Asteroid tracking dashboard
- ⚠️ Risk analysis system
- 🔍 Search functionality
- 📈 Risk charts and timeline
- 🤖 AI suggestions via Groq

All powered by NASA's live asteroid data!

---

**Recommended:** Use Railway.app - it's the easiest and fastest option! 🚀
