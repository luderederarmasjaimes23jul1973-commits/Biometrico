"""
DERMALOG Face Recognition Web Application
Main application with web interface for face detection and recognition
"""

import os
import sys
import json
import base64
import tempfile
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler
import webbrowser

# Import SDK wrapper
from sdk_wrapper import FaceSDK, DermalogSDKError

# Global SDK instance
sdk = None
registered_faces = {}  # name -> template_data

# Application directory
APP_DIR = Path(__file__).parent
TEMPLATES_DIR = APP_DIR / "templates"


class FaceRecognitionHandler(SimpleHTTPRequestHandler):
    """HTTP request handler for the face recognition API"""
    
    def log_message(self, format, *args):
        """Custom log format"""
        print(f"[WEB] {args[0]}")
    
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_html()
        elif self.path == '/api/status':
            self.send_status()
        elif self.path == '/api/registered':
            self.send_registered_list()
        else:
            super().do_GET()
    
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        if self.path == '/api/detect':
            self.handle_detect(post_data)
        elif self.path == '/api/register':
            self.handle_register(post_data)
        elif self.path == '/api/recognize':
            self.handle_recognize(post_data)
        elif self.path == '/api/delete':
            self.handle_delete(post_data)
        else:
            self.send_error(404)
    
    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def send_status(self):
        global sdk
        if sdk and sdk._initialized:
            versions = sdk.get_versions()
            self.send_json({
                "status": "initialized",
                "versions": versions,
                "registered_count": len(registered_faces)
            })
        else:
            self.send_json({"status": "not_initialized"})
    
    def send_registered_list(self):
        self.send_json({"registered": list(registered_faces.keys())})
    
    def handle_detect(self, post_data):
        global sdk
        try:
            data = json.loads(post_data)
            image_data = base64.b64decode(data['image'].split(',')[1])
            
            # Save to temp file
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
                f.write(image_data)
                temp_path = f.name
            
            try:
                faces = sdk.detect_faces_in_file(temp_path)
                # Remove internal data before sending
                for face in faces:
                    if '_keypoints_raw' in face:
                        del face['_keypoints_raw']
                
                self.send_json({
                    "success": True,
                    "faces": faces
                })
            finally:
                os.unlink(temp_path)
                
        except Exception as e:
            self.send_json({"success": False, "error": str(e)}, 500)
    
    def handle_register(self, post_data):
        global sdk, registered_faces
        try:
            data = json.loads(post_data)
            name = data['name']
            image_data = base64.b64decode(data['image'].split(',')[1])
            
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
                f.write(image_data)
                temp_path = f.name
            
            try:
                template = sdk.create_face_template_from_file(temp_path)
                if template:
                    registered_faces[name] = template
                    # Save to file for persistence
                    save_registered_faces()
                    self.send_json({
                        "success": True,
                        "message": f"Face registered for {name}"
                    })
                else:
                    self.send_json({
                        "success": False,
                        "error": "No face detected in image"
                    })
            finally:
                os.unlink(temp_path)
                
        except Exception as e:
            self.send_json({"success": False, "error": str(e)}, 500)
    
    def handle_recognize(self, post_data):
        global sdk, registered_faces
        try:
            data = json.loads(post_data)
            image_data = base64.b64decode(data['image'].split(',')[1])
            
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
                f.write(image_data)
                temp_path = f.name
            
            try:
                template = sdk.create_face_template_from_file(temp_path)
                if not template:
                    self.send_json({
                        "success": False,
                        "error": "No face detected"
                    })
                    return
                
                best_match = None
                best_score = 0
                all_scores = {}
                
                for name, registered_template in registered_faces.items():
                    try:
                        score = sdk.compare_faces(template, registered_template)
                        all_scores[name] = score
                        if score > best_score:
                            best_score = score
                            best_match = name
                    except Exception as e:
                        print(f"[ERROR] Error comparing with {name}: {e}")
                
                threshold = 50  # Matching threshold
                if best_score > threshold:
                    self.send_json({
                        "success": True,
                        "match": True,
                        "name": best_match,
                        "score": best_score,
                        "all_scores": all_scores
                    })
                else:
                    self.send_json({
                        "success": True,
                        "match": False,
                        "score": best_score,
                        "all_scores": all_scores
                    })
                    
            finally:
                os.unlink(temp_path)
                
        except Exception as e:
            self.send_json({"success": False, "error": str(e)}, 500)
    
    def handle_delete(self, post_data):
        global registered_faces
        try:
            data = json.loads(post_data)
            name = data['name']
            if name in registered_faces:
                del registered_faces[name]
                save_registered_faces()
                self.send_json({"success": True, "message": f"Deleted {name}"})
            else:
                self.send_json({"success": False, "error": f"{name} not found"})
        except Exception as e:
            self.send_json({"success": False, "error": str(e)}, 500)
    
    def send_html(self):
        html = get_html_content()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))


