═══════════════════════════════════════════════════════════════════════════════
    DERMALOG FACE RECOGNITION - INSTRUCCIONES DE PRIMER USO
═══════════════════════════════════════════════════════════════════════════════

🚀 INICIO RÁPIDO EN 5 MINUTOS
───────────────────────────────────────────────────────────────────────────────

PASO 1: Abrir Terminal
  • Windows PowerShell o CMD
  • Como administrador (recomendado)

PASO 2: Navegar al directorio
  cd "C:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0\FACIAL"

PASO 3: Instalar dependencias (primera vez)
  python setup.py
  
  Este script automáticamente:
  ✓ Verifica Python 3.8+
  ✓ Verifica SDK instalado
  ✓ Instala Pillow
  ✓ Crea directorios
  ✓ Ejecuta pruebas
  ✓ Verifica SDK

PASO 4: Ejecutar la aplicación (seleccione uno):

  OPCIÓN A - Menú Interactivo (Recomendado para inicio):
  ───────────────────────────────────────────────────────
  python interactive_demo.py
  
  - Abre un menú visual amigable
  - No requiere recordar comandos
  - Perfecto para principiantes

  OPCIÓN B - Línea de Comandos (Para uso avanzado):
  ───────────────────────────────────────────────────
  
  Registrar un rostro:
  python application.py register "Tu Nombre" C:\ruta\a\foto.jpg
  
  Reconocer un rostro:
  python application.py recognize C:\ruta\a\foto_prueba.jpg
  
  OPCIÓN C - Python Directo (Para desarrolladores):
  ──────────────────────────────────────────────────
  
  Crear archivo test.py:
  
  from application import FacialRecognitionApp
  app = FacialRecognitionApp()
  app.register_face("Juan", "juan.jpg")
  result = app.recognize_face("foto.jpg")
  print(f"Resultado: {result}")

═══════════════════════════════════════════════════════════════════════════════

📋 REQUISITOS PREVIOS
───────────────────────────────────────────────────────────────────────────────

SISTEMA OPERATIVO:
  ✓ Windows 7, 8, 10, 11
  ✓ Versión de 64 bits (recomendado)

PYTHON:
  ✓ Python 3.8 o superior
  ✓ Instalado en PATH del sistema
  
  Verificar:
  python --version

DERMALOG SDK:
  ✓ Debe estar instalado en:
    C:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0
  
  ✓ ComponentSystem en:
    C:\Program Files\Dermalog\ComponentSystem

LIBRERÍAS:
  ✓ Pillow (se instala automáticamente)

IMÁGENES:
  ✓ Formato: JPEG, PNG, BMP o TIFF
  ✓ Resolución mínima: 300x300 píxeles
  ✓ Tamaño máximo: 10 MB

═══════════════════════════════════════════════════════════════════════════════

🎯 ESCENARIOS DE USO COMÚN
───────────────────────────────────────────────────────────────────────────────

ESCENARIO 1: Registrar empleados
──────────────────────────────────
1. Abrir terminal en el directorio FACIAL
2. Ejecutar: python interactive_demo.py  # moved to removed/20260208_224042
3. Seleccionar opción 1 (Registrar nuevo rostro)
4. Ingresar nombre del empleado
5. Ingresar ruta a la foto (ej: C:\empleados\juan.jpg)
6. ¡Listo! El rostro está registrado

ESCENARIO 2: Verificar identidad de una persona
────────────────────────────────────────────────
1. Capturar o tener foto de la persona
2. Terminal: python application.py recognize "ruta/foto.jpg"
3. El sistema compara y muestra coincidencias
4. Si es > 50% de similitud: RECONOCIDO
5. Si es < 50%: NO RECONOCIDO

ESCENARIO 3: Procesar lote de imágenes
───────────────────────────────────────
1. Crear archivo procesar_lote.py
2. Ver ejemplo en EXAMPLES.py  # moved to removed/20260208_224042
3. Ejecutar: python procesar_lote.py
4. El sistema procesa todas las imágenes

ESCENARIO 4: Sistema de control de acceso
──────────────────────────────────────────
1. Primero registrar personas autorizadas
2. Al llegar, capturar foto de entrada
3. Ejecutar reconocimiento
4. Si coincide: ACCESO PERMITIDO
5. Si no: ACCESO DENEGADO

