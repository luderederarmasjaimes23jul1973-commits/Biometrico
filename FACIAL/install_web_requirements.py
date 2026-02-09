"""
DERMALOG Face Recognition - Web Server Requirements
Instala las dependencias necesarias para el servidor web
"""

import subprocess
import sys


def install_packages():
    """Instala los paquetes necesarios"""
    
    packages = [
        'Flask',
        'flask-cors',
        'Pillow'
    ]
    
    print("\n" + "=" * 60)
    print("  Instalando dependencias para servidor web")
    print("=" * 60 + "\n")
    
    failed = []
    
    for package in packages:
        print(f"Instalando {package}...")
        try:
            subprocess.check_call(
                [sys.executable, '-m', 'pip', 'install', package],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print(f"  ✅ {package} instalado")
        except subprocess.CalledProcessError:
            print(f"  ❌ Error instalando {package}")
            failed.append(package)
    
    if failed:
        print(f"\n⚠️  Fallos en: {', '.join(failed)}")
        print("Intente instalar manualmente:")
        print(f"  pip install {' '.join(failed)}")
        return False
    else:
        print("\n✅ Todas las dependencias instaladas correctamente")
        return True


if __name__ == '__main__':
    success = install_packages()
    sys.exit(0 if success else 1)
