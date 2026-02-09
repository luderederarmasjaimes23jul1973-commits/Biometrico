# DERMALOG Face Recognition - Servidor Web en Tiempo Real

Página web interactiva con soporte para cámara web y reconocimiento facial en tiempo real.

## 🚀 Inicio Rápido

### Paso 1: Instalar Dependencias Web
```bash
python install_web_requirements.py
```

Este script instala:
- Flask (servidor web)
- Flask-CORS (soporte CORS)
- Pillow (procesamiento de imágenes)

### Paso 2: Iniciar el Servidor
```bash
python web_server.py
```

El servidor se iniciará en `http://127.0.0.1:8080`

### Paso 3: Abrir en Navegador
Abra su navegador y vaya a:
```
http://localhost:8080
```

## 🎯 Características

### Reconocimiento en Tiempo Real
- **Captura continua** de video desde cámara web
- **Análisis automático** cada 500ms
- **Visualización en vivo** de resultados
- **Indicadores visuales** de estado

### Registro de Rostros
- Capturar rostro desde cámara web
- Registrar con nombre
- Almacenar en base de datos local
- Metadatos automáticos

### Detección de Rostros
- Detectar múltiples rostros en tiempo real
- Información de posición, tamaño y confianza
- Visualización de landmarks

### Gestión de Base de Datos
- Listar rostros registrados
- Eliminar rostros
- Ver estadísticas
- Monitoreo en vivo

## 🔧 Opciones de Inicio

### Localhost (por defecto)
```bash
python web_server.py
```
Accesible solo localmente en `http://127.0.0.1:8080`

### Acceso Público
```bash
python web_server.py --public
```
Accesible en `http://[IP_MÁQUINA]:8080` desde otras máquinas

### Puerto Personalizado
```bash
python web_server.py --port 8080
```

### Modo Debug
```bash
python web_server.py --debug
```
Habilita recarga automática y mejor debugging

### Combinado
```bash
python web_server.py --public --port 8080 --debug
```

## 📱 Interfaz Web

### Secciones Principales

#### 1. Captura en Vivo
- **Video en tiempo real** desde cámara web
- **Botones de control**:
  - 📷 Capturar: Toma una foto del video actual
  - ✅ Reconocer: Reconoce rostro en frame actual
  - 🔎 Detectar: Detecta todos los rostros
- **Indicador de estado** en tiempo real
- **Resultados visuales** con puntuaciones

#### 2. Registrar Rostro
- **Campo de nombre** para la persona
- **Capturar**: Toma foto desde cámara
- **Guardar**: Registra el rostro en BD
- **Validación** de entrada

#### 3. Rostros Registrados
- **Lista completa** de todos los rostros
- **Información**: Nombre y fecha de registro
- **Eliminar**: Borrar rostros individuales
- **Actualización en vivo**

#### 4. Estadísticas
- **Total de rostros** registrados
- **Tamaño de BD** en KB
- **Última modificación**
- **Información del sistema**

## 🔌 API Endpoints

### GET `/api/status`
Obtiene estado del sistema
```json
{
  "status": "ok",
  "registered_faces": 5,
  "database_file": "...",
  "database_size_kb": 123.45
}
```

### POST `/api/recognize`
Reconoce un rostro
```json
{
  "image": "data:image/jpeg;base64,..."
}
```

Respuesta:
```json
{
  "success": true,
  "match": true,
  "name": "Juan Pérez",
  "score": 92.34,
  "all_scores": {...}
}
```

### POST `/api/register`
Registra nuevo rostro
```json
{
  "name": "Juan Pérez",
  "image": "data:image/jpeg;base64,..."
}
```

### POST `/api/detect`
Detecta rostros en imagen
```json
{
  "image": "data:image/jpeg;base64,..."
}
```

Respuesta:
```json
{
  "success": true,
  "faces_detected": 2,
  "faces": [...]
}
```

### GET `/api/list-faces`
Lista rostros registrados

### DELETE `/api/delete-face/<name>`
Elimina un rostro

### GET `/api/statistics`
Obtiene estadísticas de BD

### GET `/api/config`
Obtiene configuración actual

## 🎨 Características de UI

### Diseño Responsive
- Funciona en desktop, tablet y móvil
- Adaptativo a diferentes resoluciones
- Interfaz moderna y oscura

