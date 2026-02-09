"""
DERMALOG Face Recognition - Servidor Web con SDK Real
Usa DermalogFaceRecognition3 para matching real (NO simulación)
"""

import os
import sys
import json
import base64
import io
import logging
import numpy as np
from pathlib import Path
from datetime import datetime
import threading
import time
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
from PIL import Image

# Import SDK REAL (not simulation)
sys.path.insert(0, os.path.dirname(__file__))
from dermalog_integration import get_biometric_engine, initialize_engine, cleanup_engine

# Configurar logging sin caracteres especiales
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(str(Path(__file__).parent / 'logs' / 'web_server.log'), encoding='utf-8'),
    ]
)
logger = logging.getLogger(__name__)

# Crear aplicación Flask
app = Flask(__name__, 
            template_folder='web_templates',
            static_folder='web_static')

CORS(app)

# Initialize REAL SDK (not simulation)
biometric_engine = None
try:
    biometric_engine = get_biometric_engine()
    if initialize_engine():
        print("[OK] REAL Dermalog SDK initialized successfully")
        logger.info("REAL Dermalog SDK initialized")
    else:
        print("[ERROR] Failed to initialize SDK")
        logger.error("Failed to initialize SDK")
except Exception as e:
    print(f"[ERROR] SDK initialization error: {e}")
    logger.error(f"SDK initialization error: {e}")

# Simular base de datos
faces_db = {}
face_templates = {}

# Crear directorio de datos si no existe
os.makedirs('data', exist_ok=True)
os.makedirs('data/faces', exist_ok=True)

# Lock para sincronización
recognition_lock = threading.Lock()

# ============================================================================
# RUTAS API
# ============================================================================

@app.route('/')
def index():
    """Página principal"""
    try:
        return render_template('index.html')
    except Exception as e:
        logger.error(f"Error cargando index: {e}")
        return f"Error: {e}", 500


@app.route('/test-camera')
def test_camera():
    """Página de prueba de cámara"""
    try:
        return render_template('test_camera.html')
    except Exception as e:
        logger.error(f"Error cargando test_camera: {e}")
        return f"Error: {e}", 500


@app.route('/biometric-analysis')
def biometric_analysis_page():
    """Página de análisis biométrico"""
    try:
        return render_template('biometric-analysis.html')
    except Exception as e:
        logger.error(f"Error cargando biometric-analysis: {e}")
        return f"Error: {e}", 500


@app.route('/static/<path:filename>')
def serve_static(filename):
    """Servir archivos estáticos"""
    try:
        return send_from_directory('web_static', filename)
    except Exception as e:
        logger.error(f"Error sirviendo {filename}: {e}")
        return f"Error: {e}", 404


@app.route('/api/status')
def get_status():
    """Obtiene estado del sistema"""
    return jsonify({
        "status": "online",
        "version": "2.0",
        "mode": "lite",
        "timestamp": datetime.now().isoformat()
    })


@app.route('/api/recognize', methods=['POST'])
def recognize():
    """Reconoce rostro en imagen usando SDK REAL Dermalog"""
    try:
        if not biometric_engine:
            return jsonify({
                "success": False,
                "error": "SDK Dermalog no inicializado",
                "mode": "simulation_not_available"
            }), 503
        
        data = request.json
        image_data = data.get('image', '')
        
        if not image_data:
            return jsonify({"success": False, "error": "No image provided"}), 400
        
        # Usar SDK REAL para reconocimiento
        threshold = 0.5  # 50% similarity threshold
        result = biometric_engine.recognize_face(image_data, threshold=threshold)
        
        # Convertir resultado del SDK al formato esperado
        response = {
            "success": True,
            "match": result.get('match', False),
            "name": result.get('name'),
            "score": result.get('score', 0),
            "threshold": result.get('threshold', 0.5),
            "message": result.get('message'),
            "quality": result.get('quality', -1),
            "landmarks_count": result.get('landmarks_count', 0),
            "candidates": result.get('candidates', []),
            "timestamp": datetime.now().isoformat(),
            "sdk_mode": "REAL_DERMALOG_SDK"
        }
        
        if 'error' in result:
            response['error'] = result['error']
        
        logger.info(f"Reconocimiento SDK REAL: {response}")
        return jsonify(response)
    
    except Exception as e:
        logger.error(f"Error en recognize (SDK REAL): {e}")
        return jsonify({"success": False, "error": str(e), "sdk_mode": "ERROR"}), 500



