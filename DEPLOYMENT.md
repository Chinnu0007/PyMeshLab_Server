# Deployment Guide: GitHub + Render

This guide will walk you through deploying your PyMeshLab server to Render using GitHub.

## Prerequisites

- [ ] GitHub account ([sign up here](https://github.com/join))
- [ ] Render account ([sign up here](https://render.com/register))
- [ ] Git installed on your computer ([download here](https://git-scm.com/downloads))

## Part 1: Push Code to GitHub

### Step 1: Create GitHub Repository

1. Go to [https://github.com/new](https://github.com/new)
2. Fill in the details:
   - **Repository name**: `pymeshlab-server` (or your choice)
   - **Description**: "3D mesh reconstruction server using PyMeshLab"
   - **Visibility**: Public or Private (both work with Render)
   - **DO NOT** check "Initialize with README" (we already have one)
3. Click **"Create repository"**

### Step 2: Push Your Code

Open a terminal/command prompt in your project directory and run:

```bash
# Navigate to your project folder
cd pymeshlab-server

# Initialize git repository
git init

# Add all files
git add .

# Commit the files
git commit -m "Initial commit: PyMeshLab reconstruction server"

# Rename branch to main (if needed)
git branch -M main

# Add your GitHub repository as remote
# Replace YOUR_USERNAME and YOUR_REPO with your actual GitHub username and repo name
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git

# Push to GitHub
git push -u origin main
```

**Note**: If this is your first time using Git, you might need to configure your identity:
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

If prompted for credentials, use your GitHub username and a [Personal Access Token](https://github.com/settings/tokens) (not your password).

### Step 3: Verify on GitHub

1. Go to your repository: `https://github.com/YOUR_USERNAME/YOUR_REPO`
2. You should see all your files including:
   - `app.py`
   - `requirements.txt`
   - `Procfile`
   - `README.md`
   - etc.

---

## Part 2: Deploy to Render

### Step 1: Sign Up/Login to Render

1. Go to [https://render.com](https://render.com)
2. Click **"Get Started"** or **"Sign In"**
3. Sign up with GitHub (recommended) or email
4. If using GitHub, authorize Render to access your repositories

### Step 2: Create a New Web Service

1. From your Render dashboard, click the **"New +"** button (top right)
2. Select **"Web Service"**
3. You'll see your GitHub repositories listed

### Step 3: Connect Your Repository

1. Find your `pymeshlab-server` repository in the list
2. Click **"Connect"**
3. If you don't see your repository:
   - Click **"Configure account"** 
   - Grant Render access to the repository
   - Return to Render and refresh

### Step 4: Configure Your Service

Fill in the following settings:

**Basic Settings:**
- **Name**: `pymeshlab-server` (or your preferred name)
  - This will be part of your URL: `pymeshlab-server.onrender.com`
- **Region**: Choose closest to your users (e.g., Oregon, Frankfurt, Singapore)
- **Branch**: `main`
- **Root Directory**: Leave blank (unless your code is in a subdirectory)

**Build & Deploy Settings:**
- **Runtime**: `Python 3`
- **Build Command**: 
  ```
  pip install -r requirements.txt
  ```
- **Start Command**: 
  ```
  gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 300
  ```

**Instance Type:**
- **Free**: Good for testing (sleeps after 15 min of inactivity)
- **Starter ($7/mo)**: Always on, better for development
- **Standard ($25/mo)**: Recommended for production use

**Advanced Settings** (click "Advanced")
- **Health Check Path**: `/health`
- **Auto-Deploy**: `Yes` (deploy automatically on git push)

### Step 5: Add Environment Variables (Optional)

If you need any environment variables, click **"Add Environment Variable"**:
- Example: `PYTHON_VERSION` = `3.11.0`

### Step 6: Deploy!

1. Review all settings
2. Click **"Create Web Service"**
3. Render will now:
   - Clone your repository
   - Install dependencies (this takes 5-10 minutes first time)
   - Start your server

### Step 7: Monitor Deployment

Watch the logs in real-time:
- You'll see the build process
- Installation of packages
- Server starting up
- Look for: `"PyMeshLab Reconstruction Server"` message

**Deployment is complete when you see:**
- Status changes to **"Live"** (green indicator)
- Your service URL is active

---

## Part 3: Test Your Deployment

### Get Your Service URL

Your service will be available at:
```
https://YOUR-SERVICE-NAME.onrender.com
```

Example: `https://pymeshlab-server.onrender.com`

### Test 1: Health Check

Open your browser or use curl:
```bash
curl https://YOUR-SERVICE-NAME.onrender.com/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "pymeshlab-server",
  "version": "1.0"
}
```

### Test 2: Reconstruction API

Use the test script:
```bash
python test_server.py https://YOUR-SERVICE-NAME.onrender.com your_file.ply medium
```

Or use curl:
```bash
curl -X POST \
  -F "file=@your_pointcloud.ply" \
  -F "quality=medium" \
  https://YOUR-SERVICE-NAME.onrender.com/reconstruct \
  --output reconstructed.ply
```

---

## Part 4: Ongoing Management

### Updating Your Code

When you make changes:

```bash
# Make your changes to the code
# Then commit and push

git add .
git commit -m "Description of changes"
git push
```

If Auto-Deploy is enabled, Render will automatically deploy the new version.

### Viewing Logs

1. Go to your Render dashboard
2. Click on your service
3. Click **"Logs"** tab to see real-time logs

### Monitoring Performance

In Render dashboard, you can see:
- CPU usage
- Memory usage
- Request metrics
- Response times

### Scaling

To handle more traffic:
1. Upgrade to a higher tier plan
2. Or adjust workers in Start Command:
   ```
   gunicorn app:app --bind 0.0.0.0:$PORT --workers 4 --timeout 300
   ```

---

## Troubleshooting

### Issue: Build fails

**Check the logs for errors:**
1. Missing dependencies → Add to `requirements.txt`
2. Python version issues → Check `runtime.txt`
3. Build timeout → Contact Render support

### Issue: Service shows "Deployed" but not responding

**Possible causes:**
1. Port binding issue → Ensure using `$PORT` variable
2. Firewall → Check Render health check path
3. Application crash → Check application logs

### Issue: Requests timeout

**Solutions:**
1. Increase timeout in Start Command: `--timeout 600`
2. Use lower quality settings for faster processing
3. Upgrade to a higher tier for more resources

### Issue: Out of memory

**Solutions:**
1. Reduce file size limit in `app.py`
2. Use lower quality settings
3. Upgrade to plan with more RAM (Standard or above)

### Issue: "Free instance sleeping"

Free tier instances sleep after 15 minutes of inactivity:
- First request will take 30-60 seconds to wake
- Upgrade to Starter ($7/mo) or higher for always-on service

---

## Security Best Practices

1. **Use HTTPS**: Render provides free SSL automatically
2. **Environment Variables**: Store sensitive data in Render's environment variables
3. **Rate Limiting**: Consider adding rate limiting for production
4. **Authentication**: Add API key authentication if needed

---

## Cost Estimation

| Plan | Cost | CPU | RAM | Best For |
|------|------|-----|-----|----------|
| Free | $0 | Shared | 512MB | Testing |
| Starter | $7/mo | 0.5 CPU | 512MB | Development |
| Standard | $25/mo | 1 CPU | 2GB | Production |
| Pro | $85/mo | 2 CPU | 4GB | High traffic |

**Recommendation**: Start with Starter plan for development, upgrade to Standard for production.

---

## Next Steps

1. ✅ Deploy to Render
2. Test with real PLY files
3. Monitor performance and costs
4. Add authentication if needed
5. Set up custom domain (optional)
6. Configure alerts for downtime

---

## Support

- **Render Documentation**: [https://render.com/docs](https://render.com/docs)
- **GitHub Issues**: Open an issue in your repository
- **Render Support**: Available in dashboard (paid plans)

---

## Quick Reference Commands

```bash
# Push updates to GitHub
git add .
git commit -m "Update message"
git push

# Test health check
curl https://YOUR-SERVICE.onrender.com/health

# Test reconstruction
curl -X POST \
  -F "file=@test.ply" \
  -F "quality=medium" \
  https://YOUR-SERVICE.onrender.com/reconstruct \
  -o result.ply

# View logs
# Go to Render dashboard → Your Service → Logs tab
```

---

Good luck with your deployment! 🚀
