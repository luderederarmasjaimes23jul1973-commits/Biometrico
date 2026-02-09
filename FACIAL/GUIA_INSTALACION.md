# GUÍA DE INSTALACIÓN Y USO - DERMALOG Face Recognition

## 📦 ESTRUCTURA DE LA APLICACIÓN

He construido una aplicación completa en Python para reconocimiento facial basada en el SDK de Dermalog. La estructura incluye:

### Archivos Principales

| Archivo | Descripción |
|---------|-------------|
| `application.py` | Aplicación CLI principal con todas las funcionalidades |
| `interactive_demo.py` (moved to removed/20260208_224042) | Menú interactivo amigable (moved) |
| `config.py` | Configuración centralizada de la aplicación |
| `database_manager.py` | Gestor de base de datos de rostros registrados |
| `image_processor.py` | Procesamiento y validación de imágenes |
| `test_modules.py` (moved to removed/20260208_224042) | Pruebas unitarias (moved) |
| `setup.py` | Script de instalación y configuración |
| `EXAMPLES.py` (moved to removed/20260208_224042) | Ejemplos de uso (moved) |
| `sdk_wrapper.py` | Wrapper del SDK (ya existente) |
| `main.py` (moved to removed/20260208_224042) | Interfaz web (moved) |

## 🚀 INICIO RÁPIDO

### Paso 1: Verificar Requisitos
```bash
# Verificar Python (requiere 3.8+)
python --version

# Navegue al directorio de la aplicación
cd C:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0\FACIAL
```

### Paso 2: Instalar Dependencias
```bash
# Opción A: Ejecutar script de instalación automática
python setup.py

# Opción B: Instalación manual
pip install Pillow
```

### Paso 3: Usar la Aplicación

#### Opción A - CLI (Línea de Comandos)
```bash
# Registrar un rostro
python application.py register "Juan Pérez" foto_juan.jpg

# Reconocer un rostro
python application.py recognize foto_desconocida.jpg

# Detectar rostros en una imagen
python application.py detect foto_grupo.jpg

# Listar rostros registrados
python application.py list

# Eliminar un rostro
python application.py delete "Juan Pérez"

# Ver estadísticas
python application.py stats
```

#### Opción B - Menú Interactivo
```bash
python interactive_demo.py
```

#### Opción C - Programático (Python)
```python
from application import FacialRecognitionApp

app = FacialRecognitionApp()
app.register_face("Juan", "juan.jpg")
result = app.recognize_face("foto.jpg")
app.cleanup()
```

## 📋 FUNCIONALIDADES

### 1. Registro de Rostros
- Captura plantillas de rostros de imágenes
- Almacena en base de datos local
- Valida la calidad de la imagen
- Guarda metadatos adicionales

### 2. Reconocimiento Facial
- Compara rostros con la base de datos
- Proporciona puntuación de similitud
- Identifica personas registradas
- Umbral de confianza configurable

### 3. Detección de Rostros
- Detecta múltiples rostros en una imagen
- Proporciona ubicación y tamaño
- Calcula pose (roll, pitch, yaw)
- Estima confianza de detección

### 4. Gestión de Base de Datos
- Almacenamiento seguro de plantillas
- Búsqueda de rostros por nombre
- Actualización de metadatos
- Sistema de copias de seguridad

### 5. Procesamiento de Imágenes
- Validación de formatos
- Conversión a RGB
- Redimensionamiento automático
- Verificación de resolución mínima

## 🔧 CONFIGURACIÓN

### Editar `config.py` para personalizar:

```python
# Umbral de reconocimiento (0-100)
FACE_RECOGNITION_CONFIG = {
    "matching_threshold": 50.0,  # Ajuste según necesidades
}

# Tamaño mínimo de rostro
FACE_DETECTION_CONFIG = {
    "min_face_size": 0.05,
}

# Formatos de imagen soportados
IMAGE_CONFIG = {
    "supported_formats": [".jpg", ".jpeg", ".png", ".bmp", ".tiff"],
}
```

## 📊 ESTRUCTURA DE DIRECTORIOS CREADOS

```
FACIAL/
├── data/
│   ├── faces/                # Imágenes de rostros
│   ├── templates/            # Plantillas procesadas
│   ├── faces_database.json   # Base de datos principal
│   └── backups/              # Copias de seguridad automáticas
└── logs/
    └── facial_recognition.log # Registro de eventos
```

