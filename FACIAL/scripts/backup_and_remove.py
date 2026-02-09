"""Respalda y mueve archivos no deseados a FACIAL/removed/<timestamp>
Lista de archivos a mover está definida en FILES_TO_REMOVE.
Genera removed_files.log con información de la operación.
"""

from pathlib import Path
import shutil
import json
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
TIMESTAMP = datetime.now().strftime('%Y%m%d_%H%M%S')
REMOVED_DIR = ROOT / 'removed' / TIMESTAMP
REMOVED_DIR.mkdir(parents=True, exist_ok=True)

FILES_TO_REMOVE = [
    'ACTIVAR_CAMARA.txt',
    'SOLUCION_CAMARA_WEB.txt',
    'VERIFICAR_CAMARA.txt',
    'CAMBIOS_REALIZADOS.txt',
    'PROYECTO_COMPLETO.txt',
    'WEB_SERVER_BUILD_SUMMARY.txt',
    'WEB_SERVER_QUICK_START.md',
    'BUILD_SUMMARY.txt',
    'EXAMPLES.py',
    'test_modules.py',
    'test_sdk.py',
    'interactive_demo.py'
]

moved = []
missing = []
errors = []

for rel in FILES_TO_REMOVE:
    src = ROOT / rel
    if not src.exists():
        missing.append(str(src))
        continue

    dest = REMOVED_DIR / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        shutil.move(str(src), str(dest))
        moved.append({'from': str(src), 'to': str(dest)})
        print(f"Movido: {src} -> {dest}")
    except Exception as e:
        errors.append({'file': str(src), 'error': str(e)})
        print(f"Error moviendo {src}: {e}")

log = {
    'timestamp': TIMESTAMP,
    'moved': moved,
    'missing': missing,
    'errors': errors
}

log_file = REMOVED_DIR / 'removed_files.log'
with open(log_file, 'w', encoding='utf-8') as f:
    json.dump(log, f, indent=2, ensure_ascii=False)

print('\nResumen:')
print(f"  Movidos: {len(moved)}")
print(f"  Faltantes: {len(missing)}")
print(f"  Errores: {len(errors)}")
print(f"Log guardado: {log_file}")
