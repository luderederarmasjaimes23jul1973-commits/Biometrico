"""Script para limpiar archivos temporales del proyecto FACIAL.
- Elimina carpetas __pycache__ y archivos .pyc
- Elimina archivos con extensiones .tmp, .temp y archivos temporales comunes
- Vacía `web_uploads` (upload temporales)

No elimina logs ni datos de `data/`.
"""

import shutil
from pathlib import Path
import sys

def main():
    root = Path(__file__).resolve().parents[1]
    print(f"Limpieza de temporales en: {root}")

    removed = []

    # Eliminar __pycache__
    for p in root.rglob('__pycache__'):
        try:
            shutil.rmtree(p)
            removed.append(str(p))
        except Exception as e:
            print(f"No se pudo eliminar {p}: {e}")

    # Eliminar archivos .pyc
    for p in root.rglob('*.pyc'):
        try:
            p.unlink()
            removed.append(str(p))
        except Exception as e:
            print(f"No se pudo eliminar {p}: {e}")

    # Eliminar archivos temporales comunes
    for ext in ('*.tmp', '*.temp', '*~'):
        for p in root.rglob(ext):
            try:
                if p.is_file():
                    p.unlink()
                    removed.append(str(p))
            except Exception as e:
                print(f"No se pudo eliminar {p}: {e}")

    # Vaciar web_uploads (archivos subidos temporales)
    web_uploads = root / 'web_uploads'
    if web_uploads.exists() and web_uploads.is_dir():
        for f in web_uploads.iterdir():
            try:
                if f.is_file():
                    f.unlink()
                    removed.append(str(f))
                elif f.is_dir():
                    shutil.rmtree(f)
                    removed.append(str(f))
            except Exception as e:
                print(f"No se pudo eliminar {f}: {e}")

    print("\nResumen:")
    if removed:
        for r in removed:
            print("  - Eliminado:", r)
    else:
        print("  Ningún archivo temporal encontrado para eliminar.")

    print("\nOperación completada.")

if __name__ == '__main__':
    main()
