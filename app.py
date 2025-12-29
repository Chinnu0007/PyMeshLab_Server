from flask import Flask, request, jsonify, send_file
import pymeshlab
import numpy as np
import tempfile
import os
import time
import logging

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "pymeshlab-server",
        "version": "1.0"
    }), 200


@app.route('/reconstruct', methods=['POST'])
def reconstruct_mesh():
    """
    Accept PLY file upload (multipart/form-data)
    Form fields:
      - file: PLY file
      - quality: low/medium/high (optional, default: medium)
      - algorithm: poisson (optional, default: poisson)
    
    Returns PLY file with reconstructed mesh
    """
    start_time = time.time()
    
    try:
        # Check if file is in request
        if 'file' not in request.files:
            logger.error("No file in request")
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        if file.filename == '':
            logger.error("Empty filename")
            return jsonify({"error": "No file selected"}), 400
        
        # Get parameters
        quality = request.form.get('quality', 'medium').lower()
        algorithm = request.form.get('algorithm', 'poisson').lower()
        
        logger.info(f"Received file: {file.filename}, quality: {quality}, algorithm: {algorithm}")
        
        # Map quality to depth and smoothing settings
        quality_settings = {
            'low': {
                'depth': 8,
                'samplespernode': 1.5,
                'smoothing_steps': 3,
                'hc_smoothing': True
            },
            'medium': {
                'depth': 9,
                'samplespernode': 3.0,
                'smoothing_steps': 5,
                'hc_smoothing': True
            },
            'high': {
                'depth': 10,
                'samplespernode': 5.0,
                'smoothing_steps': 8,
                'hc_smoothing': True
            },
            'veryhigh': {
                'depth': 11,
                'samplespernode': 7.0,
                'smoothing_steps': 10,
                'hc_smoothing': True
            },
            'ultra': {
                'depth': 12,
                'samplespernode': 10.0,
                'smoothing_steps': 12,
                'hc_smoothing': True
            },
            'extreme': {
                'depth': 14,
                'samplespernode': 15.0,
                'smoothing_steps': 15,
                'hc_smoothing': True
            }
        }
        
        settings = quality_settings.get(quality, quality_settings['medium'])
        depth = settings['depth']
        
        logger.info(f"Using reconstruction depth: {depth}, smoothing: {settings['smoothing_steps']} steps")
        
        # Save uploaded file temporarily
        input_temp = tempfile.NamedTemporaryFile(suffix='.ply', delete=False)
        output_temp = tempfile.NamedTemporaryFile(suffix='.ply', delete=False)
        
        input_path = input_temp.name
        output_path = output_temp.name
        input_temp.close()
        output_temp.close()
        
        # Save the uploaded file
        file.save(input_path)
        logger.info(f"Saved input to {input_path}")
        
        # Process with PyMeshLab
        ms = pymeshlab.MeshSet()
        ms.load_new_mesh(input_path)
        
        point_count = ms.current_mesh().vertex_number()
        logger.info(f"Loaded {point_count} points")
        
        # Debug: List available normal computation methods
        normal_methods = [m for m in dir(ms) if 'normal' in m.lower()]
        logger.debug(f"Available normal methods: {normal_methods}")
        
        # Compute normals - REQUIRED for Poisson reconstruction
        logger.info("Computing normals for point cloud...")
        try:
            # Try the correct method name for newer PyMeshLab
            ms.compute_normal_for_point_clouds(
                k=20,
                smoothiter=0,
                flipflag=True,
                viewpos=[0.0, 0.0, 0.0]
            )
            logger.info("✓ Normals computed successfully")
        except AttributeError:
            # Try alternative method names
            try:
                logger.info("Trying alternative normal computation method...")
                ms.compute_normals_for_point_sets(
                    k=20,
                    smoothiter=0,
                    flipflag=True,
                    viewpos=[0.0, 0.0, 0.0]
                )
                logger.info("✓ Normals computed successfully")
            except AttributeError:
                # Last resort - estimate normals using filters
                try:
                    logger.info("Trying point cloud normal estimation...")
                    ms.apply_filter('compute_normal_for_point_clouds', k=20)
                    logger.info("✓ Normals computed successfully")
                except:
                    logger.error("❌ Could not compute normals - Poisson will likely fail")
                    raise Exception("Cannot compute normals for point cloud. Poisson reconstruction requires normals.")
        
        # Store point cloud reference for color transfer
        point_cloud_id = ms.current_mesh_id()
        
        # Screened Poisson reconstruction
        logger.info(f"Running Poisson reconstruction (depth {depth})...")
        ms.generate_surface_reconstruction_screened_poisson(
            depth=depth,
            fulldepth=5,
            cgdepth=0,
            scale=1.1,
            samplespernode=settings['samplespernode'],
            pointweight=4.0,
            iters=8,
            confidence=False,
            preclean=False  # Already have normals
        )
        
        # Get the reconstructed mesh (last mesh)
        logger.info(f"Total meshes in set: {ms.mesh_number()}")
        
        # The Poisson reconstruction creates a new mesh
        if ms.mesh_number() > 0:
            ms.set_current_mesh(ms.mesh_number() - 1)
            mesh = ms.current_mesh()
            vertex_count = mesh.vertex_number()
            face_count = mesh.face_number()
            
            logger.info(f"Reconstruction complete: {vertex_count} vertices, {face_count} faces")
            
            # Transfer vertex colors from point cloud to mesh
            logger.info("Transferring vertex colors from point cloud...")
            try:
                # Use the correct filter name for color transfer
                ms.transfer_attributes_per_vertex(
                    sourcemesh=point_cloud_id,
                    targetmesh=ms.current_mesh_id(),
                    colortransfer=True,
                    qualitytransfer=False
                )
                logger.info("✓ Colors transferred successfully")
                
            except (AttributeError, Exception) as color_err:
                logger.warning(f"⚠️ Color transfer failed: {color_err}")
                logger.info("Attempting alternative method...")
                
                try:
                    # Alternative: Use vertex attribute transfer
                    ms.transfer_vertex_attributes_to_texture_per_vertex(
                        sourcemesh=point_cloud_id,
                        targetmesh=ms.current_mesh_id()
                    )
                    logger.info("✓ Alternative color transfer successful")
                except Exception as e2:
                    logger.warning(f"⚠️ All color transfer methods failed")
                    logger.warning("Mesh will be generated without vertex colors")
            
            # Post-processing: Smoothing
            logger.info("Post-processing: Applying smoothing...")
            
            # Remove small disconnected components
            ms.meshing_remove_connected_component_by_face_number(
                mincomponentsize=100
            )
            
            # Apply Taubin smoothing (preserves volume)
            logger.info("Applying Taubin smoothing for volume preservation...")
            try:
                ms.apply_coord_taubin_smoothing(
                    stepsmoothnum=10,
                    lambda_=0.5,
                    mu=-0.53,
                    selected=False
                )
            except (TypeError, AttributeError) as e:
                # Try with alternative parameter name
                try:
                    ms.apply_coord_taubin_smoothing(
                        step=10,
                        lambda_=0.5,
                        mu=-0.53,
                        selected=False
                    )
                except Exception as e2:
                    logger.warning(f"Taubin smoothing failed: {e2}")
            
            # Apply Laplacian smoothing
            logger.info(f"Applying Laplacian smoothing ({settings['smoothing_steps']} iterations)...")
            try:
                ms.apply_coord_laplacian_smoothing(
                    stepsmoothnum=settings['smoothing_steps'],
                    boundary=True,
                    cotangentweight=False,
                    selected=False
                )
                logger.info("✓ Laplacian smoothing complete")
            except (TypeError, AttributeError) as e:
                # Try with alternative parameter name
                try:
                    ms.apply_coord_laplacian_smoothing(
                        step=settings['smoothing_steps'],
                        boundary=True,
                        cotangentweight=False,
                        selected=False
                    )
                    logger.info("✓ Laplacian smoothing complete")
                except Exception as e2:
                    logger.warning(f"Laplacian smoothing failed: {e2}")
            
            logger.info("✓ Smoothing complete")
            
            # Save to output file in ASCII format (for easier parsing on iOS)
            logger.info("Saving mesh in ASCII PLY format with vertex colors...")
            ms.save_current_mesh(
                output_path,
                save_vertex_color=True,
                save_vertex_normal=True,
                save_face_color=False,
                binary=False  # Force ASCII format
            )
            logger.info(f"Saved mesh to {output_path}")
            
            # Verify file was written
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                logger.info(f"Output file size: {file_size} bytes")
            else:
                logger.error("Output file was not created!")
        else:
            logger.error("No mesh was generated!")
            raise Exception("Poisson reconstruction produced no output mesh")
        
        elapsed = time.time() - start_time
        logger.info(f"Total processing time: {elapsed:.2f}s")
        
        # Send the file back
        response_headers = {
            'X-Processing-Time': str(elapsed),
            'X-Vertex-Count': str(vertex_count),
            'X-Face-Count': str(face_count)
        }
        
        # Read file and send it, then clean up
        with open(output_path, 'rb') as f:
            file_data = f.read()
        
        logger.info(f"Sending {len(file_data)} bytes back to client")
        
        # Cleanup temp files before sending
        try:
            if os.path.exists(input_path):
                os.unlink(input_path)
            if os.path.exists(output_path):
                os.unlink(output_path)
        except Exception as cleanup_err:
            logger.warning(f"Cleanup error: {cleanup_err}")
        
        # Create response with file data
        from io import BytesIO
        return send_file(
            BytesIO(file_data),
            mimetype='application/octet-stream',
            as_attachment=True,
            download_name='reconstructed.ply',
            max_age=0
        ), 200, response_headers
        
    except Exception as e:
        logger.error(f"Error: {str(e)}", exc_info=True)
        
        # Cleanup on error
        try:
            if 'input_path' in locals() and os.path.exists(input_path):
                os.unlink(input_path)
            if 'output_path' in locals() and os.path.exists(output_path):
                os.unlink(output_path)
        except:
            pass
            
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("==============================================")
    print(" PyMeshLab Reconstruction Server ")
    print("==============================================")
    print(" http://0.0.0.0:5000")
    print("==============================================")
    
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        threaded=True  # Enable threading for better performance
    )
