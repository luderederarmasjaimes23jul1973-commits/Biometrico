/**
 * DERMALOG Face Recognition - Web Application
 * Cliente JavaScript - VERSIÓN FUNCIONANDO
 */

console.log('========== APP.JS CARGANDO ==========');

// ============================================================================
// CONFIGURACIÓN GLOBAL
// ============================================================================

const CONFIG = {
    apiBaseUrl: 'http://127.0.0.1:8080/api',
    videoConstraints: {
        video: {
            width: { ideal: 1280 },
            height: { ideal: 720 },
            facingMode: 'user'
        },
        audio: false
    },
    recognitionInterval: 500
};

// ============================================================================
// VARIABLES GLOBALES
// ============================================================================

let video = null;
let canvas = null;
let mediaStream = null;
let recognitionInterval = null;
let capturedImage = null;
let isRecognizing = false;

// ============================================================================
// INICIALIZACIÓN
// ============================================================================

console.log('APP.JS: Esperando DOM...');

if (document.readyState === 'loading') {
    console.log('APP.JS: DOM cargando, esperando DOMContentLoaded');
    document.addEventListener('DOMContentLoaded', initApp);
} else {
    console.log('APP.JS: DOM ya listo, iniciando');
    initApp();
}

async function initApp() {
    console.log('========== INICIANDO APLICACIÓN ==========');
    
    try {
        // Obtener elementos del DOM
        video = document.getElementById('video');
        canvas = document.getElementById('canvas');
        
        console.log('✓ video element encontrado:', !!video);
        console.log('✓ canvas element encontrado:', !!canvas);
        
        if (!video || !canvas) {
            console.error('❌ Elementos DOM NO encontrados');
            return;
        }
        
        logInfo(`Navegador: ${detectBrowser()}`);
        logInfo(`getUserMedia disponible: ${navigator.mediaDevices ? 'SÍ' : 'NO'}`);
        
        // Inicializar cámara
        const cameraReady = await initializeCamera();
        
        if (cameraReady) {
            await loadFacesList();
            await loadStatistics();
            await updateSystemStatus();
            setupEventListeners();
            startContinuousRecognition();
            logSuccess('✅ Aplicación lista para usar');
        } else {
            logError('❌ No se pudo inicializar cámara');
        }
    } catch (error) {
        console.error('❌ Error en initApp:', error);
        logError(`Error: ${error.message}`);
    }
}

// ============================================================================
// LOGGING Y DETECCIÓN DE NAVEGADOR
// ============================================================================

const isChrome = /Chrome/.test(navigator.userAgent) && /Google Inc/.test(navigator.vendor);
const isFirefox = /Firefox/.test(navigator.userAgent);
const isSafari = /Safari/.test(navigator.userAgent) && !/Chrome/.test(navigator.userAgent);
const isEdge = /Edg/.test(navigator.userAgent);

function detectBrowser() {
    if (isChrome) return 'Chrome';
    if (isFirefox) return 'Firefox';
    if (isSafari) return 'Safari';
    if (isEdge) return 'Edge';
    return 'Desconocido';
}

function logInfo(msg) {
    console.log('ℹ️  ' + msg);
    updateStatusText(msg);
}

function logSuccess(msg) {
    console.log('✅ ' + msg);
    updateStatusText(msg);
}

function logError(msg) {
    console.error('❌ ' + msg);
    updateStatusText(msg);
    showError(msg);
}

function updateStatusText(text) {
    const statusText = document.getElementById('status-text');
    if (statusText) {
        statusText.textContent = text;
    }
}

// ============================================================================
// INICIALIZACIÓN DE CÁMARA - MEJORADA
// ============================================================================

