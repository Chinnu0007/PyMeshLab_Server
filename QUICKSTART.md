# Quick Start Guide

Get your PyMeshLab server running in 5 minutes!

## 🚀 Fast Track Deployment

### 1. Push to GitHub (2 minutes)

```bash
# In your project directory
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/pymeshlab-server.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Deploy on Render (2 minutes)

1. Go to [render.com](https://render.com) and sign in with GitHub
2. Click **"New +"** → **"Web Service"**
3. Select your `pymeshlab-server` repository
4. Use these settings:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 300`
   - **Health Check Path**: `/health`
5. Click **"Create Web Service"**

### 3. Test (1 minute)

```bash
# Health check
curl https://your-service.onrender.com/health

# Test reconstruction
python generate_sample.py test.ply 1000
python test_server.py https://your-service.onrender.com test.ply
```

## 📝 That's It!

Your server is now live at: `https://your-service.onrender.com`

## 📚 Next Steps

- Read [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions
- See [README.md](README.md) for full API documentation
- Test with your own PLY files

## 🆘 Having Issues?

**Build failed?**
- Check Render logs for errors
- Ensure all files were committed to GitHub

**Service not responding?**
- Wait 2-3 minutes for initial deployment
- Check health endpoint: `/health`

**Need help?**
- See [DEPLOYMENT.md](DEPLOYMENT.md) troubleshooting section
- Check Render documentation

## 💡 Tips

- **Free tier**: Sleeps after 15 min (first request takes 30-60s)
- **Starter plan** ($7/mo): Always on, recommended for dev
- **Standard plan** ($25/mo): Recommended for production

Happy meshing! 🎨