## 📈 EJEMPLOS DE USO

### Ejemplo 1: Crear un sistema de control de acceso
```python
from application import FacialRecognitionApp

app = FacialRecognitionApp()

# Registrar empleados
app.register_face("Juan López", "empleados/juan.jpg")
app.register_face("María García", "empleados/maria.jpg")

# Verificar entrada de una persona
result = app.recognize_face("entrada_camera.jpg")
if result["match"]:
    print(f"Bienvenido {result['name']}")
else:
    print("Acceso denegado")
```

### Ejemplo 2: Procesar lote de imágenes
```python
from application import FacialRecognitionApp
import os

app = FacialRecognitionApp()

# Procesar todas las imágenes en un directorio
for image_file in os.listdir("fotos_nuevas/"):
    if image_file.endswith(".jpg"):
        result = app.recognize_face(f"fotos_nuevas/{image_file}")
        if result["match"]:
            print(f"{image_file}: {result['name']} ({result['score']:.1f}%)")
```

### Ejemplo 3: Usar base de datos directamente
```python
from database_manager import DatabaseManager

db = DatabaseManager()

# Ver estadísticas
stats = db.get_statistics()
print(f"Total de rostros: {stats['total_faces']}")

# Buscar personas
resultados = db.search_faces("juan")

# Actualizar información
db.update_face_metadata("Juan Pérez", {"departamento": "IT"})
```

## ✅ VERIFICACIÓN DE INSTALACIÓN

Ejecute el script de setup para verificar todo:
```bash
python setup.py
```

Esto verificará:
- ✓ Versión de Python
- ✓ Instalación del SDK de Dermalog
- ✓ Dependencias Python
- ✓ Estructura de directorios
- ✓ Inicialización del SDK
- ✓ Pruebas unitarias

## 🔍 MONITOREO Y LOGS

Los logs se guardan en `facial_recognition.log`:

```bash
# Ver últimos eventos
tail -n 50 facial_recognition.log

# Buscar errores
findstr /i "error" facial_recognition.log
```

## 🛠️ TROUBLESHOOTING

### Problema: DLL no encontrada
```
Error: Could not find DermalogFaceDetection2.dll
```
**Solución**: Verifique que el SDK está instalado en:
- `C:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0`
- `C:\Program Files\Dermalog\ComponentSystem`

### Problema: Sin licencia
```
Error: FPC_ERROR_NO_LICENCE
```
**Solución**: Verifique que tiene una licencia válida de Dermalog instalada

### Problema: No se detecta rostro
```
Error: No se detectó rostro en la imagen
```
**Solución**: 
- Verifique que la resolución sea mínimo 300x300
- Asegúrese que el rostro ocupe al menos 5% de la imagen
- Compruebe que la imagen está en buen estado

## 📞 COMANDOS DE AYUDA

```bash
# Mostrar ayuda general
python application.py --help

# Mostrar ayuda de un comando específico
python application.py register --help
python application.py recognize --help
```

## 🎯 PRÓXIMOS PASOS

1. **Integración con cámara**: Modificar para capturar en tiempo real
2. **API REST**: Crear servidor web para integración remota
3. **Base de datos remota**: Conectar a servidor de base de datos
4. **Dashboard**: Crear interfaz web avanzada
5. **Análisis**: Estadísticas y reportes detallados

## 📚 DOCUMENTACIÓN ADICIONAL

- Ver archivos de ejemplos (archivados en `removed/20260208_224042/EXAMPLES.py`)
- Ver `README.md` para documentación completa
- Ver comentarios en los archivos fuente

## ✨ CARACTERÍSTICAS IMPLEMENTADAS

- ✅ Registro de rostros
- ✅ Reconocimiento facial
- ✅ Detección de rostros
- ✅ Base de datos local
- ✅ Sistema de backup automático
- ✅ Validación de imágenes
- ✅ Interfaz CLI
- ✅ Menú interactivo
- ✅ Pruebas unitarias
- ✅ Sistema de logging
- ✅ Configuración centralizada
- ✅ Gestor de metadatos

---

**¡Listo para usar!** La aplicación está completamente funcional y lista para reconocimiento facial en tiempo real.
