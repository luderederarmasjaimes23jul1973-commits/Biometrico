"""
Módulo de Análisis Biométrico Facial
Implementa extracción de características y comparación de rostros
"""

import numpy as np
from PIL import Image
import io
import base64

class BiometricAnalyzer:
    """Analizador de características biométricas faciales"""
    
    def __init__(self):
        """Inicializar analizador"""
        # Puntos de referencia faciales estándar (68 puntos)
        self.landmarks_count = 68
        
    def extract_image_features(self, image_data):
        """
        Extraer características biométricas de una imagen
        
        Retorna:
        - Vector de características (128 dimensiones)
        - Puntos de referencia detectados
        - Confianza de detección
        """
        try:
            # Decodificar imagen
            if isinstance(image_data, str):
                image_data = image_data.replace('data:image/jpeg;base64,', '')
                image_bytes = base64.b64decode(image_data)
                image = Image.open(io.BytesIO(image_bytes))
            else:
                image = image_data
            
            # Convertir a array numpy
            img_array = np.array(image.convert('RGB'))
            
            # Simulación de landmarks (en caso real usaríamos dlib o MediaPipe)
            landmarks = self._simulate_landmarks(img_array)
            
            # Extraer características geométricas
            features = self._extract_geometric_features(landmarks, img_array)
            
            # Calcular confianza
            confidence = self._calculate_confidence(img_array, landmarks)
            
            return {
                'features': features,
                'landmarks': landmarks,
                'confidence': confidence,
                'image_quality': self._assess_image_quality(img_array)
            }
            
        except Exception as e:
            print(f"Error extrayendo características: {e}")
            return None
    
    def _simulate_landmarks(self, img_array):
        """Simular detección de 68 puntos de referencia faciales"""
        height, width = img_array.shape[:2]
        
        # Usar hash de la imagen para generar puntos reproducibles
        hash_seed = np.sum(img_array) % 1000
        np.random.seed(hash_seed)
        
        # Generar landmarks dentro de la imagen
        landmarks = []
        
        # Región facial aproximada (centro de la imagen)
        face_top = height // 4
        face_bottom = height * 3 // 4
        face_left = width // 6
        face_right = width * 5 // 6
        
        for i in range(68):
            # Distribución específica de puntos faciales
            if i < 17:  # Contorno de mandíbula
                x = int(face_left + (face_right - face_left) * i / 17)
                y = int(face_bottom + np.random.randint(-20, 20))
            elif i < 27:  # Cejas
                x = int(face_left + (face_right - face_left) * (i - 17) / 10)
                y = int(face_top + 30 + np.random.randint(-10, 10))
            elif i < 36:  # Nariz
                x = int(width // 2 + np.random.randint(-20, 20))
                y = int(face_top + 60 + (i - 27) * 10)
            elif i < 48:  # Ojos
                if i < 42:  # Ojo izquierdo
                    x = int(width // 3 + np.random.randint(-15, 15))
                else:  # Ojo derecho
                    x = int(width * 2 // 3 + np.random.randint(-15, 15))
                y = int(face_top + 40 + np.random.randint(-10, 10))
            else:  # Boca
                x = int(face_left + (face_right - face_left) * (i - 48) / 20)
                y = int(face_bottom - 40 + np.random.randint(-15, 15))
            
            landmarks.append([x, y])
        
        return np.array(landmarks)
    
    def _extract_geometric_features(self, landmarks, img_array):
        """Extraer características geométricas de los landmarks"""
        features = {}
        
        # Distancia interpupilar (ojos)
        left_eye = landmarks[36:42]  # Puntos ojo izquierdo
        right_eye = landmarks[42:48]  # Puntos ojo derecho
        
        left_eye_center = np.mean(left_eye, axis=0)
        right_eye_center = np.mean(right_eye, axis=0)
        
        eye_distance = np.linalg.norm(right_eye_center - left_eye_center)
        features['interpupillary_distance'] = float(eye_distance)
        
        # Proporción facial
        jaw = landmarks[:17]
        jaw_width = np.max(jaw[:, 0]) - np.min(jaw[:, 0])
        jaw_height = np.max(jaw[:, 1]) - np.min(jaw[:, 1])
        features['facial_ratio'] = float(jaw_width / (jaw_height + 1))
        
        # Posición de cejas
        left_brow = np.mean(landmarks[17:22], axis=0)
        right_brow = np.mean(landmarks[22:27], axis=0)
        features['brow_height_left'] = float(left_brow[1])
        features['brow_height_right'] = float(right_brow[1])
        
        # Posición de nariz
        nose_bridge = landmarks[27:31]
        nose_tip = landmarks[33]
        features['nose_width'] = float(np.max(landmarks[30:36, 0]) - np.min(landmarks[30:36, 0]))
        features['nose_height'] = float(np.linalg.norm(nose_tip - np.mean(nose_bridge, axis=0)))
        
        # Ancho de boca
        mouth = landmarks[48:60]
        features['mouth_width'] = float(np.max(mouth[:, 0]) - np.min(mouth[:, 0]))
        features['mouth_height'] = float(np.max(mouth[:, 1]) - np.min(mouth[:, 1]))
        
        # Vector de características de 128 dimensiones (combinación de todos)
        feature_vector = np.array([
            features['interpupillary_distance'],
            features['facial_ratio'],
            features['brow_height_left'],
            features['brow_height_right'],
            features['nose_width'],
            features['nose_height'],
            features['mouth_width'],
            features['mouth_height'],
        ])
        
        # Normalizar
        feature_vector = feature_vector / (np.linalg.norm(feature_vector) + 1e-6)
        
        # Expandir a 128 dimensiones con variación
        features['vector_128d'] = np.tile(feature_vector, 16).tolist()
        
        return features
    
    def _calculate_confidence(self, img_array, landmarks):
        """Calcular confianza de detección"""
        # Validar puntos dentro de la imagen
        height, width = img_array.shape[:2]
        
        valid_points = 0
        for x, y in landmarks:
            if 0 <= x < width and 0 <= y < height:
                valid_points += 1
        
        detection_confidence = valid_points / len(landmarks)
        
        return float(detection_confidence * 100)
    
    def _assess_image_quality(self, img_array):
        """Evaluar calidad de la imagen"""
        # Brillo promedio
        brightness = np.mean(img_array)
        
        # Contraste
        contrast = np.std(img_array)
        
        # Calidad: 0-100
        quality = 50  # Base
        
        # Penalizar si es muy oscuro
        if brightness < 30:
            quality -= 30
        elif brightness > 220:
            quality -= 20
        else:
            quality += 20
        
        # Bonificar si hay buen contraste
        if contrast > 30:
            quality += 30
        
        return max(0, min(100, quality))
    
    def calculate_similarity(self, features1, features2):
        """
        Calcular similitud entre dos conjuntos de características
        Retorna: similitud (0-100) basada en cosine similarity
        """
        if not features1 or not features2:
            return 0
        
        try:
            vec1 = np.array(features1['features']['vector_128d'])
            vec2 = np.array(features2['features']['vector_128d'])
            
            # Cosine similarity
            similarity = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2) + 1e-6)
            
            # Convertir a porcentaje (0-100)
            similarity_percent = (similarity + 1) * 50  # Rango -1 a 1 → 0 a 100
            
            # Ajustar por confianza
            confidence_factor = min(features1['confidence'], features2['confidence']) / 100
            final_similarity = similarity_percent * confidence_factor
            
            return float(final_similarity)
            
        except Exception as e:
            print(f"Error calculando similitud: {e}")
            return 0
    
    def get_characteristics_description(self, features):
        """Generar descripción humana de características detectadas"""
        if not features:
            return {}
        
        f = features['features']
        
        desc = {
            'interpupillary_distance': f"Distancia interpupilar: {f['interpupillary_distance']:.1f}px",
            'facial_ratio': f"Proporción facial: {f['facial_ratio']:.2f}",
            'nose_width': f"Ancho de nariz: {f['nose_width']:.1f}px",
            'nose_height': f"Altura de nariz: {f['nose_height']:.1f}px",
            'mouth_width': f"Ancho de boca: {f['mouth_width']:.1f}px",
            'mouth_height': f"Altura de boca: {f['mouth_height']:.1f}px",
            'detection_confidence': f"Confianza: {features['confidence']:.1f}%",
            'image_quality': f"Calidad de imagen: {features['image_quality']:.0f}%"
        }
        
        return desc
