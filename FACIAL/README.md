# DERMALOG Face Recognition Application

Aplicación completa en Python para reconocimiento facial basada en el SDK de Dermalog Face Recognition 3.

## 📋 Requisitos

- Python 3.8 o superior
- Windows (para el SDK de Dermalog)
- DERMALOG Face SDK 6.11.0 instalado en `C:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0`
- Componentes del sistema Dermalog en `C:\Program Files\Dermalog\ComponentSystem`

## 📦 Dependencias Python

```bash
pip install Pillow
```

## 🚀 Características

- **Registro de rostros**: Captura y almacena plantillas de rostros
- **Reconocimiento facial**: Identifica personas comparando rostros
- **Detección de rostros**: Encuentra y localiza rostros en imágenes
- **Base de datos local**: Almacena plantillas de rostros de forma segura
- **Sistema de backup**: Copias de seguridad automáticas de la base de datos
- **Validación de imágenes**: Verifica calidad y formato de imágenes
- **Logging completo**: Registro detallado de todas las operaciones
- **Interfaz CLI**: Línea de comandos fácil de usar

## 📁 Estructura de Directorios

```
FACIAL/
├── application.py              # Aplicación principal
├── sdk_wrapper.py             # Wrapper del SDK de Dermalog
├── config.py                  # Configuración global
├── database_manager.py        # Gestor de base de datos
├── image_processor.py         # Procesador de imágenes
├── main.py (moved to removed/20260208_224042)    # Interfaz web (moved)
├── test_sdk.py (moved to removed/20260208_224042)    # Script de prueba (moved)
├── data/                      # Datos de la aplicación
│   ├── faces/                # Imágenes de rostros registrados
│   ├── templates/            # Plantillas de rostros
│   ├── faces_database.json   # Base de datos de rostros
│   └── backups/              # Copias de seguridad
└── logs/
    └── facial_recognition.log # Archivo de log
```

## 💻 Uso

### Comando de ayuda
```bash
python application.py --help
```

### Registrar un nuevo rostro
```bash
python application.py register "Juan Pérez" C:\ruta\a\foto_juan.jpg
```

### Reconocer un rostro en una imagen
```bash
python application.py recognize C:\ruta\a\foto_desconocida.jpg
```

### Detectar rostros en una imagen
```bash
python application.py detect C:\ruta\a\foto.jpg
```

### Listar rostros registrados
```bash
python application.py list
```

### Eliminar un rostro registrado
```bash
python application.py delete "Juan Pérez"
```

### Ver estadísticas de la base de datos
```bash
python application.py stats
```

## 🔧 Configuración

La configuración se encuentra en `config.py`:

### Parámetros de reconocimiento
```python
FACE_RECOGNITION_CONFIG = {
    "matching_threshold": 50.0,      # Umbral de similitud (0-100)
    "high_score_threshold": 75.0,    # Umbral para alta confianza
    "template_size": 512,             # Tamaño de plantilla
}
```

### Parámetros de detección
```python
FACE_DETECTION_CONFIG = {
    "min_face_size": 0.05,            # Tamaño mínimo relativo
    "min_confidence": 0.5,            # Confianza mínima
}
```

### Formatos soportados
- JPEG / JPG
- PNG
- BMP
- TIFF

## 📊 Ejemplo de uso programático

```python
from application import FacialRecognitionApp

# Inicializar aplicación
app = FacialRecognitionApp()

# Registrar rostro
app.register_face("Juan Pérez", "juan.jpg")

# Reconocer rostro
result = app.recognize_face("desconocida.jpg")
print(f"Coincidencia: {result['match']}")
print(f"Nombre: {result['name']}")
print(f"Puntuación: {result['score']:.2f}%")

# Detectar rostros
faces = app.detect_faces("grupo.jpg")
print(f"Rostros detectados: {len(faces)}")

# Limpiar
app.cleanup()
```

## 📝 Archivo de log

El archivo `facial_recognition.log` contiene todos los eventos de la aplicación:

```
2024-01-15 10:30:45,123 - __main__ - INFO - Iniciando aplicación de reconocimiento facial...
2024-01-15 10:30:45,456 - __main__ - INFO - SDK inicializado correctamente
...
```

## 🔐 Seguridad

- Las plantillas de rostros se codifican en base64 en la base de datos
- Las copias de seguridad se crean automáticamente antes de cambios críticos
- Los logs registran todas las operaciones con timestamps
- Las imágenes se validan antes de procesamiento

## 🐛 Troubleshooting

### DLL no encontrada
Si recibe error "Could not find DermalogFaceDetection2.dll":
1. Verifique que el SDK está instalado en la ruta correcta
2. Compruebe que ComponentSystem también está instalado
3. Agregue la ruta de instalación a las variables de entorno

### Sin licencia
Si recibe error "FPC_ERROR_NO_LICENCE":
1. Verifique que tiene una licencia válida de Dermalog
2. Revise la documentación de instalación del SDK

### Imagen inválida
- Asegúrese que la imagen sea un formato soportado
- Verifique que la imagen no está corrupta
- La resolución mínima es 300x300 píxeles

## 📚 Documentación Oficial

- [Dermalog Face SDK Documentation](c:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0\doc)
- [Headers C++](c:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0\include)

## 📄 Licencia

Este proyecto utiliza el SDK de Dermalog. Consulte los términos de licencia de Dermalog para más información.

## ✅ Estados de Operación

- ✅ Registro de rostros
- ✅ Reconocimiento facial
- ✅ Detección de rostros
- ✅ Base de datos local
- ✅ Sistema de backup
- ✅ Validación de imágenes
- ✅ Interfaz CLI
- ⏳ Interfaz web (main.py)
- ⏳ Integración con cámara en tiempo real

## 🤝 Soporte

Para problemas o preguntas, consulte:
1. Los logs en `facial_recognition.log`
2. La documentación del SDK de Dermalog
3. Los ejemplos incluidos en el SDK
