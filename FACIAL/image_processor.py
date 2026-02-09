"""
DERMALOG Face Recognition - Image Processor Module
Procesamiento y validación de imágenes
"""

import os
from pathlib import Path
from PIL import Image
import logging
from config import IMAGE_CONFIG, LOGGING_CONFIG

logger = logging.getLogger(__name__)


class ImageProcessor:
    """Procesa y valida imágenes para reconocimiento facial"""
    
    def __init__(self):
        self.supported_formats = IMAGE_CONFIG["supported_formats"]
        self.max_size_mb = IMAGE_CONFIG["max_image_size_mb"]
        self.min_resolution = IMAGE_CONFIG["min_image_resolution"]
    
    @staticmethod
    def validate_image_file(image_path: str) -> bool:
        """
        Valida que el archivo sea una imagen soportada
        
        Args:
            image_path: Ruta al archivo de imagen
            
        Returns:
            True si la imagen es válida, False en caso contrario
        """
        image_path = Path(image_path)
        
        # Verificar que el archivo existe
        if not image_path.exists():
            logger.error(f"Archivo no encontrado: {image_path}")
            return False
        
        # Verificar extensión
        if image_path.suffix.lower() not in IMAGE_CONFIG["supported_formats"]:
            logger.error(f"Formato no soportado: {image_path.suffix}")
            return False
        
        # Verificar tamaño
        file_size_mb = os.path.getsize(image_path) / (1024 * 1024)
        if file_size_mb > IMAGE_CONFIG["max_image_size_mb"]:
            logger.error(f"Imagen demasiado grande: {file_size_mb:.2f}MB")
            return False
        
        # Verificar que es una imagen válida
        try:
            img = Image.open(image_path)
            img.verify()
        except Exception as e:
            logger.error(f"Imagen corrupta: {e}")
            return False
        
        return True
    
    @staticmethod
    def validate_image_resolution(image_path: str) -> bool:
        """
        Valida la resolución mínima de la imagen
        
        Args:
            image_path: Ruta al archivo de imagen
            
        Returns:
            True si la resolución cumple requisitos
        """
        try:
            img = Image.open(image_path)
            width, height = img.size
            min_width, min_height = IMAGE_CONFIG["min_image_resolution"]
            
            if width < min_width or height < min_height:
                logger.warning(f"Resolución baja: {width}x{height}")
                return False
            
            return True
        except Exception as e:
            logger.error(f"Error validando resolución: {e}")
            return False
    
    @staticmethod
    def get_image_info(image_path: str) -> dict:
        """
        Obtiene información de la imagen
        
        Args:
            image_path: Ruta al archivo de imagen
            
        Returns:
            Diccionario con información de la imagen
        """
        try:
            image_path = Path(image_path)
            img = Image.open(image_path)
            width, height = img.size
            file_size_mb = os.path.getsize(image_path) / (1024 * 1024)
            
            return {
                "filename": image_path.name,
                "resolution": f"{width}x{height}",
                "size_mb": f"{file_size_mb:.2f}",
                "format": img.format,
                "mode": img.mode,
            }
        except Exception as e:
            logger.error(f"Error obteniendo información de imagen: {e}")
            return {}
    
    @staticmethod
    def convert_to_rgb(image_path: str, output_path: str = None) -> str:
        """
        Convierte imagen a RGB si es necesario
        
        Args:
            image_path: Ruta a imagen original
            output_path: Ruta para guardar imagen convertida
            
        Returns:
            Ruta de la imagen en RGB
        """
        try:
            img = Image.open(image_path)
            
            if img.mode != 'RGB':
                img = img.convert('RGB')
                if output_path is None:
                    base = Path(image_path).stem
                    output_path = f"{base}_rgb.jpg"
                img.save(output_path)
                logger.info(f"Imagen convertida a RGB: {output_path}")
                return output_path
            
            return image_path
        except Exception as e:
            logger.error(f"Error convirtiendo imagen: {e}")
            return None
    
    @staticmethod
    def resize_image(image_path: str, max_width: int = 1920, output_path: str = None) -> str:
        """
        Redimensiona imagen si es necesario
        
        Args:
            image_path: Ruta a imagen original
            max_width: Ancho máximo permitido
            output_path: Ruta para guardar imagen redimensionada
            
        Returns:
            Ruta de la imagen redimensionada
        """
        try:
            img = Image.open(image_path)
            width, height = img.size
            
            if width > max_width:
                ratio = max_width / width
                new_height = int(height * ratio)
                img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
                
                if output_path is None:
                    base = Path(image_path).stem
                    output_path = f"{base}_resized.jpg"
                
                img.save(output_path)
                logger.info(f"Imagen redimensionada: {output_path}")
                return output_path
            
            return image_path
        except Exception as e:
            logger.error(f"Error redimensionando imagen: {e}")
            return None
    
    @staticmethod
    def prepare_image(image_path: str) -> str:
        """
        Prepara imagen para procesamiento (validación y conversión)
        
        Args:
            image_path: Ruta a imagen original
            
        Returns:
            Ruta de imagen preparada, o None si hay error
        """
        if not ImageProcessor.validate_image_file(image_path):
            return None
        
        if not ImageProcessor.validate_image_resolution(image_path):
            logger.warning("Resolución baja pero continúa...")
        
        # Convertir a RGB si es necesario
        image_path = ImageProcessor.convert_to_rgb(image_path)
        if not image_path:
            return None
        
        # Redimensionar si es necesario
        image_path = ImageProcessor.resize_image(image_path)
        if not image_path:
            return None
        
        return image_path
