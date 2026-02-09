═══════════════════════════════════════════════════════════════════════════════
    SERVIDOR WEB - INSTRUCCIONES DE INICIO RÁPIDO
═══════════════════════════════════════════════════════════════════════════════

🚀 INICIO EN 3 PASOS

PASO 1: Instalar Dependencias
───────────────────────────────────────────────────────────────────────────────
Opción A - Automático (Recomendado):
  Hacer doble clic en: start_web_server.bat
  Seleccionar opción 4

Opción B - Manual:
  python install_web_requirements.py

Paquetes que se instalan:
  • Flask (servidor web)
  • Flask-CORS (soporte CORS)
  • Pillow (procesamiento de imágenes)


PASO 2: Iniciar Servidor
───────────────────────────────────────────────────────────────────────────────
Opción A - Interfaz Gráfica (Windows):
  Hacer doble clic en: start_web_server.bat
  Seleccionar opción 1

Opción B - Línea de Comandos:
  Terminal (cmd o PowerShell):
  cd C:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0\FACIAL
  python web_server.py

El servidor iniciará en: http://127.0.0.1:8080


PASO 3: Abrir en Navegador
───────────────────────────────────────────────────────────────────────────────
Abrir navegador y ir a:
  http://localhost:8080

¡Listo! El servidor está corriendo con cámara web en tiempo real.


═══════════════════════════════════════════════════════════════════════════════

📋 INTERFAZ WEB

La página incluye 4 secciones principales:

1. CAPTURA EN VIVO
   ├─ Video en tiempo real de cámara web
   ├─ Botones: Capturar, Reconocer, Detectar
   ├─ Indicador de estado automático
   └─ Resultados visuales con puntuaciones

2. REGISTRAR ROSTRO
   ├─ Ingresa nombre de la persona
   ├─ Captura foto desde cámara
   ├─ Registra en base de datos
   └─ Validación automática

3. ROSTROS REGISTRADOS
   ├─ Lista de todos los rostros
   ├─ Fecha de registro
   ├─ Botón eliminar
   └─ Actualización en tiempo real

4. ESTADÍSTICAS
   ├─ Total de rostros
   ├─ Tamaño de base de datos
   ├─ Fecha última modificación
   └─ Información del sistema


═══════════════════════════════════════════════════════════════════════════════

🎯 FLUJO DE USO

REGISTRAR UN ROSTRO:
  1. Sección "Registrar Rostro"
  2. Ingresee nombre (ej: "Juan Pérez")
  3. Botón "Capturar" (toma foto de cámara)
  4. Botón "Guardar Rostro"
  5. ✅ Rostro registrado

RECONOCER PERSONA:
  1. Sección "Captura en Vivo"
  2. Botón "Reconocer"
  3. El sistema compara con base de datos
  4. Muestra: Nombre y puntuación (%)
  5. Si > 50%: Reconocido
  6. Si < 50%: No reconocido

DETECCIÓN EN TIEMPO REAL:
  1. El sistema analiza cada 500ms automáticamente
  2. Muestra indicador de estado
  3. Si detecta: Muestra nombre y puntuación
  4. Color verde = Reconocido
  5. Color rojo = No reconocido


═══════════════════════════════════════════════════════════════════════════════

⚙️ OPCIONES DE SERVIDOR

Localhost (por defecto):
  python web_server.py
  Acceso: http://127.0.0.1:8080
  Solo local

Puerto diferente:
  python web_server.py --port 8080
  Acceso: http://127.0.0.1:8080

Acceso público (red local):
  python web_server.py --public
  Acceso: http://[IP_MÁQUINA]:8080
  Desde otras máquinas en la red

Combinado:
  python web_server.py --public --port 8080
  Acceso desde otras máquinas en puerto 8080

Modo debug (desarrollo):
  python web_server.py --debug
  Recargar automático al cambiar código


═══════════════════════════════════════════════════════════════════════════════

📱 USAR DESDE OTRA MÁQUINA

1. Ambas máquinas en la misma red
2. Inicia servidor con --public:
   python web_server.py --public --port 8080

3. Encuentra IP de la máquina:
   Windows: ipconfig
   Linux: ifconfig
   Busca "IPv4 Address"

