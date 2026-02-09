"""
DERMALOG Face Recognition - Setup and Installation Script
Script para instalar dependencias y configurar la aplicación
"""

import subprocess
import sys
import os
from pathlib import Path


def print_section(title):
    """Imprime un título de sección"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def check_python_version():
    """Verifica la versión de Python"""
    print_section("Verificando versión de Python")
    
    version = sys.version_info
    print(f"Versión instalada: Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Se requiere Python 3.8 o superior")
        return False
    
    print("✅ Versión de Python válida")
    return True


def check_dermalog_sdk():
    """Verifica la instalación del SDK de Dermalog"""
    print_section("Verificando instalación de Dermalog SDK")
    
    sdk_path = Path(r"C:\Program Files\DERMALOG\Dermalog Face SDK 6.11.0")
    component_path = Path(r"C:\Program Files\Dermalog\ComponentSystem")
    
    if not sdk_path.exists():
        print(f"❌ SDK no encontrado en: {sdk_path}")
        return False
    
    print(f"✅ SDK encontrado: {sdk_path}")
    
    if not component_path.exists():
        print(f"⚠️  ComponentSystem no encontrado en: {component_path}")
        print("   Asegúrese de tener ComponentSystem instalado")
        return True
    
    print(f"✅ ComponentSystem encontrado: {component_path}")
    return True


def install_dependencies():
    """Instala las dependencias Python necesarias"""
    print_section("Instalando dependencias Python")
    
    dependencies = ['Pillow']
    
    for package in dependencies:
        print(f"\nInstalando {package}...")
        try:
            subprocess.check_call(
                [sys.executable, '-m', 'pip', 'install', package],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print(f"✅ {package} instalado correctamente")
        except subprocess.CalledProcessError:
            print(f"❌ Error instalando {package}")
            return False
    
    return True


def verify_dependencies():
    """Verifica que las dependencias estén instaladas"""
    print_section("Verificando dependencias")
    
    try:
        import PIL
        print("✅ Pillow instalado")
    except ImportError:
        print("❌ Pillow no está instalado")
        return False
    
    return True


def create_directories():
    """Crea los directorios necesarios"""
    print_section("Creando estructura de directorios")
    
    app_dir = Path(__file__).parent
    
    directories = [
        app_dir / "data",
        app_dir / "data" / "faces",
        app_dir / "data" / "templates",
        app_dir / "data" / "backups",
        app_dir / "logs",
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"✅ Directorio creado: {directory}")
    
    return True


def run_tests():
    """Ejecuta las pruebas unitarias"""
    print_section("Ejecutando pruebas unitarias")
    
    try:
        subprocess.check_call([sys.executable, 'test_modules.py'])
        print("✅ Pruebas completadas")
        return True
    except subprocess.CalledProcessError:
        print("❌ Algunas pruebas fallaron")
        return False
    except Exception as e:
        print(f"⚠️  No se pudieron ejecutar las pruebas: {e}")
        return True  # No es un error crítico


def test_sdk_initialization():
    """Prueba la inicialización del SDK"""
    print_section("Probando inicialización del SDK")
    
    try:
        from sdk_wrapper import FaceSDK, DermalogSDKError
        
        print("Inicializando FaceSDK...")
        sdk = FaceSDK()
        sdk.initialize()
        
        versions = sdk.get_versions()
        print("✅ SDK inicializado correctamente")
        
        print("\nVersiones del SDK:")
        for component, version in versions.items():
            print(f"  {component}: {version}")
        
        sdk.uninitialize()
        return True
        
    except DermalogSDKError as e:
        print(f"❌ Error del SDK: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Función principal"""
    
    print("\n" + "=" * 60)
    print("  DERMALOG Face Recognition - Installation Setup")
    print("=" * 60)
    print("\nEste script configurará el entorno para la aplicación\n")
    
    steps = [
        ("Python", check_python_version),
        ("SDK de Dermalog", check_dermalog_sdk),
        ("Dependencias", install_dependencies),
        ("Verificación", verify_dependencies),
        ("Directorios", create_directories),
    ]
    
    failed_steps = []
    
    for name, step_func in steps:
        try:
            if not step_func():
                failed_steps.append(name)
        except Exception as e:
            print(f"❌ Error en {name}: {e}")
            failed_steps.append(name)
    
    # Prueba del SDK
    try:
        if not test_sdk_initialization():
            failed_steps.append("Inicialización del SDK")
    except Exception as e:
        print(f"⚠️  No se pudo probar el SDK: {e}")
    
    # Ejecutar pruebas unitarias
    try:
        run_tests()
    except Exception as e:
        print(f"⚠️  Error ejecutando pruebas: {e}")
    
    # Resumen final
    print_section("Resumen de Instalación")
    
    if not failed_steps:
        print("\n✅ ¡Instalación completada exitosamente!")
        print("\nPuede ahora ejecutar la aplicación:")
        print("  - CLI: python application.py --help")
        print("  - Interactivo: python interactive_demo.py")
        print("  - Tests: python test_modules.py")
        return 0
    else:
        print(f"\n❌ Fallos detectados en:")
        for step in failed_steps:
            print(f"  - {step}")
        print("\nPor favor, corrija los errores y vuelva a ejecutar este script")
        return 1


if __name__ == '__main__':
    exit_code = main()
    print("\n" + "=" * 60 + "\n")
    sys.exit(exit_code)