═══════════════════════════════════════════════════════════════════════════════

🔍 COMPRENSIÓN DE RESULTADOS
───────────────────────────────────────────────────────────────────────────────

PUNTUACIÓN DE RECONOCIMIENTO:

Rango               Estado              Decisión
───────────────────────────────────────────────────
90-100%             Muy similar         ✅ COINCIDE DEFINITIVAMENTE
75-89%              Similar             ✅ PROBABLEMENTE COINCIDE
50-74%              Parcialmente similar ⚠️ REVISAR MANUALMENTE
0-49%               Muy diferente       ❌ NO COINCIDE

Ejemplo de salida:
  ✅ COINCIDENCIA ENCONTRADA
  Nombre: Juan Pérez
  Puntuación: 92.34%
  
  Todas las puntuaciones:
  - Juan Pérez: 92.34%
  - María García: 45.12%
  - Pedro López: 38.90%

═══════════════════════════════════════════════════════════════════════════════

⚠️ PROBLEMAS COMUNES Y SOLUCIONES
───────────────────────────────────────────────────────────────────────────────

PROBLEMA 1: "ModuleNotFoundError: No module named 'PIL'"
─────────────────────────────────────────────────────────
Solución:
  pip install Pillow
  
O ejecutar el setup automático:
  python setup.py

PROBLEMA 2: "DLL not found: DermalogFaceDetection2.dll"
─────────────────────────────────────────────────────
Causas posibles:
  • SDK no instalado en la ruta correcta
  • ComponentSystem no instalado
  
Solución:
  1. Verifique que SDK está en:
     C:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0
  
  2. Verifique que ComponentSystem está en:
     C:\Program Files\Dermalog\ComponentSystem
  
  3. Agregue a PATH (si es necesario):
     Configuración > Variables de entorno > Editar PATH
     Agregar: C:\Program Files\Dermalog\ComponentSystem

PROBLEMA 3: "FPC_ERROR_NO_LICENCE"
───────────────────────────────────
Causa: Licencia no válida o expirada

Solución:
  1. Verificar que la licencia está instalada
  2. Contactar a Dermalog para renovación
  3. Reinstalar SDK con licencia

PROBLEMA 4: "No se detectó rostro"
──────────────────────────────────
Causas posibles:
  • Resolución muy baja (< 300x300)
  • Rostro muy pequeño (< 5% de imagen)
  • Imagen borrosa o de mala calidad
  
Soluciones:
  1. Usar imagen de mayor resolución
  2. Aumentar zoom al rostro
  3. Mejor iluminación
  4. Rostro frente a la cámara

PROBLEMA 5: "Archivo no encontrado"
───────────────────────────────────
Solución:
  1. Usar rutas completas: C:\ruta\completa\foto.jpg
  2. No usar espacios o caracteres especiales
  3. Usar / o \\ para separadores
  4. Verificar que el archivo existe

═══════════════════════════════════════════════════════════════════════════════

📊 ESTRUCTURA DE DIRECTORIOS DESPUÉS DE INSTALAR
───────────────────────────────────────────────────────────────────────────────

FACIAL/
├── application.py             # Aplicación principal
├── interactive_demo.py        # Menú interactivo
├── config.py                  # Configuración
├── ...más archivos...
│
├── data/                      # Se crea automáticamente
│   ├── faces/                 # Fotos de rostros registrados
│   ├── templates/             # Plantillas procesadas
│   ├── faces_database.json    # Base de datos principal
│   │   └── Ejemplo:
│   │   {
│   │     "Juan Pérez": {
│   │       "name": "Juan Pérez",
│   │       "template": "base64encoded...",
│   │       "registered_date": "2024-01-15T10:30:45.123456"
│   │     }
│   │   }
│   └── backups/               # Copias de seguridad automáticas
│
└── logs/                      # Se crea automáticamente
    └── facial_recognition.log # Archivo de eventos

═══════════════════════════════════════════════════════════════════════════════

🛠️ PERSONALIZACIÓN BÁSICA
───────────────────────────────────────────────────────────────────────────────

Editar config.py para cambiar:

