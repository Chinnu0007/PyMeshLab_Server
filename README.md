# PyMeshLab Reconstruction Server

A Flask-based web service for 3D mesh reconstruction from point clouds using PyMeshLab and Screened Poisson reconstruction.

## Features

- **Poisson Surface Reconstruction**: High-quality mesh generation from point cloud data
- **Multiple Quality Levels**: From low (fast) to extreme (highest quality)
- **Color Transfer**: Preserves vertex colors from original point cloud
- **Post-Processing**: Automatic smoothing and cleanup
- **Health Check Endpoint**: Monitor service status
- **Large File Support**: Handles files up to 500MB

## API Endpoints

### Health Check
```
GET /health
```
Returns service status and version information.

### Mesh Reconstruction
```
POST /reconstruct
Content-Type: multipart/form-data

Parameters:
  - file: PLY file (required)
  - quality: low|medium|high|veryhigh|ultra|extreme (optional, default: medium)
  - algorithm: poisson (optional, default: poisson)
```

Returns reconstructed mesh as PLY file with response headers:
- `X-Processing-Time`: Processing duration in seconds
- `X-Vertex-Count`: Number of vertices in output mesh
- `X-Face-Count`: Number of faces in output mesh

## Quality Settings

| Quality | Depth | Samples/Node | Smoothing Steps | Use Case |
|---------|-------|--------------|-----------------|----------|
| low | 8 | 1.5 | 3 | Quick previews |
| medium | 9 | 3.0 | 5 | Standard quality |
| high | 10 | 5.0 | 8 | High detail |
| veryhigh | 11 | 7.0 | 10 | Very high detail |
| ultra | 12 | 10.0 | 12 | Maximum quality |
| extreme | 14 | 15.0 | 15 | Production quality |

## Deployment to Render

### Step 1: Push to GitHub

1. **Create a new GitHub repository**
   - Go to [GitHub](https://github.com/new)
   - Name your repository (e.g., `pymeshlab-server`)
   - Make it public or private
   - Don't initialize with README (we have one)

2. **Initialize and push your code**
   ```bash
   cd pymeshlab-server
   git init
   git add .
   git commit -m "Initial commit: PyMeshLab server"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   git push -u origin main
   ```

### Step 2: Deploy on Render

1. **Sign up/Login to Render**
   - Go to [render.com](https://render.com)
   - Sign up or login (can use GitHub account)

2. **Create New Web Service**
   - Click "New +" button
   - Select "Web Service"
   - Connect your GitHub repository
   - Select the `pymeshlab-server` repository

3. **Configure the Service**
   - **Name**: `pymeshlab-server` (or your choice)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 300`
   - **Plan**: Choose your plan (Free tier available, but Standard recommended for performance)

4. **Advanced Settings** (Optional but Recommended)
   - **Health Check Path**: `/health`
   - **Auto-Deploy**: Enable for automatic deployments on git push

5. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment (first deployment takes 5-10 minutes)

### Step 3: Test Your Deployment

Once deployed, your service will be available at: `https://your-service-name.onrender.com`

Test the health check:
```bash
curl https://your-service-name.onrender.com/health
```

Test reconstruction (example with curl):
```bash
curl -X POST \
  -F "file=@your_pointcloud.ply" \
  -F "quality=medium" \
  https://your-service-name.onrender.com/reconstruct \
  --output reconstructed.ply
```

## Local Development

### Setup
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run Server
```bash
python app.py
```

Server will be available at `http://localhost:5000`

### Test Locally
```bash
# Health check
curl http://localhost:5000/health

# Reconstruction
curl -X POST \
  -F "file=@test.ply" \
  -F "quality=medium" \
  http://localhost:5000/reconstruct \
  --output result.ply
```

## Technical Details

### Reconstruction Pipeline
1. Upload PLY point cloud file
2. Compute surface normals (k=20 neighbors)
3. Screened Poisson reconstruction
4. Transfer vertex colors from point cloud
5. Remove small disconnected components
6. Apply Taubin smoothing (volume preservation)
7. Apply Laplacian smoothing (surface smoothing)
8. Export as ASCII PLY with vertex colors

### Dependencies
- **Flask**: Web framework
- **PyMeshLab**: 3D mesh processing
- **NumPy**: Numerical computations
- **Gunicorn**: Production WSGI server

## Performance Notes

- Processing time varies by quality level and point cloud size
- Free tier on Render may be slower due to shared resources
- Standard plan recommended for production use
- Consider implementing request queuing for high traffic

## Troubleshooting

### Issue: Deployment fails
- Check Render logs for specific errors
- Ensure all dependencies are in `requirements.txt`
- Verify Python version compatibility

### Issue: Timeout errors
- Increase timeout in Procfile: `--timeout 600`
- Use lower quality settings for faster processing
- Consider upgrading to a higher Render plan

### Issue: Out of memory
- Reduce file size limits in `app.py`
- Use lower quality settings
- Upgrade to Render plan with more RAM

## License

MIT License - Feel free to use and modify

## Contributing

Contributions welcome! Please open an issue or submit a pull request.

## Support

For issues or questions, please open an issue on GitHub.
