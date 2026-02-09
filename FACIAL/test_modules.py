"""
DERMALOG Face Recognition - Unit Tests
Pruebas unitarias para los módulos de la aplicación
"""

import unittest
import os
import sys
import tempfile
import json
from pathlib import Path
from PIL import Image

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(__file__))

from image_processor import ImageProcessor
from database_manager import DatabaseManager
from config import IMAGE_CONFIG, DATABASE_CONFIG


class TestImageProcessor(unittest.TestCase):
    """Pruebas para el procesador de imágenes"""
    
    @classmethod
    def setUpClass(cls):
        """Configura el entorno de pruebas"""
        cls.processor = ImageProcessor()
        cls.temp_dir = tempfile.mkdtemp()
    
    def create_test_image(self, width=500, height=500, format='JPEG'):
        """Crea una imagen de prueba"""
        img = Image.new('RGB', (width, height), color='red')
        temp_file = os.path.join(self.temp_dir, f'test_image_{width}x{height}.jpg')
        img.save(temp_file, format)
        return temp_file
    
    def test_validate_image_file_valid(self):
        """Prueba validación de imagen válida"""
        image_path = self.create_test_image()
        self.assertTrue(self.processor.validate_image_file(image_path))
    
    def test_validate_image_file_nonexistent(self):
        """Prueba validación de archivo inexistente"""
        self.assertFalse(self.processor.validate_image_file('/nonexistent/file.jpg'))
    
    def test_validate_image_resolution_valid(self):
        """Prueba validación de resolución válida"""
        image_path = self.create_test_image(width=1920, height=1080)
        self.assertTrue(self.processor.validate_image_resolution(image_path))
    
    def test_validate_image_resolution_low(self):
        """Prueba validación de resolución baja"""
        image_path = self.create_test_image(width=100, height=100)
        self.assertFalse(self.processor.validate_image_resolution(image_path))
    
    def test_get_image_info(self):
        """Prueba obtención de información de imagen"""
        image_path = self.create_test_image(width=640, height=480)
        info = self.processor.get_image_info(image_path)
        
        self.assertIn('resolution', info)
        self.assertIn('format', info)
        self.assertEqual(info['resolution'], '640x480')
    
    def test_convert_to_rgb(self):
        """Prueba conversión a RGB"""
        image_path = self.create_test_image()
        result = self.processor.convert_to_rgb(image_path)
        
        self.assertIsNotNone(result)
        img = Image.open(result)
        self.assertEqual(img.mode, 'RGB')
    
    @classmethod
    def tearDownClass(cls):
        """Limpia los recursos de pruebas"""
        import shutil
        if os.path.exists(cls.temp_dir):
            shutil.rmtree(cls.temp_dir)