def save_registered_faces():
    """Save registered faces to disk"""
    save_path = APP_DIR / "registered_faces.json"
    save_data = {}
    for name, template in registered_faces.items():
        save_data[name] = base64.b64encode(template).decode('utf-8')
    with open(save_path, 'w') as f:
        json.dump(save_data, f)
    print(f"[OK] Saved {len(registered_faces)} faces to {save_path}")


def load_registered_faces():
    """Load registered faces from disk"""
    global registered_faces
    save_path = APP_DIR / "registered_faces.json"
    if save_path.exists():
        with open(save_path, 'r') as f:
            save_data = json.load(f)
        for name, template_b64 in save_data.items():
            registered_faces[name] = base64.b64decode(template_b64)
        print(f"[OK] Loaded {len(registered_faces)} registered faces")


def get_html_content():
    return '''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DERMALOG Face Recognition</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0d1b2a 0%, #1b263b 50%, #415a77 100%);
            min-height: 100vh;
            color: #e0e1dd;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }
        header {
            text-align: center;
            padding: 30px 0;
            border-bottom: 1px solid rgba(255,255,255,0.1);
            margin-bottom: 30px;
        }
        h1 {
            font-size: 2.8rem;
            background: linear-gradient(90deg, #00b4d8, #90e0ef, #48cae4);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
            text-shadow: 0 0 30px rgba(0,180,216,0.3);
        }
        .subtitle { color: #778da9; font-size: 1.1rem; }
        .status-bar {
            background: rgba(255,255,255,0.05);
            padding: 15px 25px;
            border-radius: 15px;
            margin: 20px 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
        }
        .status-indicator {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .status-dot {
            width: 14px;
            height: 14px;
            border-radius: 50%;
            background: #00ff88;
            box-shadow: 0 0 15px #00ff88;
            animation: pulse 2s infinite;
        }
        .status-dot.error { background: #ff4444; box-shadow: 0 0 15px #ff4444; }
        @keyframes pulse {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.7; transform: scale(0.95); }
        }
        .main-content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
        }
        .card {
            background: rgba(255,255,255,0.03);
            border-radius: 20px;
            padding: 25px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.08);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 20px 40px rgba(0,0,0,0.3);
        }
        .card h2 {
            font-size: 1.4rem;
            margin-bottom: 20px;
            color: #00b4d8;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        #video-container {
            position: relative;
            width: 100%;
            aspect-ratio: 4/3;
            background: linear-gradient(135deg, #0d1b2a, #1b263b);
            border-radius: 15px;
            overflow: hidden;
            border: 2px solid rgba(0,180,216,0.3);
        }
        #video {
            width: 100%;
            height: 100%;
            object-fit: cover;
            transform: scaleX(-1);
        }
        #canvas { display: none; }
        .controls {
            display: flex;
            gap: 12px;
            margin-top: 20px;
            flex-wrap: wrap;
        }
        .btn {
            padding: 14px 28px;
            border: none;
            border-radius: 12px;
            font-size: 1rem;
            cursor: pointer;
            transition: all 0.3s ease;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .btn-primary {
            background: linear-gradient(135deg, #00b4d8, #0077b6);
            color: white;
            box-shadow: 0 4px 15px rgba(0,180,216,0.3);
        }
        .btn-success {
            background: linear-gradient(135deg, #2ecc71, #27ae60);
            color: white;
            box-shadow: 0 4px 15px rgba(46,204,113,0.3);
        }
        .btn-warning {
            background: linear-gradient(135deg, #f39c12, #e67e22);
            color: white;
            box-shadow: 0 4px 15px rgba(243,156,18,0.3);
        }
        .btn:hover {
            transform: translateY(-3px);
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        }
        .btn:active { transform: translateY(0); }
        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none !important;
        }
        .input-group {
            margin-bottom: 20px;
        }
        .input-group label {
            display: block;
            margin-bottom: 8px;
            color: #90e0ef;
            font-weight: 500;
        }
        .input-group input {
            width: 100%;
            padding: 14px 18px;
            border: 2px solid rgba(0,180,216,0.3);
            border-radius: 12px;
            background: rgba(255,255,255,0.05);
            color: #e0e1dd;
            font-size: 1rem;
            transition: border-color 0.3s ease, box-shadow 0.3s ease;
        }
        .input-group input:focus {
            outline: none;
            border-color: #00b4d8;
            box-shadow: 0 0 20px rgba(0,180,216,0.2);
        }
        .input-group input::placeholder { color: #778da9; }
        .results {
            margin-top: 20px;
            padding: 20px;
            background: rgba(0,0,0,0.2);
            border-radius: 15px;
            min-height: 120px;
            border: 1px solid rgba(255,255,255,0.05);
        }
        .result-item {
            padding: 15px 20px;
            background: rgba(255,255,255,0.03);
            border-radius: 12px;
            margin-bottom: 10px;
            border-left: 4px solid #00b4d8;
        }
        .result-item.success { border-left-color: #00ff88; background: rgba(0,255,136,0.05); }
        .result-item.error { border-left-color: #ff4444; background: rgba(255,68,68,0.05); }
        .result-item.warning { border-left-color: #f39c12; background: rgba(243,156,18,0.05); }
        .result-item strong { color: #90e0ef; }
        .registered-list {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 15px;
            max-height: 150px;
            overflow-y: auto;
        }
        .registered-item {
            background: linear-gradient(135deg, rgba(0,180,216,0.2), rgba(0,119,182,0.2));
            padding: 10px 18px;
            border-radius: 25px;
            font-size: 0.9rem;
            display: flex;
            align-items: center;
            gap: 10px;
            border: 1px solid rgba(0,180,216,0.3);
        }
        .registered-item .delete-btn {
            background: rgba(255,68,68,0.3);
            border: none;
            color: #ff6b6b;
            cursor: pointer;
            border-radius: 50%;
            width: 22px;
            height: 22px;
            font-size: 14px;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.2s ease;
        }
        .registered-item .delete-btn:hover {
            background: #ff4444;
            color: white;
        }
        .version-info {
            font-size: 0.85rem;
            color: #778da9;
            margin-top: 5px;
        }
        .loading {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(255,255,255,0.3);
            border-radius: 50%;
            border-top-color: #00b4d8;
            animation: spin 1s linear infinite;
        }
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        .score-bar {
            height: 8px;
            background: rgba(255,255,255,0.1);
            border-radius: 4px;
            margin-top: 8px;
            overflow: hidden;
        }
        .score-fill {
            height: 100%;
            border-radius: 4px;
            transition: width 0.5s ease;
        }
        .score-high { background: linear-gradient(90deg, #00ff88, #2ecc71); }
        .score-medium { background: linear-gradient(90deg, #f39c12, #e67e22); }
        .score-low { background: linear-gradient(90deg, #e74c3c, #c0392b); }
        @media (max-width: 900px) {
            .main-content { grid-template-columns: 1fr; }
            h1 { font-size: 2rem; }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🔐 DERMALOG Face Recognition</h1>
            <p class="subtitle">Sistema Profesional de Detección y Reconocimiento Facial Biométrico</p>
        </header>
        
        <div class="status-bar">
            <div class="status-indicator">
                <div class="status-dot" id="statusDot"></div>
                <div>
                    <span id="statusText">Inicializando SDK...</span>
                    <div class="version-info" id="versionInfo"></div>
                </div>
            </div>
            <div id="registeredCount">👥 Registrados: 0</div>
        </div>
        
        <div class="main-content">
            <div class="card">
                <h2>📷 Cámara en Vivo</h2>
                <div id="video-container">
                    <video id="video" autoplay playsinline></video>
                </div>
                <canvas id="canvas"></canvas>
                <div class="controls">
                    <button class="btn btn-primary" onclick="detectFaces()" id="btnDetect">
                        🔍 Detectar Rostros
                    </button>
                    <button class="btn btn-success" onclick="recognize()" id="btnRecognize">
                        🎯 Reconocer
                    </button>
                </div>
                
                <h2 style="margin-top: 30px;">📊 Resultados</h2>
                <div class="results" id="results">
                    <p style="color: #778da9; text-align: center; padding: 20px;">
                        Los resultados de detección y reconocimiento aparecerán aquí...
                    </p>
                </div>
            </div>
            
            <div class="card">
                <h2>👤 Registrar Nueva Persona</h2>
                <div class="input-group">
                    <label for="personName">Nombre de la persona:</label>
                    <input type="text" id="personName" placeholder="Ingrese el nombre completo...">
                </div>
                <button class="btn btn-warning" onclick="registerFace()" id="btnRegister">
                    📝 Registrar Rostro
                </button>
                
                <h2 style="margin-top: 30px;">📋 Personas Registradas</h2>
                <div class="registered-list" id="registeredList">
                    <p style="color: #778da9;">No hay personas registradas</p>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        let video, canvas, ctx;
        let isProcessing = false;
        
        async function init() {
            video = document.getElementById('video');
            canvas = document.getElementById('canvas');
            ctx = canvas.getContext('2d');
            
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ 
                    video: { width: 640, height: 480, facingMode: 'user' } 
                });
                video.srcObject = stream;
                await video.play();
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                console.log('Camera initialized');
            } catch (err) {
                console.error('Camera error:', err);
                showResult('⚠️ Error al acceder a la cámara: ' + err.message, 'error');
            }
            
            checkStatus();
            setInterval(checkStatus, 5000);
        }
        
        async function checkStatus() {
            try {
                const res = await fetch('/api/status');
                const data = await res.json();
                const dot = document.getElementById('statusDot');
                const text = document.getElementById('statusText');
                const version = document.getElementById('versionInfo');
                
                if (data.status === 'initialized') {
                    dot.className = 'status-dot';
                    text.textContent = '✅ SDK Activo';
                    version.textContent = `FD: v${data.versions.FaceDetection} | FR: v${data.versions.FaceRecognition}`;
                    document.getElementById('registeredCount').textContent = `👥 Registrados: ${data.registered_count}`;
                    updateRegisteredList();
                } else {
                    dot.className = 'status-dot error';
                    text.textContent = '❌ SDK No Inicializado';
                }
            } catch (err) {
                document.getElementById('statusDot').className = 'status-dot error';
                document.getElementById('statusText').textContent = '❌ Error de Conexión';
            }
        }
        
        async function updateRegisteredList() {
            try {
                const res = await fetch('/api/registered');
                const data = await res.json();
                const list = document.getElementById('registeredList');
                if (data.registered.length === 0) {
                    list.innerHTML = '<p style="color: #778da9;">No hay personas registradas</p>';
                } else {
                    list.innerHTML = data.registered.map(name => 
                        `<span class="registered-item">
                            👤 ${name}
                            <button class="delete-btn" onclick="deletePerson('${name}')" title="Eliminar">×</button>
                        </span>`
                    ).join('');
                }
            } catch (err) {
                console.error('Error updating list:', err);
            }
        }
        
        function captureFrame() {
            ctx.save();
            ctx.scale(-1, 1);
            ctx.drawImage(video, -canvas.width, 0, canvas.width, canvas.height);
            ctx.restore();
            return canvas.toDataURL('image/jpeg', 0.9);
        }
        
        function setProcessing(processing) {
            isProcessing = processing;
            document.getElementById('btnDetect').disabled = processing;
            document.getElementById('btnRecognize').disabled = processing;
            document.getElementById('btnRegister').disabled = processing;
        }
        
        async function detectFaces() {
            if (isProcessing) return;
            setProcessing(true);
            
            const image = captureFrame();
            showResult('<div class="loading"></div> Detectando rostros...', 'info');
            
            try {
                const res = await fetch('/api/detect', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({image})
                });
                const data = await res.json();
                
                if (data.success) {
                    if (data.faces.length > 0) {
                        let html = `<div class="result-item success">
                            <strong>✅ ${data.faces.length} rostro(s) detectado(s)</strong>`;
                        data.faces.forEach((face, i) => {
                            const q = face.quality?.toFixed(1) || 'N/A';
                            html += `<p style="margin-top:10px">
                                <strong>Rostro ${i+1}:</strong> Calidad: ${q}%<br>
                                Pose: Roll ${face.pose.roll?.toFixed(1)}°, 
                                Pitch ${face.pose.pitch?.toFixed(1)}°, 
                                Yaw ${face.pose.yaw?.toFixed(1)}°
                            </p>`;
                        });
                        html += '</div>';
                        document.getElementById('results').innerHTML = html;
                    } else {
                        showResult('⚠️ No se detectaron rostros en la imagen', 'warning');
                    }
                } else {
                    showResult('❌ Error: ' + data.error, 'error');
                }
            } catch (err) {
                showResult('❌ Error de conexión: ' + err.message, 'error');
            } finally {
                setProcessing(false);
            }
        }
        
        async function registerFace() {
            if (isProcessing) return;
            
            const name = document.getElementById('personName').value.trim();
            if (!name) {
                showResult('⚠️ Por favor ingrese un nombre', 'warning');
                return;
            }
            
            setProcessing(true);
            const image = captureFrame();
            showResult('<div class="loading"></div> Registrando rostro...', 'info');
            
            try {
                const res = await fetch('/api/register', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({name, image})
                });
                const data = await res.json();
                
                if (data.success) {
                    showResult(`✅ ${name} registrado exitosamente!`, 'success');
                    document.getElementById('personName').value = '';
                    updateRegisteredList();
                    checkStatus();
                } else {
                    showResult('❌ ' + data.error, 'error');
                }
            } catch (err) {
                showResult('❌ Error: ' + err.message, 'error');
            } finally {
                setProcessing(false);
            }
        }
        
        async function recognize() {
            if (isProcessing) return;
            setProcessing(true);
            
            const image = captureFrame();
            showResult('<div class="loading"></div> Reconociendo...', 'info');
            
            try {
                const res = await fetch('/api/recognize', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({image})
                });
                const data = await res.json();
                
                if (data.success) {
                    if (data.match) {
                        const scoreClass = data.score > 80 ? 'score-high' : data.score > 60 ? 'score-medium' : 'score-low';
                        document.getElementById('results').innerHTML = `
                            <div class="result-item success">
                                <strong>🎯 ¡Coincidencia Encontrada!</strong>
                                <p style="margin-top:10px; font-size:1.2rem">
                                    <strong>Identidad:</strong> ${data.name}
                                </p>
                                <p><strong>Confianza:</strong> ${data.score.toFixed(1)}%</p>
                                <div class="score-bar">
                                    <div class="score-fill ${scoreClass}" style="width: ${data.score}%"></div>
                                </div>
                            </div>`;
                    } else {
                        document.getElementById('results').innerHTML = `
                            <div class="result-item error">
                                <strong>❌ Sin Coincidencia</strong>
                                <p style="margin-top:10px">
                                    Mejor puntuación: ${data.score.toFixed(1)}% (umbral: 50%)
                                </p>
                                <div class="score-bar">
                                    <div class="score-fill score-low" style="width: ${data.score}%"></div>
                                </div>
                            </div>`;
                    }
                } else {
                    showResult('❌ ' + data.error, 'error');
                }
            } catch (err) {
                showResult('❌ Error: ' + err.message, 'error');
            } finally {
                setProcessing(false);
            }
        }
        
        async function deletePerson(name) {
            if (!confirm(`¿Eliminar a ${name}?`)) return;
            
            try {
                const res = await fetch('/api/delete', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({name})
                });
                const data = await res.json();
                if (data.success) {
                    showResult(`✅ ${name} eliminado`, 'success');
                    updateRegisteredList();
                    checkStatus();
                }
            } catch (err) {
                showResult('❌ Error: ' + err.message, 'error');
            }
        }
        
        function showResult(message, type) {
            const classes = { success: 'success', error: 'error', warning: 'warning', info: '' };
            document.getElementById('results').innerHTML = `
                <div class="result-item ${classes[type] || ''}">
                    ${message}
                </div>`;
        }
        
        // Start when page loads
        window.onload = init;
        
        // Handle Enter key in name input
        document.addEventListener('DOMContentLoaded', () => {
            document.getElementById('personName')?.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') registerFace();
            });
        });
    </script>
</body>
</html>'''


