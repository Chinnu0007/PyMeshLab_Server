#!/usr/bin/env python3
"""
Test script for PyMeshLab Reconstruction Server
Usage: python test_server.py <server_url> <ply_file_path>
Example: python test_server.py http://localhost:5000 test.ply
"""

import sys
import requests
import time

def test_health(base_url):
    """Test the health endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Health check passed: {data}")
            return True
        else:
            print(f"✗ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Health check error: {e}")
        return False

def test_reconstruction(base_url, ply_file_path, quality="medium"):
    """Test the reconstruction endpoint"""
    print(f"\nTesting reconstruction with {ply_file_path}...")
    print(f"Quality: {quality}")
    
    try:
        with open(ply_file_path, 'rb') as f:
            files = {'file': f}
            data = {'quality': quality}
            
            print("Uploading file and starting reconstruction...")
            start_time = time.time()
            
            response = requests.post(
                f"{base_url}/reconstruct",
                files=files,
                data=data,
                timeout=600  # 10 minute timeout
            )
            
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                # Save the result
                output_file = f"reconstructed_{quality}.ply"
                with open(output_file, 'wb') as out:
                    out.write(response.content)
                
                # Get headers
                processing_time = response.headers.get('X-Processing-Time', 'N/A')
                vertex_count = response.headers.get('X-Vertex-Count', 'N/A')
                face_count = response.headers.get('X-Face-Count', 'N/A')
                
                print(f"✓ Reconstruction successful!")
                print(f"  Processing time: {processing_time}s")
                print(f"  Total time: {elapsed:.2f}s")
                print(f"  Vertices: {vertex_count}")
                print(f"  Faces: {face_count}")
                print(f"  Output saved to: {output_file}")
                print(f"  File size: {len(response.content)} bytes")
                return True
            else:
                print(f"✗ Reconstruction failed: {response.status_code}")
                print(f"  Response: {response.text}")
                return False
                
    except FileNotFoundError:
        print(f"✗ File not found: {ply_file_path}")
        return False
    except requests.exceptions.Timeout:
        print(f"✗ Request timeout (took longer than 10 minutes)")
        return False
    except Exception as e:
        print(f"✗ Reconstruction error: {e}")
        return False

def main():
    if len(sys.argv) < 3:
        print("Usage: python test_server.py <server_url> <ply_file_path> [quality]")
        print("Example: python test_server.py http://localhost:5000 test.ply medium")
        print("\nQuality options: low, medium, high, veryhigh, ultra, extreme")
        sys.exit(1)
    
    base_url = sys.argv[1].rstrip('/')
    ply_file = sys.argv[2]
    quality = sys.argv[3] if len(sys.argv) > 3 else "medium"
    
    print("=" * 60)
    print("PyMeshLab Reconstruction Server Test")
    print("=" * 60)
    print(f"Server: {base_url}")
    print(f"PLY File: {ply_file}")
    print(f"Quality: {quality}")
    print("=" * 60)
    
    # Test health
    health_ok = test_health(base_url)
    
    if not health_ok:
        print("\n✗ Server appears to be down or unreachable")
        sys.exit(1)
    
    # Test reconstruction
    reconstruction_ok = test_reconstruction(base_url, ply_file, quality)
    
    print("\n" + "=" * 60)
    if health_ok and reconstruction_ok:
        print("✓ All tests passed!")
    else:
        print("✗ Some tests failed")
        sys.exit(1)

if __name__ == "__main__":
    main()