1. UMBRAL DE RECONOCIMIENTO:
   Abrir config.py y buscar:
   
   FACE_RECOGNITION_CONFIG = {
       "matching_threshold": 50.0,  # ← Cambiar aquí
   }
   
   Valores:
   • 30 = Más permisivo (reconoce similares)
   • 50 = Balanceado (recomendado)
   • 70 = Más estricto (solo idénticos)

2. TAMAÑO MÍNIMO DE ROSTRO:
   
   FACE_DETECTION_CONFIG = {
       "min_face_size": 0.05,  # ← Cambiar aquí (0.01 - 0.20)
   }

3. FORMATOS SOPORTADOS:
   
   IMAGE_CONFIG = {
       "supported_formats": [".jpg", ".jpeg", ".png", ".bmp"],
   }

═══════════════════════════════════════════════════════════════════════════════

📚 DOCUMENTACIÓN ADICIONAL
───────────────────────────────────────────────────────────────────────────────

Consulte estos archivos para más información:

README.md
  → Documentación técnica completa
  → Uso avanzado
  → API de programador

GUIA_INSTALACION.md
  → Guía paso a paso en español
  → Troubleshooting detallado
  → Ejemplos adicionales

═══════════════════════════════════════════════════════════════════════════════

💡 CONSEJOS PRÁCTICOS
───────────────────────────────────────────────────────────────────────────────

1. CALIDAD DE IMÁGENES
   ✓ Buena iluminación (frontal)
   ✓ Rostro ocupando 20-80% de la imagen
   ✓ Resolución 640x480 mínimo (recomendado 1920x1080)
   ✓ Foto nítida, no borrosa

2. REGISTRO EXITOSO
   ✓ Registre con rostro frontal
   ✓ Evite gafas de sol o sombreros
   ✓ Registro con expresión neutra
   ✓ Evite cambios extremos (barba, maquillaje)

3. RECONOCIMIENTO EXITOSO
   ✓ Condiciones similares al registro
   ✓ Iluminación parecida
   ✓ Distancia similar
   ✓ Ángulo similar

4. MANTENIMIENTO
   ✓ Revisar logs regularmente
   ✓ Hacer backup manual ocasionalmente
   ✓ Actualizar fotos si hay cambios significativos
   ✓ Monitorear el rendimiento

5. SEGURIDAD
   ✓ Proteger archivo faces_database.json
   ✓ Hacer backup regular
   ✓ Revisar logs de acceso
   ✓ Cambiar threshold según necesidades

═══════════════════════════════════════════════════════════════════════════════

🆘 OBTENER AYUDA
───────────────────────────────────────────────────────────────────────────────

Si encuentra problemas:

1. REVISAR LOGS:
   Abrir archivo: logs/facial_recognition.log
   Buscar "ERROR" para identificar el problema

2. EJECUTAR DIAGNÓSTICO:
   python setup.py
   Este script verifica todo y reporta problemas

3. EJECUTAR PRUEBAS:
   python test_modules.py
   Ejecuta pruebas unitarias

4. VERIFICAR INSTALACIÓN:
   python -c "from application import FacialRecognitionApp; print('OK')"

5. CONTACTO:
   • Ver documentación oficial de Dermalog
   • Revisar archivos de ejemplo
   • Consultar README.md y GUIA_INSTALACION.md

═══════════════════════════════════════════════════════════════════════════════

✅ CHECKLIST DE VERIFICACIÓN
───────────────────────────────────────────────────────────────────────────────

Antes de comenzar a usar:

  ☐ Python 3.8+ instalado
  ☐ SDK de Dermalog instalado
  ☐ Se ejecutó python setup.py sin errores
  ☐ Se ejecutó python test_modules.py sin fallos
  ☐ Tengo fotos de prueba (resolución >= 300x300)
  ☐ Entiendo el umbral de similitud (50-100%)
  ☐ Sé cómo registrar un rostro
  ☐ Sé cómo reconocer un rostro
  ☐ He probado el menú interactivo
  ☐ He revisado al menos un ejemplo

═══════════════════════════════════════════════════════════════════════════════

🎉 ¡LISTO PARA COMENZAR!

Próximo paso: python interactive_demo.py  # moved to removed/20260208_224042

═══════════════════════════════════════════════════════════════════════════════
