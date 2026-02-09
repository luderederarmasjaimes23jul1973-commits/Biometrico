"""
DERMALOG Face Recognition - Usage Examples
Ejemplos de uso de la aplicación
"""

# ============================================================================
# EJEMPLO 1: Uso básico desde línea de comandos
# ============================================================================

"""
Abra una terminal (CMD o PowerShell) y navegue hasta el directorio FACIAL:

cd C:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0\FACIAL

1. REGISTRAR UN ROSTRO:
   python application.py register "Juan Pérez" C:\Fotos\juan.jpg
   
2. RECONOCER UN ROSTRO:
   python application.py recognize C:\Fotos\desconocida.jpg
   
3. DETECTAR ROSTROS:
   python application.py detect C:\Fotos\grupo.jpg
   
4. LISTAR ROSTROS:
   python application.py list
   
5. ELIMINAR UN ROSTRO:
   python application.py delete "Juan Pérez"
   
6. VER ESTADÍSTICAS:
   python application.py stats
"""

# ============================================================================
# EJEMPLO 2: Uso programático en Python
# ============================================================================

from application import FacialRecognitionApp
from database_manager import DatabaseManager
from image_processor import ImageProcessor

# Inicializar la aplicación
app = FacialRecognitionApp()

# --- REGISTRO DE ROSTROS ---
print("1. Registrando rostros...")
app.register_face("Juan Pérez", "C:/Fotos/juan.jpg")
app.register_face("Maria García", "C:/Fotos/maria.jpg")
app.register_face("Pedro López", "C:/Fotos/pedro.jpg")

# --- RECONOCIMIENTO FACIAL ---
print("\n2. Reconociendo un rostro...")
result = app.recognize_face("C:/Fotos/foto_desconocida.jpg")

if result["success"]:
    if result["match"]:
        print(f"✅ Encontrado: {result['name']}")
        print(f"   Puntuación: {result['score']:.2f}%")
    else:
        print(f"⚠️ Sin coincidencia exacta")
        print(f"   Mejor coincidencia: {result['score']:.2f}%")
        print("   Todas las puntuaciones:")
        for name, score in result["all_scores"].items():
            print(f"     - {name}: {score:.2f}%")
else:
    print(f"❌ Error: {result.get('error')}")

# --- DETECCIÓN DE ROSTROS ---
print("\n3. Detectando rostros en una imagen...")
faces = app.detect_faces("C:/Fotos/grupo.jpg")

for i, face in enumerate(faces, 1):
    print(f"\nRostro {i}:")
    print(f"  Posición: ({face['x']:.0f}, {face['y']:.0f})")
    print(f"  Tamaño: {face['width']:.0f}x{face['height']:.0f}")
    print(f"  Confianza: {face['confidence']:.1%}")

# --- LISTAR ROSTROS REGISTRADOS ---
print("\n4. Rostros registrados:")
faces = app.list_registered_faces()
print(f"Total: {len(faces)}")

# --- ESTADÍSTICAS ---
print("\n5. Estadísticas:")
app.show_statistics()

# --- ELIMINAR ROSTRO ---
print("\n6. Eliminando un rostro...")
app.delete_face("Pedro López")

# Cerrar la aplicación
app.cleanup()

# ============================================================================
# EJEMPLO 3: Uso del gestor de base de datos directamente
# ============================================================================

from database_manager import DatabaseManager

db = DatabaseManager()

# Obtener lista de rostros
all_faces = db.list_all_faces()
print(f"Rostros registrados: {all_faces}")

# Buscar rostros por nombre
search_results = db.search_faces("Juan")
print(f"Búsqueda de 'Juan': {search_results}")

# Obtener información de un rostro
face_info = db.get_face("Juan Pérez")
print(f"Información de Juan Pérez:")
print(f"  Nombre: {face_info['name']}")
print(f"  Fecha: {face_info['registered_date']}")
print(f"  Tamaño plantilla: {face_info['template_size']} bytes")

# Actualizar metadatos
metadata = {
    "edad": 35,
    "notas": "Empleado del mes",
    "departamento": "IT"
}
db.update_face_metadata("Juan Pérez", metadata)

# Obtener estadísticas
stats = db.get_statistics()
print(f"\nEstadísticas:")
print(f"  Total de rostros: {stats['total_faces']}")
print(f"  Tamaño de la BD: {stats['database_size_kb']:.2f} KB")

# ============================================================================
# EJEMPLO 4: Procesamiento de imágenes
# ============================================================================

from image_processor import ImageProcessor

processor = ImageProcessor()

# Validar imagen
if processor.validate_image_file("foto.jpg"):
    print("✅ Imagen válida")