async function initializeCamera() {
    logInfo('📷 Inicializando cámara...');
    
    try {
        // Verificar soporte de getUserMedia
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            throw new Error('getUserMedia no soportado en este navegador');
        }
        
        logInfo('✓ getUserMedia soportado');
        
        // Solicitar acceso a cámara
        logInfo('📷 Solicitando acceso a cámara...');
        
        try {
            mediaStream = await navigator.mediaDevices.getUserMedia(CONFIG.videoConstraints);
            logSuccess('✓ Permiso de cámara concedido');
        } catch (permissionError) {
            if (permissionError.name === 'NotAllowedError') {
                logError('❌ Permiso de cámara DENEGADO. Habilite en configuración del navegador.');
                showPermissionError();
                return false;
            } else if (permissionError.name === 'NotFoundError') {
                logError('❌ NO se encontró cámara en el sistema');
                showCameraNotFoundError();
                return false;
            } else if (permissionError.name === 'NotReadableError') {
                logError('❌ Cámara está siendo usada por otra aplicación');
                showCameraInUseError();
                return false;
            } else {
                throw permissionError;
            }
        }
        
        // Asignar stream a video element
        video.srcObject = mediaStream;
        logInfo('✓ Stream asignado a video element');
        
        // Esperar a que el video esté listo
        return new Promise((resolve) => {
            const timeout = setTimeout(() => {
                if (video.readyState === 0) {
                    logError('❌ TIMEOUT esperando video');
                    resolve(false);
                }
            }, 10000);
            
            video.onloadedmetadata = () => {
                clearTimeout(timeout);
                logSuccess('✓ Metadatos de video cargados');
                logInfo(`Resolución: ${video.videoWidth}x${video.videoHeight}`);
                
                video.play().then(() => {
                    logSuccess('✓ Reproducción iniciada');
                    updateCameraStatus('Cámara ACTIVA', true);
                    
                    // Verificar que realmente captura
                    setTimeout(() => {
                        const frame = captureFrame();
                        if (frame && frame.length > 100) {
                            logSuccess('✓ CAPTURA DE FRAMES FUNCIONA');
                            resolve(true);
                        } else {
                            logError('⚠️ No se pueden capturar frames válidos');
                            resolve(false);
                        }
                    }, 500);
                }).catch((playError) => {
                    logError(`❌ Error reproduciendo: ${playError.message}`);
                    resolve(false);
                });
            };
            
            video.onerror = (error) => {
                clearTimeout(timeout);
                logError(`❌ Error en video element: ${error}`);
                resolve(false);
            };
        });
        
    } catch (error) {
        logError(`❌ Error inicializando: ${error.message}`);
        updateCameraStatus('Cámara NO disponible', false);
        showCameraError(error);
        document.getElementById('no-camera').style.display = 'flex';
        return false;
    }
}

function showPermissionError() {
    showError(`
        <div class="result-item error">
            <strong>❌ PERMISO DE CÁMARA DENEGADO</strong><br>
            Habilite la cámara:<br>
            <strong>Chrome:</strong> Configuración → Privacidad → Permisos → Cámara<br>
            <strong>Firefox:</strong> Preferencias → Privacidad → Permisos → Cámara<br>
            <strong>Safari:</strong> Preferencias → Seguridad → Cámara<br>
            <strong>Edge:</strong> Configuración → Privacidad → Permisos → Cámara
        </div>
    `);
}

function showCameraNotFoundError() {
    showError(`
        <div class="result-item error">
            <strong>❌ CÁMARA NO ENCONTRADA</strong><br>
            Verifique que esté conectada correctamente.
        </div>
    `);
}

function showCameraInUseError() {
    showError(`
        <div class="result-item error">
            <strong>❌ CÁMARA EN USO</strong><br>
            Cierre otras aplicaciones que usen cámara.
        </div>
    `);
}

function showCameraError(error) {
    const errorBox = document.getElementById('video-container');
    if (errorBox) {
        errorBox.innerHTML = `
            <div class="no-camera" style="display: flex; flex-direction: column; align-items: center;">
                <i class="fas fa-exclamation-triangle" style="font-size: 3rem; margin-bottom: 10px; color: #ff6b6b;"></i>
                <p><strong>ERROR DE CÁMARA</strong></p>
                <p style="margin-top: 10px; font-size: 0.9rem;">${error.message}</p>
                <button class="btn btn-primary" style="margin-top: 15px;" onclick="location.reload();">
                    <i class="fas fa-redo"></i> Reintentar
                </button>
            </div>
        `;
    }
}


// ============================================================================
// CAPTURA DE VIDEO - MEJORADA
// ============================================================================

function captureFrame() {
    if (!video) {
        console.warn('⚠️ Video element no existe');
        return null;
    }
    
    if (!mediaStream) {
        console.warn('⚠️ MediaStream no activo');
        return null;
    }
    
    if (video.readyState !== video.HAVE_ENOUGH_DATA) {
        console.warn(`⚠️ Video readyState: ${video.readyState}`);
        return null;
    }
    
    if (video.videoWidth === 0 || video.videoHeight === 0) {
        console.warn('⚠️ Dimensiones de video: 0');
        return null;
    }
    
    try {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        
        const ctx = canvas.getContext('2d');
        if (!ctx) {
            console.error('❌ No se pudo obtener contexto 2D');
            return null;
        }
        
        // Dibujar imagen invertida (espejo)
        ctx.scale(-1, 1);
        ctx.drawImage(video, -video.videoWidth, 0);
        
        const imageData = canvas.toDataURL('image/jpeg', 0.95);
        return imageData;
    } catch (error) {
        console.error('❌ Error capturando frame:', error);
        return null;
    }
}