### Indicadores Visuales
- 🟢 Sistema operativo (verde)
- 🔴 Sistema inactivo (rojo)
- 🟡 Procesando (amarillo)
- Animaciones suaves

### Barras de Progreso
- Puntuación de similitud visual
- Colores según nivel: Verde (alto), Amarillo (medio), Rojo (bajo)

### Notificaciones
- Mensajes de éxito
- Alertas de error
- Indicadores de carga

## 📋 Requisitos del Navegador

- **Chrome/Chromium** 67+
- **Firefox** 62+
- **Safari** 13+
- **Edge** 79+

### Características Necesarias
- WebRTC (acceso a cámara)
- Canvas API
- LocalStorage
- Fetch API
- Media Devices API

## 🔐 Seguridad

- **CORS habilitado** para API calls
- **Validación** en servidor
- **Encriptación base64** de imágenes
- **Sin almacenamiento** de imágenes en servidor
- **Logs de acceso** en `web_server.log`

## 🐛 Troubleshooting

### La cámara no funciona
- Permitir acceso a cámara en navegador
- Verificar permisos del sistema operativo
- Probar en navegador diferente
- Verificar que el navegador soporta WebRTC

### Reconocimiento lento
- Aumentar `recognitionInterval` en `app.js`
- Verificar resolución de cámara
- Verificar recursos del sistema

### Error de conexión a API
- Verificar que servidor está corriendo
- Verificar host y puerto correcto
- Revisar `web_server.log` para errores
- Verificar permisos de firewall

### Cámara en negativo
- Esto es normal (espejo horizontal)
- Se corrige internamente en procesamiento

## 📊 Archivos de Log

### web_server.log
Registra:
- Inicialización del servidor
- API calls
- Errores de procesamiento
- Eventos del sistema

Ver logs:
```bash
type web_server.log  # Windows
tail web_server.log  # Linux/Mac
```

## 🎯 Casos de Uso

### 1. Sistema de Control de Acceso
```
1. Registrar empleados autorizados
2. Al llegar, cámara captura rostro
3. Sistema verifica automáticamente
4. Acceso permitido/denegado
```

### 2. Identificación de Personas
```
1. Capturar foto o video
2. Reconocer en tiempo real
3. Obtener información de la persona
4. Ejecutar acción según resultado
```

### 3. Vigilancia Pasiva
```
1. Monitoreo continuo
2. Alertas cuando detecta personas conocidas
3. Registro de actividad
4. Reportes de eventos
```

## 🚀 Optimización

### Para Mejor Rendimiento
```python
# En web_server.py, aumentar intervalo
CONFIG.recognitionInterval = 1000  # 1 segundo en lugar de 500ms
```

### Para Mejor Precisión
```python
# En config.py, aumentar umbral
FACE_RECOGNITION_CONFIG["matching_threshold"] = 60.0  # Más estricto
```

### Para Uso Público
```bash
# Usar gunicorn en producción
pip install gunicorn
gunicorn --bind 0.0.0.0:8080 --workers 4 web_server:app
```

## 📞 Soporte

Para problemas:
1. Revisar `web_server.log`
2. Verificar console del navegador (F12)
3. Revisar documentación en README.md
4. Ejecutar `python setup.py` para verificar sistema

## 📝 Ejemplo de Uso en Producción

```bash
# Terminal 1: Iniciar servidor
python web_server.py --public --port 8000

# Terminal 2: Monitorear logs
tail -f web_server.log

# Desde navegador:
# http://[IP_MÁQUINA]:8000
```

## 🔄 Actualización en Tiempo Real

El sistema actualiza automáticamente:
- Status del sistema (cada carga)
- Lista de rostros (al registrar/eliminar)
- Estadísticas (cada 5 segundos)
- Reconocimiento (cada 500ms)

## ✅ Checklist

- ☐ Instalar dependencias web
- ☐ Verificar servidor inicia sin errores
- ☐ Acceder a http://localhost:8080
- ☐ Permitir acceso a cámara
- ☐ Registrar un rostro
- ☐ Reconocer un rostro
- ☐ Detectar rostros múltiples
- ☐ Ver estadísticas
- ☐ Eliminar un rostro

---

**¡Servidor web completo y listo para usar! 🎉**
