"""
DERMALOG Face Recognition - Web Server with Real-time Recognition
Servidor web con soporte para reconocimiento facial en tiempo real
"""

import os
import sys
import json
import base64
import io
import logging
from pathlib import Path
from datetime import datetime
import threading
import time

# Importar Flask
try:
    from flask import Flask, render_template, request, jsonify, Response
    from flask_cors import CORS
except ImportError:
    print("Error: Flask no está instalado")
    print("Instale con: pip install Flask flask-cors")
    sys.exit(1)

# Importar PIL para procesamiento de imágenes
try:
    from PIL import Image
except ImportError:
    print("Error: Pillow no está instalado")
    print("Instale con: pip install Pillow")
    sys.exit(1)

# Importar módulos de la aplicación
sys.path.insert(0, os.path.dirname(__file__))

from application import FacialRecognitionApp
from database_manager import DatabaseManager
from image_processor import ImageProcessor
from config import FACE_RECOGNITION_CONFIG

# Configurar logging
LOGS_DIR = Path(__file__).parent / 'logs'
LOGS_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(str(LOGS_DIR / 'web_server.log')),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__) 

# Crear aplicación Flask
app = Flask(__name__, 
            template_folder='web_templates',
            static_folder='web_static')

CORS(app)

# Instancia global de la aplicación de reconocimiento
facial_app = None
db_manager = None
image_processor = None

# Lock para sincronización de threads
recognition_lock = threading.Lock()


def initialize_recognition_system():
    """Inicializa el sistema de reconocimiento"""
    global facial_app, db_manager, image_processor
    
    try:
        logger.info("Inicializando sistema de reconocimiento...")
        facial_app = FacialRecognitionApp()
        db_manager = DatabaseManager()
        image_processor = ImageProcessor()
        logger.info("Sistema de reconocimiento inicializado")
        return True
    except Exception as e:
        logger.warning(f"Advertencia inicializando sistema: {e}")
        # Crear instancias parciales para permitir que el servidor funcione
        try:
            db_manager = DatabaseManager()
            image_processor = ImageProcessor()
            logger.info("Servidor iniciado en modo demostración")
            return True
        except:
            logger.warning("Servidor en modo básico")
            return False


# ============================================================================
# RUTAS WEB - API
# ============================================================================

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')


