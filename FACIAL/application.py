"""
DERMALOG Face Recognition - Main Application
Aplicación completa para reconocimiento facial
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime
import argparse

# Configurar logging
LOGS_DIR = Path(__file__).parent / 'logs'
LOGS_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(str(LOGS_DIR / 'facial_recognition.log')),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Imports locales
from sdk_wrapper import FaceSDK, DermalogSDKError
from image_processor import ImageProcessor
from database_manager import DatabaseManager
from config import (
    FACE_RECOGNITION_CONFIG, 
    MESSAGES,
    DATA_DIR,
    FACES_DB_DIR
)


class FacialRecognitionApp:
    """Aplicación principal de reconocimiento facial"""
    
    def __init__(self):
        """Inicializa la aplicación"""
        logger.info("Iniciando aplicación de reconocimiento facial...")
        
        try:
            self.sdk = FaceSDK()
            self.sdk.initialize()
            logger.info("SDK inicializado correctamente")
        except DermalogSDKError as e:
            logger.error(f"Error inicializando SDK: {e}")
            sys.exit(1)
        
        self.image_processor = ImageProcessor()
        self.db_manager = DatabaseManager()
        
        # Mostrar información del SDK
        self._show_sdk_info()
    
    def _show_sdk_info(self):
        """Muestra información de versiones del SDK"""
        try:
            versions = self.sdk.get_versions()
            logger.info("=" * 60)
            logger.info("DERMALOG Face SDK - Información del Sistema")
            logger.info("=" * 60)
            for component, version in versions.items():
                logger.info(f"{component}: {version}")
            logger.info("=" * 60)
        except Exception as e:
            logger.warning(f"No se pudo obtener versiones: {e}")
    
    def register_face(self, name: str, image_path: str) -> bool:
        """
        Registra un nuevo rostro
        
        Args:
            name: Nombre de la persona
            image_path: Ruta a la imagen del rostro
            
        Returns:
            True si se registró exitosamente
        """
        logger.info(f"Registrando rostro: {name}")
        
        # Validar y procesar imagen
        if not self.image_processor.validate_image_file(image_path):
            logger.error(f"Imagen inválida: {image_path}")
            return False
        
        # Preparar imagen
        prepared_image = self.image_processor.prepare_image(image_path)
        if not prepared_image:
            logger.error(f"No se pudo preparar la imagen: {image_path}")
            return False
        
        try:
            # Crear plantilla
            template = self.sdk.create_face_template_from_file(prepared_image)
            if not template:
                logger.error(f"No se detectó rostro en: {image_path}")
                print(MESSAGES["no_face_detected"])
                return False
            
            # Obtener información de la imagen
            img_info = self.image_processor.get_image_info(image_path)
            
            # Registrar en base de datos
            metadata = {
                "image_info": img_info,
                "notes": ""
            }
            
            if self.db_manager.register_face(name, template, metadata):
                print(MESSAGES["face_registered"].format(name))
                logger.info(f"Rostro registrado exitosamente: {name}")
                return True
            else:
                logger.error(f"Error guardando rostro en base de datos: {name}")
                return False
                
        except Exception as e:
            logger.error(f"Error en registro: {e}")
            return False
    
    def recognize_face(self, image_path: str) -> dict:
        """
        Reconoce un rostro en una imagen
        
        Args:
            image_path: Ruta a la imagen
            
        Returns:
            Diccionario con resultado del reconocimiento
        """
        logger.info(f"Reconociendo rostro en: {image_path}")
        
        result = {
            "success": False,
            "match": False,
            "name": None,
            "score": 0.0,
            "all_scores": {}
        }
        
        # Validar y procesar imagen
        if not self.image_processor.validate_image_file(image_path):
            logger.error(f"Imagen inválida: {image_path}")
            result["error"] = "Imagen inválida"
            return result
        
        # Preparar imagen
        prepared_image = self.image_processor.prepare_image(image_path)
        if not prepared_image:
            logger.error(f"No se pudo preparar la imagen")
            result["error"] = "No se pudo preparar la imagen"
            return result
        
        try:
            # Crear plantilla
            template = self.sdk.create_face_template_from_file(prepared_image)
            if not template:
                logger.warning(f"No se detectó rostro en la imagen")
                result["error"] = MESSAGES["no_face_detected"]
                return result
            
            result["success"] = True
            
            # Comparar con rostros registrados
            registered_faces = self.db_manager.list_all_faces()
            
            if not registered_faces:
                logger.info("No hay rostros registrados en la base de datos")
                result["error"] = "No hay rostros registrados"
                return result
            
            best_score = 0
            best_match = None
            
            for name in registered_faces:
                registered_template = self.db_manager.get_template(name)
                if not registered_template:
                    logger.warning(f"No se pudo obtener plantilla para: {name}")
                    continue
                
                try:
                    score = self.sdk.compare_faces(template, registered_template)
                    result["all_scores"][name] = score
                    logger.debug(f"Comparación con {name}: {score:.2f}%")
                    
                    if score > best_score:
                        best_score = score
                        best_match = name
                except Exception as e:
                    logger.warning(f"Error comparando con {name}: {e}")
            
            result["score"] = best_score
            threshold = FACE_RECOGNITION_CONFIG["matching_threshold"]
            
            if best_score > threshold:
                result["match"] = True
                result["name"] = best_match
                print(MESSAGES["face_matched"].format(best_match, best_score))
                logger.info(f"Rostro reconocido: {best_match} ({best_score:.2f}%)")
            else:
                print(MESSAGES["no_match"])
                logger.info(f"Sin coincidencia. Mejor puntuación: {best_score:.2f}%")
            
            return result
            
        except Exception as e:
            logger.error(f"Error en reconocimiento: {e}")
            result["error"] = str(e)
            return result
    
    def list_registered_faces(self) -> list:
        """
        Lista todos los rostros registrados
        
        Returns:
            Lista de nombres registrados
        """
        faces = self.db_manager.list_all_faces()
        if faces:
            logger.info(f"Rostros registrados ({len(faces)}):")
            for name in faces:
                face_data = self.db_manager.get_face(name)
                registered_date = face_data.get("registered_date", "N/A")
                print(f"  - {name} (Registrado: {registered_date})")
        else:
            logger.info("No hay rostros registrados")
            print("No hay rostros registrados en la base de datos")
        
        return faces
    
    def delete_face(self, name: str) -> bool:
        """
        Elimina un rostro de la base de datos
        
        Args:
            name: Nombre de la persona
            
        Returns:
            True si se eliminó exitosamente
        """
        logger.info(f"Eliminando rostro: {name}")
        
        if self.db_manager.delete_face(name):
            print(f"Rostro eliminado: {name}")
            return True
        else:
            print(f"No se pudo eliminar el rostro: {name}")
            return False
    
    def show_statistics(self):
        """Muestra estadísticas de la base de datos"""
        stats = self.db_manager.get_statistics()
        
        print("\n" + "=" * 50)
        print("ESTADÍSTICAS DE LA BASE DE DATOS")
        print("=" * 50)
        print(f"Rostros registrados: {stats['total_faces']}")
        print(f"Tamaño BD (KB): {stats['database_size_kb']:.2f}")
        print(f"Ruta: {stats['database_file']}")
        print(f"Última modificación: {stats['last_modified']}")
        print("=" * 50 + "\n")
        
        logger.info(f"Estadísticas mostradas. Total de rostros: {stats['total_faces']}")
    
    def detect_faces(self, image_path: str) -> list:
        """
        Detecta rostros en una imagen
        
        Args:
            image_path: Ruta a la imagen
            
        Returns:
            Lista de rostros detectados
        """
        logger.info(f"Detectando rostros en: {image_path}")
        
        try:
            # Validar imagen
            if not self.image_processor.validate_image_file(image_path):
                logger.error(f"Imagen inválida: {image_path}")
                return []
            
            # Detectar rostros
            faces = self.sdk.detect_faces_in_file(image_path)
            
            print(f"Se detectaron {len(faces)} rostro(s)")
            
            for i, face in enumerate(faces, 1):
                print(f"\nRostro {i}:")
                print(f"  Posición: ({face['x']:.0f}, {face['y']:.0f})")
                print(f"  Tamaño: {face['width']:.0f}x{face['height']:.0f}")
                print(f"  Confianza: {face['confidence']:.2%}")
                if 'pose' in face:
                    print(f"  Pose (Roll, Pitch, Yaw): "
                          f"({face['pose']['roll']:.1f}°, "
                          f"{face['pose']['pitch']:.1f}°, "
                          f"{face['pose']['yaw']:.1f}°)")
            
            logger.info(f"Detectados {len(faces)} rostro(s)")
            return faces
            
        except Exception as e:
            logger.error(f"Error detectando rostros: {e}")
            return []
    
    def cleanup(self):
        """Limpia recursos y cierra la aplicación"""
        logger.info("Cerrando aplicación...")
        try:
            self.sdk.uninitialize()
            logger.info("SDK uninicializado correctamente")
        except Exception as e:
            logger.error(f"Error desiniciando SDK: {e}")
    
    def __del__(self):
        """Destructor de la aplicación"""
        self.cleanup()


def main():
    """Función principal"""
    
    # Crear parser de argumentos
    parser = argparse.ArgumentParser(
        description='DERMALOG Face Recognition - Sistema de Reconocimiento Facial',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Ejemplos de uso:
  
  python application.py register "Juan Pérez" foto_juan.jpg
    Registra un nuevo rostro
  
  python application.py recognize foto_desconocida.jpg
    Reconoce un rostro en una imagen
  
  python application.py detect foto.jpg
    Detecta rostros en una imagen
  
  python application.py list
    Lista todos los rostros registrados
  
  python application.py delete "Juan Pérez"
    Elimina un rostro registrado
  
  python application.py stats
    Muestra estadísticas de la base de datos
        '''
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Comando a ejecutar')
    
    # Comando: register
    register_parser = subparsers.add_parser('register', help='Registra un nuevo rostro')
    register_parser.add_argument('name', type=str, help='Nombre de la persona')
    register_parser.add_argument('image', type=str, help='Ruta a la imagen del rostro')
    
    # Comando: recognize
    recognize_parser = subparsers.add_parser('recognize', help='Reconoce un rostro')
    recognize_parser.add_argument('image', type=str, help='Ruta a la imagen a reconocer')
    
    # Comando: detect
    detect_parser = subparsers.add_parser('detect', help='Detecta rostros en una imagen')
    detect_parser.add_argument('image', type=str, help='Ruta a la imagen')
    
    # Comando: list
    subparsers.add_parser('list', help='Lista rostros registrados')
    
    # Comando: delete
    delete_parser = subparsers.add_parser('delete', help='Elimina un rostro')
    delete_parser.add_argument('name', type=str, help='Nombre de la persona')
    
    # Comando: stats
    subparsers.add_parser('stats', help='Muestra estadísticas')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Inicializar aplicación
    app = FacialRecognitionApp()
    
    try:
        # Ejecutar comando
        if args.command == 'register':
            app.register_face(args.name, args.image)
        
        elif args.command == 'recognize':
            app.recognize_face(args.image)
        
        elif args.command == 'detect':
            app.detect_faces(args.image)
        
        elif args.command == 'list':
            app.list_registered_faces()
        
        elif args.command == 'delete':
            app.delete_face(args.name)
        
        elif args.command == 'stats':
            app.show_statistics()
        
    except KeyboardInterrupt:
        logger.info("Aplicación interrumpida por usuario")
        print("\nAplicación interrumpida.")
    except Exception as e:
        logger.error(f"Error inesperado: {e}")
        print(f"Error: {e}")
    finally:
        app.cleanup()


if __name__ == '__main__':
    print(MESSAGES["welcome"])
    print("=" * 50)
    main()
