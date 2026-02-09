"""
DERMALOG Face Recognition - Configuration Module
Contiene la configuración de la aplicación
"""

import os
from pathlib import Path

# Directorios
APP_DIR = Path(__file__).parent
SDK_BASE_PATH = Path(r"C:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0")
COMPONENT_SYSTEM_PATH = Path(r"C:\Program Files\Dermalog\ComponentSystem")
DATA_DIR = APP_DIR / "data"
FACES_DB_DIR = DATA_DIR / "faces"
TEMPLATES_DIR = DATA_DIR / "templates"
LOGS_DIR = APP_DIR / "logs"

# Crear directorios si no existen
for directory in [DATA_DIR, FACES_DB_DIR, TEMPLATES_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Configuración de reconocimiento facial
FACE_DETECTION_CONFIG = {
    "min_face_size": 0.05,  # Tamaño mínimo de rostro (relativo al ancho de imagen)
    "min_confidence": 0.5,  # Confianza mínima para detectar un rostro
}

FACE_RECOGNITION_CONFIG = {
    "matching_threshold": 50.0,  # Umbral de similitud para reconocimiento (0-100)
    "high_score_threshold": 75.0,  # Umbral para "alta confianza"
    "template_size": 512,  # Tamaño de la plantilla de rostro
}

# Configuración de imagen
IMAGE_CONFIG = {
    "supported_formats": [".jpg", ".jpeg", ".png", ".bmp", ".tiff"],
    "max_image_size_mb": 10,  # Tamaño máximo en MB
    "min_image_resolution": (300, 300),  # Resolución mínima
}

# Configuración de base de datos
DATABASE_CONFIG = {
    "database_file": DATA_DIR / "faces_database.json",
    "backup_enabled": True,
    "backup_dir": DATA_DIR / "backups",
}

# Configuración de logging
LOGGING_CONFIG = {
    "level": "INFO",  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    "log_file": LOGS_DIR / "facial_recognition.log",
    "max_log_size": 10 * 1024 * 1024,  # 10 MB
}

# SDK Constants
SDK_ERRORS = {
    0: "FPC_SUCCESS - Operación exitosa",
    -1000: "FPC_ERROR_NO_LICENCE - Licencia no disponible",
    1111: "FPC_ERROR_TEMPLATE_SIZE - Error de tamaño de plantilla",
}

# Mensajes de la aplicación
MESSAGES = {
    "welcome": "===== DERMALOG Facial Recognition System =====",
    "goodbye": "Gracias por usar el sistema. ¡Hasta luego!",
    "no_face_detected": "No se detectó ningún rostro en la imagen.",
    "multiple_faces": "Se detectaron múltiples rostros. Use el sistema con un rostro por imagen.",
    "face_registered": "Rostro registrado exitosamente para: {}",
    "face_matched": "¡Rostro reconocido! Coincide con: {} (Puntuación: {:.2f}%)",
    "no_match": "No se encontró coincidencia en la base de datos.",
    "error": "Error: {}",
}