// ============================================================================
// RECONOCIMIENTO EN TIEMPO REAL
// ============================================================================

function startContinuousRecognition() {
    logInfo('🔄 Iniciando reconocimiento continuo...');
    
    if (recognitionInterval) {
        clearInterval(recognitionInterval);
    }
    
    recognitionInterval = setInterval(async () => {
        if (!mediaStream) {
            console.warn('⚠️ MediaStream no está activo');
            return;
        }
        
        if (isRecognizing) return;
        
        try {
            const frame = captureFrame();
            if (!frame) return;
            
            isRecognizing = true;
            updateRecognitionIndicator('detecting');
            
            const response = await fetchAPI('/recognize', {
                method: 'POST',
                body: JSON.stringify({ image: frame })
            });
            
            if (response.success) {
                if (response.match) {
                    logSuccess(`✅ RECONOCIDO: ${response.name} (${response.score.toFixed(2)}%)`);
                    updateRecognitionIndicator('matched', response.name);
                    showVideoResult(`
                        <div class="result-item success">
                            <strong>✅ PERSONA IDENTIFICADA</strong><br>
                            Nombre: <strong>${response.name}</strong><br>
                            Confianza: <strong>${response.score.toFixed(2)}%</strong>
                        </div>
                    `);
                } else {
                    updateRecognitionIndicator('not-matched');
                }
            }
        } catch (error) {
            console.error('Error en reconocimiento:', error);
        } finally {
            isRecognizing = false;
        }
    }, CONFIG.recognitionInterval);
}

function stopContinuousRecognition() {
    if (recognitionInterval) {
        clearInterval(recognitionInterval);
        recognitionInterval = null;
        logInfo('⏹️ Reconocimiento detenido');
    }
}


// ============================================================================
// FUNCIONES API
// ============================================================================

async function fetchAPI(endpoint, options = {}) {
    try {
        const url = CONFIG.apiBaseUrl + endpoint;
        console.log(`📡 API: ${url}`);
        
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }
        
        const data = await response.json();
        console.log('📡 Response:', data);
        return data;
    } catch (error) {
        console.error(`❌ Error en API ${endpoint}:`, error);
        throw error;
    }
}

async function recognizeFace() {
    if (!capturedImage) {
        logError('❌ No hay imagen para reconocer');
        return;
    }
    
    try {
        logInfo('🔍 Reconociendo rostro...');
        showVideoResult('<div class="loading"></div> Analizando...');
        
        const response = await fetchAPI('/recognize', {
            method: 'POST',
            body: JSON.stringify({ image: capturedImage })
        });
        
        if (response.success) {
            if (response.match) {
                showVideoResult(`
                    <div class="result-item success">
                        <strong>✅ RECONOCIDO</strong><br>
                        Nombre: <strong>${response.name}</strong><br>
                        Confianza: <strong>${response.score.toFixed(2)}%</strong>
                    </div>
                `);
                logSuccess(`✅ Identificado: ${response.name}`);
            } else {
                showVideoResult(`
                    <div class="result-item warning">
                        <strong>⚠️ NO RECONOCIDO</strong><br>
                        No encontrado en base de datos
                    </div>
                `);
                logInfo('⚠️ Rostro no reconocido');
            }
        } else {
            logError(`❌ ${response.error}`);
        }
    } catch (error) {
        logError(`❌ Error: ${error.message}`);
    }
}

async function registerFace() {
    const name = document.getElementById('register-name').value.trim();
    
    if (!name) {
        logError('❌ Ingrese el nombre');
        return;
    }
    
    if (!capturedImage) {
        logError('❌ Primero capture una imagen');
        return;
    }
    
    try {
        logInfo(`📝 Registrando: ${name}...`);
        const statusEl = document.getElementById('register-status');
        statusEl.innerHTML = '<div class="loading"></div> Registrando...';
        
        const response = await fetchAPI('/register', {
            method: 'POST',
            body: JSON.stringify({ 
                name: name,
                image: capturedImage 
            })
        });
        
        if (response.success) {
            statusEl.innerHTML = `
                <div class="result-item success">
                    <strong>✅ ${response.message}</strong>
                </div>
            `;
            logSuccess(`✅ Registrado: ${name}`);
            document.getElementById('register-name').value = '';
            document.getElementById('submit-register-btn').disabled = true;
            await loadFacesList();
            await loadStatistics();
            capturedImage = null;
        } else {
            logError(`❌ ${response.error}`);
        }
    } catch (error) {
        logError(`❌ Error: ${error.message}`);
    }
}