def main():
    global sdk
    
    print("=" * 70)
    print("  DERMALOG Face Recognition Application")
    print("  Python Interface using ctypes")
    print("=" * 70)
    
    # Initialize SDK
    print("\n[*] Initializing DERMALOG SDK...")
    sdk = FaceSDK()
    
    if sdk.initialize():
        versions = sdk.get_versions()
        print("\n[OK] SDK initialized successfully!")
        print(f"    - ImageExchange:   v{versions['ImageExchange']}")
        print(f"    - FaceDetection:   v{versions['FaceDetection']}")
        print(f"    - FaceRecognition: v{versions['FaceRecognition']}")
    else:
        print("\n[!] SDK initialization failed")
        print("[!] Please check that the DERMALOG SDK is properly installed")
        print("[!] and that you have a valid license.")
        return
    
    # Load registered faces
    load_registered_faces()
    
    # Start web server
    port = 8080
    server = HTTPServer(('0.0.0.0', port), FaceRecognitionHandler)
    
    print(f"\n[*] Starting web server...")
    print(f"[*] Open your browser at: http://localhost:{port}")
    print("[*] Press Ctrl+C to stop the server\n")
    print("-" * 70)
    
    # Open browser automatically
    webbrowser.open(f'http://localhost:{port}')
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\n[*] Shutting down server...")
        if sdk:
            sdk.uninitialize()
        server.shutdown()
        print("[OK] Server stopped. Goodbye!")


if __name__ == '__main__':
    main()