# Obtener información
info = processor.get_image_info("foto.jpg")
print(f"Información de imagen:")
print(f"  Resolución: {info['resolution']}")
print(f"  Formato: {info['format']}")
print(f"  Tamaño: {info['size_mb']} MB")

# Convertir a RGB
rgb_image = processor.convert_to_rgb("imagen.png")
print(f"Imagen convertida a: {rgb_image}")

# Redimensionar
resized = processor.resize_image("imagen_grande.jpg", max_width=1920)
print(f"Imagen redimensionada: {resized}")

# Preparar imagen completa
prepared = processor.prepare_image("original.jpg")
print(f"Imagen preparada: {prepared}")

# ============================================================================
# EJEMPLO 5: Menú interactivo
# ============================================================================

"""
Para ejecutar el menú interactivo con interfaz amigable:

python interactive_demo.py

Esto abrirá un menú que permite:
1. Registrar rostros
2. Reconocer rostros
3. Detectar rostros
4. Listar rostros
5. Eliminar rostros
6. Ver estadísticas
7. Salir
"""

# ============================================================================
# EJEMPLO 6: Flujo completo de una aplicación de control de acceso
# ============================================================================

from application import FacialRecognitionApp
from datetime import datetime

class AccessControlSystem:
    """Sistema simple de control de acceso por reconocimiento facial"""
    
    def __init__(self):
        self.app = FacialRecognitionApp()
        self.access_log = []
    
    def register_employee(self, name, photo_path):
        """Registra a un empleado"""
        print(f"Registrando a {name}...")
        return self.app.register_face(name, photo_path)
    
    def check_access(self, photo_path):
        """Verifica acceso de una persona"""
        print("Verificando acceso...")
        result = self.app.recognize_face(photo_path)
        
        access_granted = result["match"] and result["score"] > 60
        
        entry = {
            "timestamp": datetime.now().isoformat(),
            "matched": result["match"],
            "name": result.get("name", "Desconocido"),
            "score": result["score"],
            "access_granted": access_granted
        }
        
        self.access_log.append(entry)
        
        if access_granted:
            print(f"✅ ACCESO PERMITIDO - {result['name']}")
        else:
            print(f"❌ ACCESO DENEGADO - Rostro no reconocido")
        
        return access_granted
    
    def print_access_log(self):
        """Imprime el registro de acceso"""
        print("\n--- REGISTRO DE ACCESO ---")
        for entry in self.access_log:
            status = "✅" if entry["access_granted"] else "❌"
            print(f"{status} {entry['timestamp']}: {entry['name']} ({entry['score']:.1f}%)")

# Uso del sistema
# access_system = AccessControlSystem()
# access_system.register_employee("Juan", "foto_juan.jpg")
# access_system.check_access("foto_entrada.jpg")
# access_system.print_access_log()

# ============================================================================
# EJEMPLO 7: Instalación y configuración
# ============================================================================

"""
Para instalar todas las dependencias y configurar el sistema:

1. Abra una terminal como administrador
2. Navegue al directorio FACIAL
3. Ejecute:
   
   python setup.py

Este script:
- Verifica la versión de Python
- Verifica la instalación del SDK de Dermalog
- Instala dependencias Python
- Crea la estructura de directorios
- Ejecuta pruebas unitarias
- Prueba la inicialización del SDK
"""

# ============================================================================
# EJEMPLO 8: Ejecución de pruebas
# ============================================================================

"""
Para ejecutar las pruebas unitarias:

python test_modules.py

Las pruebas cubren:
- Validación de imágenes
- Procesamiento de imágenes
- Base de datos (registro, eliminación, búsqueda)
- Configuración
"""

# ============================================================================
# NOTAS IMPORTANTES
# ============================================================================

"""
1. REQUISITOS:
   - Python 3.8+
   - Windows (para el SDK de Dermalog)
   - SDK de Dermalog instalado
   - Pillow para procesamiento de imágenes

2. FORMATOS SOPORTADOS:
   - JPEG / JPG
   - PNG
   - BMP
   - TIFF

3. PARÁMETROS IMPORTANTES (en config.py):
   - matching_threshold: Umbral de similitud (defecto: 50%)
   - high_score_threshold: Umbral de alta confianza (defecto: 75%)
   - min_face_size: Tamaño mínimo de rostro (defecto: 0.05)

4. SEGURIDAD:
   - Las plantillas se almacenan en base64 en la BD
   - Se crean copias de seguridad automáticas
   - Todos los eventos se registran en logs

5. TROUBLESHOOTING:
   - Verifique los logs en facial_recognition.log
   - Asegúrese que el SDK esté instalado correctamente
   - Compruebe que las imágenes sean válidas (300x300 mínimo)
   - Verifique los permisos de archivo en directorios
"""