async function detectFaces() {
    try {
        const frame = captureFrame();
        if (!frame) {
            logError('❌ No se pudo capturar frame');
            return;
        }
        
        logInfo('🔍 Detectando rostros...');
        showVideoResult('<div class="loading"></div> Detectando...');
        
        const response = await fetchAPI('/detect', {
            method: 'POST',
            body: JSON.stringify({ image: frame })
        });
        
        if (response.success && response.detections && response.detections.length > 0) {
            showVideoResult(`
                <div class="result-item success">
                    <strong>✅ ${response.count || response.detections.length} ROSTRO(S) DETECTADO(S)</strong>
                </div>
            `);
            logSuccess(`✅ ${response.count || response.detections.length} rostros detectados`);
        } else {
            showVideoResult(`
                <div class="result-item warning">
                    <strong>⚠️ NO SE DETECTARON ROSTROS</strong>
                </div>
            `);
            logInfo('⚠️ No detectados');
        }
    } catch (error) {
        logError(`❌ Error: ${error.message}`);
    }
}

async function deleteFace(name) {
    if (!confirm(`¿Eliminar "${name}"?`)) return;
    
    try {
        logInfo(`🗑️ Eliminando: ${name}...`);
        const response = await fetchAPI(`/delete-face/${encodeURIComponent(name)}`, {
            method: 'DELETE'
        });
        
        if (response.success) {
            logSuccess(`✅ Eliminado: ${name}`);
            await loadFacesList();
            await loadStatistics();
        } else {
            logError(`❌ ${response.error}`);
        }
    } catch (error) {
        logError(`❌ Error: ${error.message}`);
    }
}

async function loadFacesList() {
    try {
        const response = await fetchAPI('/list-faces');
        
        if (response.success) {
            const faceList = document.getElementById('face-list');
            
            if (!response.faces || response.faces.length === 0) {
                faceList.innerHTML = '<p style="color: #778da9; text-align: center;">Sin rostros</p>';
            } else {
                faceList.innerHTML = response.faces.map(face => `
                    <div class="face-item">
                        <div class="name">👤 ${face}</div>
                        <button class="delete-btn" onclick="deleteFace('${face}')">
                            <i class="fas fa-trash"></i> Eliminar
                        </button>
                    </div>
                `).join('');
            }
            
            updateDBStatus(`${response.count || response.faces.length} rostros`, true);
        }
    } catch (error) {
        console.error('Error cargando lista:', error);
    }
}

async function loadStatistics() {
    try {
        const response = await fetchAPI('/statistics');
        
        if (response.success) {
            document.getElementById('stat-total').textContent = response.total_faces || 0;
            document.getElementById('stat-size').textContent = (response.database_size_kb || 0).toFixed(2);
        }
    } catch (error) {
        console.error('Error cargando estadísticas:', error);
    }
}

async function updateSystemStatus() {
    try {
        const response = await fetchAPI('/status');
        if (response.status === 'online') {
            updateStatusText('Sistema listo');
        }
    } catch (error) {
        console.warn('Error actualizando estado:', error);
    }
}


// ============================================================================
// UI UPDATES
// ============================================================================

function updateCameraStatus(text, success) {
    const element = document.getElementById('camera-status');
    if (element) {
        element.textContent = text;
        element.style.color = success ? 'var(--success)' : 'var(--danger)';
    }
}

function updateRecognitionIndicator(state, name = null) {
    const indicator = document.getElementById('recognition-indicator');
    if (!indicator) return;
    
    indicator.className = `recognition-indicator ${state}`;
    
    switch(state) {
        case 'detecting':
            indicator.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analizando...';
            break;
        case 'matched':
            indicator.innerHTML = `<i class="fas fa-check-circle"></i> ✅ ${name}`;
            setTimeout(() => {
                if (indicator.className.includes('matched')) {
                    indicator.className = 'recognition-indicator';
                    indicator.innerHTML = 'Listo para reconocer';
                }
            }, 3000);
            break;
        case 'not-matched':
            indicator.innerHTML = '<i class="fas fa-times-circle"></i> Sin coincidencia';
            setTimeout(() => {
                if (indicator.className.includes('not-matched')) {
                    indicator.className = 'recognition-indicator';
                    indicator.innerHTML = 'Listo para reconocer';
                }
            }, 2000);
            break;
        default:
            indicator.innerHTML = 'Listo para reconocer';
    }
}