@app.route('/api/register', methods=['POST'])
def register():
    """Registra nuevo rostro usando SDK REAL Dermalog"""
    try:
        if not biometric_engine:
            return jsonify({
                "success": False,
                "error": "SDK Dermalog no inicializado",
                "mode": "simulation_not_available"
            }), 503
        
        data = request.json
        name = data.get('name', '').strip()
        image_data = data.get('image', '')
        
        if not name or not image_data:
            return jsonify({"success": False, "error": "Nombre o imagen faltante"}), 400
        
        # Verificar que no esté registrado
        registered_faces = biometric_engine.get_registered_faces()
        if name in [f['name'] for f in registered_faces.get('faces', [])]:
            return jsonify({"success": False, "error": "Rostro ya registrado"}), 400
        
        # Usar SDK REAL para registro
        result = biometric_engine.register_face(name, image_data)
        
        if result.get('success'):
            # Guardar en BD también
            faces_db[name] = {
                "name": name,
                "registered_date": datetime.now().isoformat(),
                "status": "registered",
                "sdk_template": True
            }
            
            with open('data/faces_database.json', 'w') as f:
                json.dump(faces_db, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Rostro registrado con SDK REAL: {name}")
            
            # Decodificar y guardar imagen para referencia visual
            try:
                image_bytes = base64.b64decode(image_data.split(',')[1] if ',' in image_data else image_data)
                image = Image.open(io.BytesIO(image_bytes))
                image_path = f"data/faces/{name.replace(' ', '_')}.jpg"
                os.makedirs('data/faces', exist_ok=True)
                image.save(image_path)
                faces_db[name]['image_path'] = image_path
            except:
                pass
        
        # Convertir resultado del SDK al formato esperado
        response = {
            "success": result.get('success', False),
            "name": result.get('name'),
            "message": result.get('message'),
            "quality": result.get('quality', -1),
            "landmarks_count": result.get('landmarks_count', 0),
            "pose": result.get('pose', {}),
            "timestamp": datetime.now().isoformat(),
            "sdk_mode": "REAL_DERMALOG_SDK"
        }
        
        if 'error' in result:
            response['error'] = result['error']
        
        return jsonify(response)
    
    except Exception as e:
        logger.error(f"Error en register (SDK REAL): {e}")
        return jsonify({"success": False, "error": str(e), "sdk_mode": "ERROR"}), 500


@app.route('/api/detect', methods=['POST'])
def detect():
    """Detecta rostros en imagen"""
    try:
        data = request.json
        image_data = data.get('image', '').replace('data:image/jpeg;base64,', '')
        
        if not image_data:
            return jsonify({"success": False, "error": "No image provided"}), 400
        
        # Decodificar imagen
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Simulación: detectar rostros
        width, height = image.size
        
        detections = [
            {
                "x": width // 4,
                "y": height // 4,
                "width": width // 3,
                "height": width // 3,
                "confidence": 0.95
            }
        ]
        
        response = {
            "success": True,
            "detections": detections,
            "count": len(detections),
            "timestamp": datetime.now().isoformat()
        }
        
        return jsonify(response)
    
    except Exception as e:
        logger.error(f"Error en detect: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/list-faces')
def list_faces():
    """Lista rostros registrados"""
    try:
        # Cargar de archivo si existe
        if os.path.exists('data/faces_database.json'):
            with open('data/faces_database.json', 'r') as f:
                faces_db.update(json.load(f))
        
        faces_list = list(faces_db.keys())
        
        return jsonify({
            "success": True,
            "faces": faces_list,
            "count": len(faces_list),
            "timestamp": datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Error en list_faces: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/biometric-analysis/<name>')
def biometric_analysis(name):
    """Obtener análisis biométrico detallado de un rostro registrado"""
    try:
        if name not in face_templates:
            return jsonify({"success": False, "error": "Rostro no encontrado"}), 404
        
        template = face_templates[name]
        characteristics = biometric_analyzer.get_characteristics_description(template)
        
        return jsonify({
            "success": True,
            "name": name,
            "characteristics": characteristics,
            "confidence": template['confidence'],
            "image_quality": template['image_quality'],
            "landmarks_count": 68,
            "feature_vector_dimensions": 128,
            "detection_timestamp": datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Error en biometric_analysis: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/analyze-image', methods=['POST'])
def analyze_image():
    """Analizar características biométricas de una imagen"""
    try:
        data = request.json
        image_data = data.get('image', '')
        
        if not image_data:
            return jsonify({"success": False, "error": "No image provided"}), 400
        
        features = biometric_analyzer.extract_image_features(image_data)
        
        if not features:
            return jsonify({"success": False, "error": "No se pudieron extraer características"}), 400
        
        characteristics = biometric_analyzer.get_characteristics_description(features)
        
        return jsonify({
            "success": True,
            "characteristics": characteristics,
            "confidence": features['confidence'],
            "image_quality": features['image_quality'],
            "landmarks_detected": 68,
            "feature_vector_size": 128
        })
    
    except Exception as e:
        logger.error(f"Error en analyze_image: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/delete-face/<name>', methods=['DELETE'])
def delete_face(name):
    """Elimina rostro registrado"""
    try:
        if name not in faces_db:
            return jsonify({"success": False, "error": "Rostro no encontrado"}), 404
        
        # Eliminar archivo si existe
        image_path = faces_db[name].get('image_path')
        if image_path and os.path.exists(image_path):
            os.remove(image_path)
        
        # Eliminar de BD
        del faces_db[name]
        
        # Guardar BD
        with open('data/faces_database.json', 'w') as f:
            json.dump(faces_db, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Rostro eliminado: {name}")
        return jsonify({"success": True, "message": f"Rostro '{name}' eliminado"})
    
    except Exception as e:
        logger.error(f"Error en delete_face: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/statistics')
def get_statistics():
    """Obtiene estadísticas del sistema"""
    try:
        # Cargar de archivo
        if os.path.exists('data/faces_database.json'):
            with open('data/faces_database.json', 'r') as f:
                faces_db.update(json.load(f))
        
        db_size = 0
        if os.path.exists('data/faces_database.json'):
            db_size = os.path.getsize('data/faces_database.json')
        
        return jsonify({
            "success": True,
            "total_faces": len(faces_db),
            "database_size_kb": round(db_size / 1024, 2),
            "faces": list(faces_db.keys()),
            "timestamp": datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Error en statistics: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/config')
def get_config():
    """Obtiene configuración"""
    return jsonify({
        "success": True,
        "config": {
            "recognitionInterval": 500,
            "videoWidth": 1280,
            "videoHeight": 720,
            "minConfidence": 50,
            "fps": 30
        },
        "timestamp": datetime.now().isoformat()
    })


# ============================================================================
# MANEJO DE ERRORES
# ============================================================================

# @app.errorhandler(404)
# def not_found(error):
#     return jsonify({"error": "Ruta no encontrada"}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Error interno del servidor"}), 500


# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    # Cargar datos existentes
    if os.path.exists('data/faces_database.json'):
        try:
            with open('data/faces_database.json', 'r') as f:
                faces_db = json.load(f)
            print(f"Cargados {len(faces_db)} rostros de la base de datos")
        except:
            print("No se pudo cargar base de datos existente")
    
    # Obtener puerto de argumentos
    port = 8080
    host = '127.0.0.1'
    
    if len(sys.argv) > 1:
        if sys.argv[1] == '--public':
            host = '0.0.0.0'
            port = 8080
            print("ADVERTENCIA: Servidor accesible públicamente en puerto 8080")
        else:
            try:
                port = int(sys.argv[1])
            except:
                pass
    
    print("=" * 70)
    print("  DERMALOG FACE RECOGNITION - SERVIDOR WEB LIGERO")
    print("=" * 70)
    print(f"Servidor iniciado en: http://{host}:{port}")
    print("\nOpciones:")
    print("  - Abre el navegador: http://localhost:8080")
    print("  - Para acceso público: python web_server_lite.py --public")
    print("  - Para puerto personalizado: python web_server_lite.py 9000")
    print("\nPresiona Ctrl+C para detener el servidor")
    print("=" * 70)
    print()
    
    try:
        app.run(host=host, port=port, debug=False)
    except KeyboardInterrupt:
        print("\n\nServidor detenido.")
    except Exception as e:
        print(f"Error: {e}")
        logger.error(f"Error iniciando servidor: {e}")
