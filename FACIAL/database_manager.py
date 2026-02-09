"""
DERMALOG Face Recognition - Database Manager Module
Gestión de base de datos de rostros registrados
"""

import json
import logging
from pathlib import Path
from datetime import datetime
import base64
from config import DATABASE_CONFIG

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Gestiona la base de datos de rostros registrados"""
    
    def __init__(self):
        self.db_path = DATABASE_CONFIG["database_file"]
        self.backup_dir = DATABASE_CONFIG["backup_dir"]
        self.backup_enabled = DATABASE_CONFIG["backup_enabled"]
        
        if self.backup_enabled:
            self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        self._load_database()
    
    def _load_database(self):
        """Carga la base de datos desde archivo"""
        if self.db_path.exists():
            try:
                with open(self.db_path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                logger.info(f"Base de datos cargada: {len(self.data)} rostros registrados")
            except Exception as e:
                logger.error(f"Error cargando base de datos: {e}")
                self.data = {}
        else:
            self.data = {}
            self._save_database()
    
    def _save_database(self):
        """Guarda la base de datos en archivo"""
        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2)
            logger.info(f"Base de datos guardada: {len(self.data)} rostros")
        except Exception as e:
            logger.error(f"Error guardando base de datos: {e}")
    
    def create_backup(self):
        """Crea una copia de seguridad de la base de datos"""
        if not self.backup_enabled:
            return
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = self.backup_dir / f"faces_backup_{timestamp}.json"
            
            with open(self.db_path, 'r', encoding='utf-8') as source:
                backup_data = json.load(source)
            
            with open(backup_file, 'w', encoding='utf-8') as target:
                json.dump(backup_data, target, indent=2)
            
            logger.info(f"Copia de seguridad creada: {backup_file}")
            return str(backup_file)
        except Exception as e:
            logger.error(f"Error creando copia de seguridad: {e}")
            return None
    
    def register_face(self, name: str, template: bytes, metadata: dict = None) -> bool:
        """
        Registra un nuevo rostro en la base de datos
        
        Args:
            name: Nombre de la persona
            template: Plantilla de rostro (bytes)
            metadata: Información adicional del rostro
            
        Returns:
            True si se registró exitosamente
        """
        try:
            # Crear copia de seguridad antes de cambios
            if self.backup_enabled:
                self.create_backup()
            
            # Codificar plantilla en base64
            template_b64 = base64.b64encode(template).decode('utf-8')
            
            # Crear entrada
            entry = {
                "name": name,
                "template": template_b64,
                "registered_date": datetime.now().isoformat(),
                "template_size": len(template),
            }
            
            # Agregar metadata si existe
            if metadata:
                entry.update(metadata)
            
            self.data[name] = entry
            self._save_database()
            logger.info(f"Rostro registrado: {name}")
            return True
        except Exception as e:
            logger.error(f"Error registrando rostro: {e}")
            return False
    
    def get_face(self, name: str) -> dict:
        """
        Obtiene información de un rostro registrado
        
        Args:
            name: Nombre de la persona
            
        Returns:
            Diccionario con información del rostro
        """
        if name in self.data:
            return self.data[name]
        return None
    
    def get_template(self, name: str) -> bytes:
        """
        Obtiene la plantilla de rostro decodificada
        
        Args:
            name: Nombre de la persona
            
        Returns:
            Template en bytes, o None si no existe
        """
        face = self.get_face(name)
        if face and "template" in face:
            try:
                return base64.b64decode(face["template"])
            except Exception as e:
                logger.error(f"Error decodificando plantilla: {e}")
        return None
    
    def delete_face(self, name: str) -> bool:
        """
        Elimina un rostro de la base de datos
        
        Args:
            name: Nombre de la persona
            
        Returns:
            True si se eliminó exitosamente
        """
        try:
            # Crear copia de seguridad antes de eliminación
            if self.backup_enabled:
                self.create_backup()
            
            if name in self.data:
                del self.data[name]
                self._save_database()
                logger.info(f"Rostro eliminado: {name}")
                return True
            else:
                logger.warning(f"Rostro no encontrado: {name}")
                return False
        except Exception as e:
            logger.error(f"Error eliminando rostro: {e}")
            return False
    
    def update_face_metadata(self, name: str, metadata: dict) -> bool:
        """
        Actualiza metadatos de un rostro
        
        Args:
            name: Nombre de la persona
            metadata: Diccionario con nuevos metadatos
            
        Returns:
            True si se actualizó exitosamente
        """
        try:
            if name in self.data:
                self.data[name].update(metadata)
                self._save_database()
                logger.info(f"Metadatos actualizados: {name}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error actualizando metadatos: {e}")
            return False
    
    def list_all_faces(self) -> list:
        """
        Obtiene lista de todos los rostros registrados
        
        Returns:
            Lista de nombres de personas registradas
        """
        return list(self.data.keys())
    
    def get_statistics(self) -> dict:
        """
        Obtiene estadísticas de la base de datos
        
        Returns:
            Diccionario con estadísticas
        """
        total_faces = len(self.data)
        
        return {
            "total_faces": total_faces,
            "database_file": str(self.db_path),
            "database_size_kb": self.db_path.stat().st_size / 1024 if self.db_path.exists() else 0,
            "last_modified": datetime.fromtimestamp(
                self.db_path.stat().st_mtime
            ).isoformat() if self.db_path.exists() else None,
        }
    
    def search_faces(self, query: str) -> list:
        """
        Busca rostros por nombre (búsqueda parcial)
        
        Args:
            query: Término de búsqueda
            
        Returns:
            Lista de nombres que coinciden
        """
        query_lower = query.lower()
        return [name for name in self.data.keys() if query_lower in name.lower()]