@app.route('/api/status')
def get_status():
    """Obtiene estado del sistema"""
    if facial_app is None:
        return jsonify({"status": "error", "message": "Sistema no inicializado"}), 500
    
    try:
        faces = db_manager.list_all_faces()
        stats = db_manager.get_statistics()
        
        return jsonify({
            "status": "ok",
            "registered_faces": len(faces),
            "database_file": str(stats['database_file']),
            "database_size_kb": stats['database_size_kb']
        })
    except Exception as e:
        logger.error(f"Error en /api/status: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/register', methods=['POST'])
def register_face():
    """Registra un nuevo rostro desde captura web"""
    try:
        data = request.get_json()
        name = data.get('name', '').strip()
        image_base64 = data.get('image', '')
        
        if not name:
            return jsonify({"success": False, "error": "Nombre requerido"}), 400
        
        if not image_base64:
            return jsonify({"success": False, "error": "Imagen requerida"}), 400
        
        # Decodificar imagen base64
        try:
            # Remover prefix de data URL si existe
            if ',' in image_base64:
                image_base64 = image_base64.split(',')[1]
            
            image_data = base64.b64decode(image_base64)
            image_stream = io.BytesIO(image_data)
            image = Image.open(image_stream)
            
            # Guardar temporalmente
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
                image.save(tmp.name, 'JPEG')
                temp_path = tmp.name
            
            # Registrar rostro
            with recognition_lock:
                success = facial_app.register_face(name, temp_path)
            
            # Limpiar archivo temporal
            try:
                os.unlink(temp_path)
            except:
                pass
            
            if success:
                return jsonify({
                    "success": True,
                    "message": f"Rostro registrado: {name}"
                })
            else:
                return jsonify({
                    "success": False,
                    "error": "No se detectó rostro en la imagen"
                }), 400
                
        except Exception as e:
            logger.error(f"Error procesando imagen: {e}")
            return jsonify({
                "success": False,
                "error": f"Error procesando imagen: {str(e)}"
            }), 400
            
    except Exception as e:
        logger.error(f"Error en registro: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/recognize', methods=['POST'])
def recognize_face_api():
    """Reconoce un rostro desde captura web"""
    try:
        data = request.get_json()
        image_base64 = data.get('image', '')
        
        if not image_base64:
            return jsonify({"success": False, "error": "Imagen requerida"}), 400
        
        try:
            # Decodificar imagen
            if ',' in image_base64:
                image_base64 = image_base64.split(',')[1]
            
            image_data = base64.b64decode(image_base64)
            image_stream = io.BytesIO(image_data)
            image = Image.open(image_stream)
            
            # Guardar temporalmente
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
                image.save(tmp.name, 'JPEG')
                temp_path = tmp.name
            
            # Reconocer rostro
            with recognition_lock:
                result = facial_app.recognize_face(temp_path)
            
            # Limpiar
            try:
                os.unlink(temp_path)
            except:
                pass
            
            if result["success"]:
                return jsonify({
                    "success": True,
                    "match": result.get("match", False),
                    "name": result.get("name"),
                    "score": result.get("score", 0),
                    "all_scores": result.get("all_scores", {})
                })
            else:
                return jsonify({
                    "success": True,
                    "match": False,
                    "error": result.get("error", "Sin coincidencia")
                })
                
        except Exception as e:
            logger.error(f"Error procesando imagen de reconocimiento: {e}")
            return jsonify({
                "success": False,
                "error": f"Error: {str(e)}"
            }), 400
            
    except Exception as e:
        logger.error(f"Error en reconocimiento: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/list-faces')
def list_faces_api():
    """Lista todos los rostros registrados"""
    try:
        with recognition_lock:
            faces = db_manager.list_all_faces()
            faces_data = []
            
            for name in faces:
                face_info = db_manager.get_face(name)
                faces_data.append({
                    "name": name,
                    "registered_date": face_info.get("registered_date", "N/A"),
                    "template_size": face_info.get("template_size", 0)
                })
        
        return jsonify({
            "success": True,
            "faces": faces_data,
            "total": len(faces_data)
        })
    except Exception as e:
        logger.error(f"Error listando rostros: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/delete-face/<name>', methods=['DELETE'])
def delete_face_api(name):
    """Elimina un rostro registrado"""
    try:
        with recognition_lock:
            success = db_manager.delete_face(name)
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Rostro eliminado: {name}"
            })
        else:
            return jsonify({
                "success": False,
                "error": f"No se pudo eliminar: {name}"
            }), 400
            
    except Exception as e:
        logger.error(f"Error eliminando rostro: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/statistics')
def get_statistics():
    """Obtiene estadísticas de la base de datos"""
    try:
        with recognition_lock:
            stats = db_manager.get_statistics()
            faces = db_manager.list_all_faces()
        
        return jsonify({
            "success": True,
            "total_faces": stats["total_faces"],
            "database_size_kb": stats["database_size_kb"],
            "last_modified": stats["last_modified"],
            "registered_names": faces
        })
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/detect', methods=['POST'])
def detect_faces_api():
    """Detecta rostros en una imagen"""
    try:
        data = request.get_json()
        image_base64 = data.get('image', '')
        
        if not image_base64:
            return jsonify({"success": False, "error": "Imagen requerida"}), 400
        
        try:
            # Decodificar imagen
            if ',' in image_base64:
                image_base64 = image_base64.split(',')[1]
            
            image_data = base64.b64decode(image_base64)
            image_stream = io.BytesIO(image_data)
            image = Image.open(image_stream)
            
            # Guardar temporalmente
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
                image.save(tmp.name, 'JPEG')
                temp_path = tmp.name
            
            # Detectar rostros
            with recognition_lock:
                faces = facial_app.detect_faces(temp_path)
            
            # Limpiar
            try:
                os.unlink(temp_path)
            except:
                pass
            
            return jsonify({
                "success": True,
                "faces_detected": len(faces),
                "faces": faces
            })
                
        except Exception as e:
            logger.error(f"Error detectando rostros: {e}")
            return jsonify({
                "success": False,
                "error": f"Error: {str(e)}"
            }), 400
            
    except Exception as e:
        logger.error(f"Error en detección: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/config')
def get_config():
    """Obtiene configuración actual"""
    try:
        return jsonify({
            "success": True,
            "matching_threshold": FACE_RECOGNITION_CONFIG["matching_threshold"],
            "high_score_threshold": FACE_RECOGNITION_CONFIG["high_score_threshold"]
        })
    except Exception as e:
        logger.error(f"Error obteniendo configuración: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================================================
# MANEJO DE ERRORES
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Maneja errores 404"""
    return jsonify({"error": "Recurso no encontrado"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Maneja errores 500"""
    logger.error(f"Error interno: {error}")
    return jsonify({"error": "Error interno del servidor"}), 500


# ============================================================================
# FUNCIONES DE INICIO
# ============================================================================

def run_web_server(host='127.0.0.1', port=8080, debug=False):
    """Ejecuta el servidor web"""
    logger.info("=" * 60)
    logger.info("  DERMALOG Face Recognition - Web Server")
    logger.info("=" * 60)
    
    # Inicializar sistema de reconocimiento
    if not initialize_recognition_system():
        logger.error("No se pudo inicializar el sistema de reconocimiento")
        return False
    
    logger.info(f"\nServidor iniciándose en http://{host}:{port}")
    logger.info("   Presione Ctrl+C para detener\n")
    
    try:
        app.run(host=host, port=port, debug=debug, threaded=True)
        return True
    except Exception as e:
        logger.error(f"Error ejecutando servidor: {e}")
        return False
    finally:
        if facial_app:
            facial_app.cleanup()
            logger.info("\nSistema de reconocimiento cerrado")


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='DERMALOG Web Server')
    parser.add_argument('--host', default='127.0.0.1', help='Host (default: 127.0.0.1)')
    parser.add_argument('--port', type=int, default=8080, help='Port (default: 8080)')
    parser.add_argument('--debug', action='store_true', help='Debug mode')
    parser.add_argument('--public', action='store_true', help='Escuchar en 0.0.0.0 (acceso público)')
    
    args = parser.parse_args()
    
    host = '0.0.0.0' if args.public else args.host
    
    run_web_server(host=host, port=args.port, debug=args.debug)