4. Desde otra máquina, abre:
   http://[IP_MÁQUINA]:8080
   Ej: http://192.168.1.100:8080


═══════════════════════════════════════════════════════════════════════════════

🔐 PERMITIR ACCESO A CÁMARA

1. El navegador pedirá permiso de cámara
2. Hacer clic en "Permitir"
3. Si se negó acceso:
   ├─ Chrome: Ajustes > Privacidad > Cámara
   ├─ Firefox: Preferencias > Privacidad > Permisos
   └─ Edge: Configuración > Privacidad > Cámara


═══════════════════════════════════════════════════════════════════════════════

🐛 TROUBLESHOOTING

PROBLEMA: "ModuleNotFoundError: No module named 'flask'"
─────────────────────────────────────────────────────────
Solución:
  python install_web_requirements.py

PROBLEMA: "Cámara no funciona"
──────────────────────────────
Verificar:
  1. Permitir acceso en navegador
  2. Cámara no está en uso por otro programa
  3. Permisos del SO (Windows > Privacidad > Cámara)
  4. Probar en navegador diferente

PROBLEMA: "Error de conexión"
────────────────────────────
Verificar:
  1. Servidor está corriendo
  2. Puerto correcto (8080 por defecto)
  3. Firewall no bloquea puerto
  4. Revisar web_server.log

PROBLEMA: "No detecta rostros"
──────────────────────────────
Verificar:
  1. Rostro visible en cámara
  2. Buena iluminación
  3. Resolución mínima 300x300
  4. Distancia adecuada (30-80cm)

PROBLEMA: "Reconocimiento lento"
────────────────────────────────
Soluciones:
  1. Aumentar intervalo de reconocimiento
  2. Reducir resolución de cámara
  3. Cerrar otros programas pesados
  4. Revisar CPU/RAM en Task Manager


═══════════════════════════════════════════════════════════════════════════════

📊 MONITOREO

VER LOGS EN TIEMPO REAL:
  Windows PowerShell:
    Get-Content web_server.log -Wait

  Línea de comandos:
    type web_server.log

  Poder buscar errores:
    findstr /i "error" web_server.log


═══════════════════════════════════════════════════════════════════════════════

🔌 API ENDPOINTS (para desarrollo)

GET /api/status
  Obtiene estado del sistema

POST /api/recognize
  Reconoce rostro en imagen
  Body: { image: "data:image/jpeg;base64,..." }

POST /api/register
  Registra nuevo rostro
  Body: { name: "Nombre", image: "data:image/jpeg;base64,..." }

POST /api/detect
  Detecta rostros en imagen
  Body: { image: "data:image/jpeg;base64,..." }

GET /api/list-faces
  Lista rostros registrados

DELETE /api/delete-face/<name>
  Elimina un rostro

GET /api/statistics
  Obtiene estadísticas de BD


═══════════════════════════════════════════════════════════════════════════════

📚 ARCHIVOS

web_server.py
  Servidor principal (Flask)

index.html
  Página web principal

app.js
  Lógica del cliente (JavaScript)

web_server.log
  Registro de eventos y errores

WEB_SERVER_README.md
  Documentación completa

start_web_server.bat
  Launcher interactivo (Windows)

install_web_requirements.py
  Instalador de dependencias


═══════════════════════════════════════════════════════════════════════════════

✅ CHECKLIST

  ☐ Instalar dependencias (paso 1)
  ☐ Iniciar servidor (paso 2)
  ☐ Abrir http://localhost:8080 (paso 3)
  ☐ Permitir acceso a cámara
  ☐ Ver video en vivo
  ☐ Registrar un rostro
  ☐ Reconocer un rostro
  ☐ Detectar rostros
  ☐ Ver estadísticas
  ☐ Eliminar un rostro


═══════════════════════════════════════════════════════════════════════════════

🎉 ¡SERVIDOR WEB LISTO!

El sistema está completamente funcional con:
  ✓ Captura en tiempo real
  ✓ Reconocimiento automático
  ✓ Detección de rostros
  ✓ Gestión de base de datos
  ✓ Interfaz visual moderna
  ✓ Responsive design
  ✓ Indicadores en vivo

═══════════════════════════════════════════════════════════════════════════════