class TestDatabaseManager(unittest.TestCase):
    """Pruebas para el gestor de base de datos"""
    
    @classmethod
    def setUpClass(cls):
        """Configura el entorno de pruebas"""
        cls.temp_dir = tempfile.mkdtemp()
        
        # Cambiar la ruta de la base de datos para pruebas
        original_db_path = DATABASE_CONFIG["database_file"]
        DATABASE_CONFIG["database_file"] = Path(cls.temp_dir) / "test_db.json"
        
        cls.original_db_path = original_db_path
        cls.manager = DatabaseManager()
    
    def test_register_face(self):
        """Prueba registro de rostro"""
        template = b"test_template_data_12345"
        result = self.manager.register_face("TestPerson", template)
        
        self.assertTrue(result)
        self.assertIn("TestPerson", self.manager.list_all_faces())
    
    def test_get_face(self):
        """Prueba obtención de rostro"""
        template = b"test_template_data_67890"
        self.manager.register_face("TestPerson2", template)
        
        face = self.manager.get_face("TestPerson2")
        self.assertIsNotNone(face)
        self.assertEqual(face["name"], "TestPerson2")
    
    def test_get_template(self):
        """Prueba obtención de plantilla"""
        template = b"original_template_data"
        self.manager.register_face("TestPerson3", template)
        
        retrieved_template = self.manager.get_template("TestPerson3")
        self.assertEqual(retrieved_template, template)
    
    def test_delete_face(self):
        """Prueba eliminación de rostro"""
        template = b"test_template_to_delete"
        self.manager.register_face("TestToDelete", template)
        
        self.assertIn("TestToDelete", self.manager.list_all_faces())
        
        result = self.manager.delete_face("TestToDelete")
        self.assertTrue(result)
        
        self.assertNotIn("TestToDelete", self.manager.list_all_faces())
    
    def test_list_all_faces(self):
        """Prueba listado de rostros"""
        faces = self.manager.list_all_faces()
        
        self.assertIsInstance(faces, list)
        self.assertGreaterEqual(len(faces), 0)
    
    def test_get_statistics(self):
        """Prueba obtención de estadísticas"""
        stats = self.manager.get_statistics()
        
        self.assertIn('total_faces', stats)
        self.assertIn('database_file', stats)
        self.assertGreaterEqual(stats['total_faces'], 0)
    
    def test_search_faces(self):
        """Prueba búsqueda de rostros"""
        self.manager.register_face("Juan Pérez", b"template_juan")
        self.manager.register_face("Maria García", b"template_maria")
        
        results = self.manager.search_faces("juan")
        self.assertIn("Juan Pérez", results)
        self.assertNotIn("Maria García", results)
    
    def test_update_metadata(self):
        """Prueba actualización de metadatos"""
        template = b"template_with_metadata"
        self.manager.register_face("TestMetadata", template)
        
        metadata = {"notes": "Persona de prueba", "age": 30}
        result = self.manager.update_face_metadata("TestMetadata", metadata)
        
        self.assertTrue(result)
        
        face = self.manager.get_face("TestMetadata")
        self.assertEqual(face.get("notes"), "Persona de prueba")
        self.assertEqual(face.get("age"), 30)
    
    @classmethod
    def tearDownClass(cls):
        """Limpia los recursos de pruebas"""
        import shutil
        DATABASE_CONFIG["database_file"] = cls.original_db_path
        
        if os.path.exists(cls.temp_dir):
            shutil.rmtree(cls.temp_dir)


class TestConfiguration(unittest.TestCase):
    """Pruebas para la configuración"""
    
    def test_face_recognition_config(self):
        """Prueba configuración de reconocimiento"""
        from config import FACE_RECOGNITION_CONFIG
        
        self.assertIn('matching_threshold', FACE_RECOGNITION_CONFIG)
        self.assertGreater(FACE_RECOGNITION_CONFIG['matching_threshold'], 0)
        self.assertLess(FACE_RECOGNITION_CONFIG['matching_threshold'], 100)
    
    def test_image_config(self):
        """Prueba configuración de imágenes"""
        from config import IMAGE_CONFIG
        
        self.assertIn('supported_formats', IMAGE_CONFIG)
        self.assertIsInstance(IMAGE_CONFIG['supported_formats'], list)
        self.assertGreater(len(IMAGE_CONFIG['supported_formats']), 0)
    
    def test_directories_exist(self):
        """Prueba que los directorios de configuración existen"""
        from config import DATA_DIR, LOGS_DIR
        
        self.assertTrue(DATA_DIR.exists())
        self.assertTrue(LOGS_DIR.exists())


def run_tests():
    """Ejecuta todas las pruebas"""
    print("=" * 60)
    print("  DERMALOG Face Recognition - Test Suite")
    print("=" * 60)
    print()
    
    # Crear suite de pruebas
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Agregar pruebas
    suite.addTests(loader.loadTestsFromTestCase(TestConfiguration))
    suite.addTests(loader.loadTestsFromTestCase(TestImageProcessor))
    suite.addTests(loader.loadTestsFromTestCase(TestDatabaseManager))
    
    # Ejecutar pruebas
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Resumen
    print("\n" + "=" * 60)
    print(f"Pruebas ejecutadas: {result.testsRun}")
    print(f"Exitosas: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Fallos: {len(result.failures)}")
    print(f"Errores: {len(result.errors)}")
    print("=" * 60)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
