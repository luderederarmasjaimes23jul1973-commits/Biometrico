"""
Real Dermalog SDK Integration Module
Uses actual DermalogFaceDetection2 and DermalogFaceRecognition3 libraries
"""

import sys
import os
from pathlib import Path
import base64
from io import BytesIO
from PIL import Image
import json

# Add SDK path for imports
sdk_path = Path(__file__).parent
sys.path.insert(0, str(sdk_path))

try:
    from sdk_wrapper import FaceSDK, DermalogSDKError
except ImportError as e:
    print(f"ERROR: Could not import sdk_wrapper.py: {e}")
    raise


class DermalogBiometricEngine:
    """
    High-level wrapper for Dermalog facial recognition
    Uses real SDK, NOT simulations
    """
    
    def __init__(self):
        """Initialize the real Dermalog SDK"""
        self.sdk = FaceSDK()
        self.templates_cache = {}  # {name: template_data}
        self.faces_metadata = {}   # {name: {quality, landmarks_count, pose}}
        self._initialized = False
        
    def initialize(self):
        """Initialize SDK and handles"""
        try:
            success = self.sdk.initialize()
            if not success:
                raise RuntimeError("Failed to initialize Dermalog SDK")
            self._initialized = True
            print("[OK] Dermalog SDK initialized successfully")
            return True
        except Exception as e:
            print(f"[ERROR] SDK initialization error: {e}")
            return False
    
    def cleanup(self):
        """Clean up SDK resources"""
        if self._initialized:
            try:
                self.sdk.uninitialize()
                self._initialized = False
                print("[✓] SDK cleanup complete")
            except Exception as e:
                print(f"[!] Cleanup warning: {e}")
    
    def register_face(self, name: str, image_base64: str) -> dict:
        """
        Register a face using REAL SDK face encoding
        
        Args:
            name: Person's name
            image_base64: Base64 encoded JPEG image
            
        Returns:
            {
                'success': bool,
                'name': str,
                'message': str,
                'quality': float,
                'landmarks_count': int,
                'pose': {'roll': float, 'pitch': float, 'yaw': float},
                'error': str (if failed)
            }
        """
        if not self._initialized:
            return {'success': False, 'error': 'SDK not initialized', 'name': name}
        
        try:
            # Decode image and normalize (resize/convert) to avoid native crashes on very large files
            raw_data = base64.b64decode(image_base64.split(',')[1] if ',' in image_base64 else image_base64)
            from PIL import Image
            import io, tempfile

            img = Image.open(io.BytesIO(raw_data)).convert('RGB')
            max_dim = 1600
            if max(img.size) > max_dim:
                img.thumbnail((max_dim, max_dim))

            tmpf = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
            temp_file = tmpf.name
            tmpf.close()

            # Save normalized JPEG
            with open(temp_file, 'wb') as f:
                bio = io.BytesIO()
                img.save(bio, format='JPEG', quality=90)
                f.write(bio.getvalue())

            try:
                # Detect and encode face using REAL SDK
                template_data = self.sdk.create_face_template_from_file(temp_file)
                
                if template_data is None:
                    return {
                        'success': False,
                        'name': name,
                        'error': 'No face detected in image',
                        'message': 'Unable to detect face - try different lighting'
                    }
                
                # Get face details for metadata
                faces = self.sdk.detect_faces_in_file(temp_file)
                face_info = faces[0] if faces else {}
                
                # Store template and metadata
                self.templates_cache[name] = template_data
                self.faces_metadata[name] = {
                    'quality': face_info.get('quality', -1),
                    'landmarks_count': len(face_info.get('keypoints', [])),
                    'pose': face_info.get('pose', {'roll': 0, 'pitch': 0, 'yaw': 0}),
                    'template_size': len(template_data) if template_data else 0
                }
                
                return {
                    'success': True,
                    'name': name,
                    'message': f'Face registered successfully',
                    'quality': face_info.get('quality', -1),
                    'landmarks_count': len(face_info.get('keypoints', [])),
                    'pose': face_info.get('pose', {'roll': 0, 'pitch': 0, 'yaw': 0})
                }
                
            finally:
                # Clean up temp file
                if os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except:
                        pass
        
        except DermalogSDKError as e:
            return {
                'success': False,
                'name': name,
                'error': f'SDK Error: {str(e)}',
                'message': 'Dermalog SDK error during registration'
            }
        except Exception as e:
            return {
                'success': False,
                'name': name,
                'error': str(e),
                'message': 'Error during face registration'
            }
    
    def recognize_face(self, image_base64: str, threshold: float = 0.5) -> dict:
        """
        Recognize a face using REAL SDK template matching
        
        Args:
            image_base64: Base64 encoded JPEG image
            threshold: Confidence threshold (0.0-1.0) for match
            
        Returns:
            {
                'match': bool,
                'name': str (if match),
                'score': float (0.0-1.0),
                'message': str,
                'candidates': [{name: str, score: float}, ...],
                'quality': float,
                'landmarks_count': int,
                'error': str (if failed)
            }
        """
        if not self._initialized:
            return {
                'match': False,
                'error': 'SDK not initialized',
                'message': 'System not ready'
            }
        
        if not self.templates_cache:
            return {
                'match': False,
                'error': 'No registered faces',
                'message': 'No faces registered yet'
            }
        
        try:
            # Decode and save query image
            raw_data = base64.b64decode(image_base64.split(',')[1] if ',' in image_base64 else image_base64)
            from PIL import Image
            import io, tempfile

            img = Image.open(io.BytesIO(raw_data)).convert('RGB')
            max_dim = 1600
            if max(img.size) > max_dim:
                img.thumbnail((max_dim, max_dim))

            tmpf = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
            temp_file = tmpf.name
            tmpf.close()

            # Save normalized JPEG
            with open(temp_file, 'wb') as f:
                bio = io.BytesIO()
                img.save(bio, format='JPEG', quality=90)
                f.write(bio.getvalue())
            
            try:
                # Detect face and get template
                query_template = self.sdk.create_face_template_from_file(temp_file)
                
                if query_template is None:
                    return {
                        'match': False,
                        'error': 'No face detected',
                        'message': 'Unable to detect face in query image'
                    }
                
                # Get face quality info
                faces = self.sdk.detect_faces_in_file(temp_file)
                query_face = faces[0] if faces else {}
                
                # Compare with all registered templates using REAL SDK matching
                candidates = []
                best_match = None
                best_score = 0.0
                
                for name, registered_template in self.templates_cache.items():
                    try:
                        # Use real SDK verifyTemplates - returns float score
                        raw_score = self.sdk.compare_faces(query_template, registered_template)
                        
                        # Normalize score to 0-1 range (SDK typically returns 0-1)
                        score = max(0.0, min(1.0, raw_score))
                        
                        candidates.append({
                            'name': name,
                            'score': score,
                            'metadata': self.faces_metadata.get(name, {})
                        })
                        
                        if score > best_score:
                            best_score = score
                            best_match = name
                    
                    except Exception as e:
                        print(f"[!] Comparison error for {name}: {e}")
                        continue
                
                # Sort candidates by score
                candidates.sort(key=lambda x: x['score'], reverse=True)
                
                # Determine if match meets threshold
                is_match = best_score >= threshold
                
                return {
                    'match': is_match,
                    'name': best_match if is_match else None,
                    'score': best_score,
                    'threshold': threshold,
                    'message': f'{"Match found" if is_match else "No match"}: {best_score:.2%} confidence',
                    'candidates': [
                        {'name': c['name'], 'score': c['score']}
                        for c in candidates[:5]  # Top 5 candidates
                    ],
                    'quality': query_face.get('quality', -1),
                    'landmarks_count': len(query_face.get('keypoints', []))
                }
            
            finally:
                # Clean up temp file
                if os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except:
                        pass
        
        except DermalogSDKError as e:
            return {
                'match': False,
                'error': f'SDK Error: {str(e)}',
                'message': 'Dermalog SDK error during recognition'
            }
        except Exception as e:
            return {
                'match': False,
                'error': str(e),
                'message': 'Error during face recognition'
            }
    
    def get_registered_faces(self) -> dict:
        """Get list of registered faces with metadata"""
        return {
            'faces': [
                {
                    'name': name,
                    'quality': self.faces_metadata.get(name, {}).get('quality', -1),
                    'landmarks_count': self.faces_metadata.get(name, {}).get('landmarks_count', 0),
                    'template_size': self.faces_metadata.get(name, {}).get('template_size', 0)
                }
                for name in self.templates_cache.keys()
            ],
            'count': len(self.templates_cache)
        }
    
    def delete_face(self, name: str) -> dict:
        """Remove a registered face"""
        if name in self.templates_cache:
            del self.templates_cache[name]
            if name in self.faces_metadata:
                del self.faces_metadata[name]
            return {'success': True, 'message': f'Face {name} deleted'}
        return {'success': False, 'error': f'Face {name} not found'}
    
    def analyze_image(self, image_base64: str) -> dict:
        """
        Analyze image for face detection and quality
        Returns landmark positions and pose
        """
        if not self._initialized:
            return {'success': False, 'error': 'SDK not initialized'}
        
        try:
            raw_data = base64.b64decode(image_base64.split(',')[1] if ',' in image_base64 else image_base64)
            from PIL import Image
            import io, tempfile

            img = Image.open(io.BytesIO(raw_data)).convert('RGB')
            max_dim = 1600
            if max(img.size) > max_dim:
                img.thumbnail((max_dim, max_dim))

            tmpf = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
            temp_file = tmpf.name
            tmpf.close()

            with open(temp_file, 'wb') as f:
                bio = io.BytesIO()
                img.save(bio, format='JPEG', quality=90)
                f.write(bio.getvalue())
            
            try:
                faces = self.sdk.detect_faces_in_file(temp_file)
                
                if not faces:
                    return {
                        'success': False,
                        'error': 'No faces detected',
                        'face_count': 0
                    }
                
                face = faces[0]
                
                return {
                    'success': True,
                    'face_count': len(faces),
                    'bounding_box': face.get('bounding_box', {}),
                    'landmarks_count': len(face.get('keypoints', [])),
                    'keypoints': face.get('keypoints', []),
                    'pose': face.get('pose', {}),
                    'quality': face.get('quality', -1),
                    'message': f'Detected face with {len(face.get("keypoints", []))} landmarks'
                }
            finally:
                if os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except:
                        pass
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_sdk_versions(self) -> dict:
        """Get Dermalog SDK component versions"""
        if not self._initialized:
            return {'error': 'SDK not initialized'}
        
        try:
            versions = self.sdk.get_versions()
            return {
                'success': True,
                'versions': versions,
                'templates_registered': len(self.templates_cache)
            }
        except Exception as e:
            return {'error': str(e)}


# Singleton instance
_engine = None

def get_biometric_engine():
    """Get or create singleton biometric engine"""
    global _engine
    if _engine is None:
        _engine = DermalogBiometricEngine()
    return _engine


def initialize_engine():
    """Initialize the biometric engine"""
    engine = get_biometric_engine()
    return engine.initialize()


def cleanup_engine():
    """Clean up the biometric engine"""
    engine = get_biometric_engine()
    engine.cleanup()
