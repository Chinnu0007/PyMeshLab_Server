#!/usr/bin/env python3
"""
Generate sample PLY point cloud for testing
Creates a simple sphere point cloud
"""

import numpy as np
import sys

def generate_sphere_pointcloud(n_points=5000, radius=1.0, noise=0.01):
    """Generate a sphere point cloud with colors"""
    points = []
    colors = []
    
    # Generate random points on sphere surface
    for _ in range(n_points):
        # Random spherical coordinates
        theta = np.random.uniform(0, 2 * np.pi)
        phi = np.random.uniform(0, np.pi)
        
        # Convert to Cartesian
        x = radius * np.sin(phi) * np.cos(theta)
        y = radius * np.sin(phi) * np.sin(theta)
        z = radius * np.cos(phi)
        
        # Add noise
        x += np.random.normal(0, noise)
        y += np.random.normal(0, noise)
        z += np.random.normal(0, noise)
        
        # Color based on position (normalized to 0-255)
        r = int((x + radius) / (2 * radius) * 255)
        g = int((y + radius) / (2 * radius) * 255)
        b = int((z + radius) / (2 * radius) * 255)
        
        points.append([x, y, z])
        colors.append([r, g, b])
    
    return np.array(points), np.array(colors)

def save_ply(filename, points, colors):
    """Save point cloud as PLY file"""
    with open(filename, 'w') as f:
        # Header
        f.write("ply\n")
        f.write("format ascii 1.0\n")
        f.write(f"element vertex {len(points)}\n")
        f.write("property float x\n")
        f.write("property float y\n")
        f.write("property float z\n")
        f.write("property uchar red\n")
        f.write("property uchar green\n")
        f.write("property uchar blue\n")
        f.write("end_header\n")
        
        # Data
        for point, color in zip(points, colors):
            f.write(f"{point[0]} {point[1]} {point[2]} {color[0]} {color[1]} {color[2]}\n")

def main():
    if len(sys.argv) > 1:
        output_file = sys.argv[1]
    else:
        output_file = "sample_sphere.ply"
    
    n_points = int(sys.argv[2]) if len(sys.argv) > 2 else 5000
    
    print(f"Generating sphere point cloud with {n_points} points...")
    points, colors = generate_sphere_pointcloud(n_points=n_points)
    
    print(f"Saving to {output_file}...")
    save_ply(output_file, points, colors)
    
    print(f"✓ Done! Created {output_file}")
    print(f"  Points: {len(points)}")
    print(f"  File size: ~{len(points) * 50} bytes")
    print(f"\nTest with: python test_server.py http://localhost:5000 {output_file}")

if __name__ == "__main__":
    main()