function showVideoResult(html) {
    const el = document.getElementById('video-results');
    if (el) el.innerHTML = html;
}

function showRegisterStatus(html) {
    const el = document.getElementById('register-status');
    if (el) el.innerHTML = html;
}

function showError(message) {
    console.error('❌', message);
    const html = `
        <div class="result-item error">
            <strong><i class="fas fa-exclamation-circle"></i> ERROR</strong><br>
            ${message}
        </div>
    `;
    showVideoResult(html);
}

function showSuccess(message) {
    console.log('✅', message);
    const html = `
        <div class="result-item success">
            <strong><i class="fas fa-check-circle"></i> ÉXITO</strong><br>
            ${message}
        </div>
    `;
    showVideoResult(html);
}

function updateDBStatus(text, status) {
    const el = document.getElementById('db-status');
    if (el) {
        el.textContent = text;
        el.style.color = status ? 'var(--success)' : 'var(--warning)';
    }
}


// ============================================================================
// EVENT LISTENERS
// ============================================================================

function setupEventListeners() {
    // Botón capturar
    const captureBtn = document.getElementById('capture-btn');
    if (captureBtn) {
        captureBtn.addEventListener('click', () => {
            logInfo('📸 Capturando imagen...');
            const frame = captureFrame();
            if (frame && frame.length > 100) {
                capturedImage = frame;
                showVideoResult(`
                    <div class="result-item success">
                        <strong>✅ Imagen Capturada</strong><br>
                        Presione "Reconocer" para identificar
                    </div>
                `);
                logSuccess('✓ Imagen capturada correctamente');
            } else {
                logError('❌ No se pudo capturar imagen válida');
            }
        });
    }
    
    // Botón reconocer
    const recognizeBtn = document.getElementById('recognize-btn');
    if (recognizeBtn) {
        recognizeBtn.addEventListener('click', async () => {
            if (!capturedImage) {
                logError('❌ Primero capture una imagen');
                return;
            }
            await recognizeFace();
        });
    }
    
    // Botón detectar
    const detectBtn = document.getElementById('detect-btn');
    if (detectBtn) {
        detectBtn.addEventListener('click', async () => {
            await detectFaces();
        });
    }
    
    // Capturar para registro
    const captureRegisterBtn = document.getElementById('capture-register-btn');
    if (captureRegisterBtn) {
        captureRegisterBtn.addEventListener('click', async () => {
            logInfo('📸 Capturando para registro...');
            const frame = captureFrame();
            if (frame && frame.length > 100) {
                capturedImage = frame;
                document.getElementById('submit-register-btn').disabled = false;
                const statusEl = document.getElementById('register-status');
                statusEl.innerHTML = `
                    <div class="result-item success">
                        <strong>✅ Imagen Capturada</strong><br>
                        Presione "Guardar Rostro" para registrar
                    </div>
                `;
                logSuccess('✓ Imagen capturada para registro');
            } else {
                logError('❌ No se pudo capturar imagen');
            }
        });
    }
    
    // Registrar rostro
    const submitRegisterBtn = document.getElementById('submit-register-btn');
    if (submitRegisterBtn) {
        submitRegisterBtn.addEventListener('click', async () => {
            await registerFace();
        });
    }
    
    // Tabs
    const tabs = document.querySelectorAll('.tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const tabName = tab.getAttribute('data-tab');
            switchTab(tabName);
        });
    });
    
    logSuccess('✅ Event listeners configurados');
}

function switchTab(tabName) {
    // Actualizar tabs activos
    document.querySelectorAll('.tab').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
    
    // Actualizar contenido
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(`${tabName}-tab`).classList.add('active');
}


// ============================================================================
// CLEANUP
// ============================================================================

window.addEventListener('beforeunload', () => {
    stopContinuousRecognition();
    if (mediaStream) {
        mediaStream.getTracks().forEach(track => {
            track.stop();
            console.log('📹 Track detenido');
        });
    }
});

window.addEventListener('beforeunload', () => {
    if (recognitionInterval) {
        clearInterval(recognitionInterval);
    }
    if (video && video.srcObject) {
        video.srcObject.getTracks().forEach(track => track.stop());
    }
});
