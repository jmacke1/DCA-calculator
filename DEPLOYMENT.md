# Deployment Instructions for Render

This guide will walk you through deploying the DCA Calculator to Render's free tier.

## Prerequisites

1. A GitHub account
2. A Render account (sign up at https://render.com - free tier available)
3. Git installed on your computer

## Step 1: Push Code to GitHub

1. **Initialize Git repository** (if not already done):
   ```bash
   cd C:\Users\macke\claude-projects\DCA_calculator
   git init
   git add .
   git commit -m "Initial commit: DCA Calculator application"
   ```

2. **Create a new repository on GitHub**:
   - Go to https://github.com/new
   - Name it `dca-calculator`
   - Make it public (required for Render free tier)
   - Do NOT initialize with README (you already have one)
   - Click "Create repository"

3. **Push your code to GitHub**:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/dca-calculator.git
   git branch -M main
   git push -u origin main
   ```
   Replace `YOUR_USERNAME` with your GitHub username.

## Step 2: Deploy to Render

1. **Sign up/Login to Render**:
   - Go to https://render.com
   - Sign up or log in (you can use your GitHub account)

2. **Create a new Web Service**:
   - Click "New +" button in the top right
   - Select "Web Service"
   - Connect your GitHub repository:
     - Click "Connect account" if this is your first time
     - Grant Render access to your repositories
     - Find and select your `dca-calculator` repository

3. **Configure the Web Service**:
   Render should automatically detect the `render.yaml` file and pre-fill most settings, but verify:

   - **Name**: `dca-calculator` (or your preferred name)
   - **Region**: Oregon (or nearest to you)
   - **Branch**: `main`
   - **Root Directory**: Leave blank
   - **Environment**: `Python`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free

4. **Add Environment Variables** (Optional):
   Render will automatically set `PORT`, but you can add others if needed:
   - Click "Advanced" → "Add Environment Variable"
   - Add: `APP_ENV` = `production`
   - Add: `PYTHON_VERSION` = `3.10.0`

5. **Deploy**:
   - Click "Create Web Service"
   - Render will start building and deploying your app
   - This will take 2-5 minutes for the first deployment
   - You can watch the logs in real-time

## Step 3: Access Your Application

Once deployment is complete:

1. Your app will be available at: `https://dca-calculator.onrender.com`
   (Or whatever name you chose followed by `.onrender.com`)

2. Render will show you the URL at the top of your service dashboard

3. Click the URL to open your DCA Calculator!

## Important Notes

### Free Tier Limitations

- **Spin down on idle**: The free tier spins down after 15 minutes of inactivity
- **Cold starts**: First request after idle takes 30-60 seconds to wake up
- **No persistent storage**: Cache files will be cleared on restarts
- This is perfect for demo/sharing purposes but not production use

### Automatic Deployments

- Every push to your `main` branch on GitHub will trigger an automatic redeployment
- You can disable this in Render settings if you prefer manual deployments

### Monitoring

- Check logs: Click "Logs" tab in your Render dashboard
- Check metrics: Click "Metrics" tab to see request counts, response times, etc.

### Custom Domain (Optional)

If you want a custom domain instead of `.onrender.com`:
1. Go to "Settings" in your Render service
2. Scroll to "Custom Domain"
3. Follow the instructions to add your domain

## Updating Your Application

To make changes and redeploy:

1. Make changes to your local code
2. Commit and push to GitHub:
   ```bash
   git add .
   git commit -m "Description of your changes"
   git push
   ```
3. Render will automatically rebuild and deploy within 2-3 minutes

## Troubleshooting

### Build Failed

- Check the logs in Render dashboard
- Common issues:
  - Missing dependencies in `requirements.txt`
  - Python version mismatch
  - Syntax errors in code

### App Not Loading

- Check if the service is running (green checkmark in dashboard)
- If it's idle (gray), click the URL to wake it up
- Check logs for runtime errors

### 500 Internal Server Error

- Check Render logs for Python exceptions
- Verify all environment variables are set correctly
- Ensure cache and export directories can be created

### CORS Errors

- Verify the production URL in `backend/config.py` matches your actual Render URL
- If you chose a different service name, update `ALLOWED_ORIGINS` in `config.py`

## Support

- Render Documentation: https://render.com/docs
- DCA Calculator Issues: Check your GitHub repository issues

## Sharing Your Application

Once deployed, you can share the URL with anyone:
- Example: `https://dca-calculator.onrender.com`
- No login required for users
- First request may be slow if the app was idle

Users can:
- Calculate DCA returns for any stock
- Compare DCA vs Lump Sum strategies
- Export results to CSV
- View interactive charts
