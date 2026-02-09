"""Mueve `main.py` al respaldo `removed/20260208_224042` y actualiza removed_files.log"""
from pathlib import Path
import shutil
import json

ROOT = Path(__file__).resolve().parents[1]
REMOVED_DIR = ROOT / 'removed' / '20260208_224042'
SRC = ROOT / 'main.py'

if not SRC.exists():
    print('main.py no existe, nada que mover.')
else:
    DEST = REMOVED_DIR / 'main.py'
    DEST.parent.mkdir(parents=True, exist_ok=True)
    try:
        shutil.move(str(SRC), str(DEST))
        print(f'Movido: {SRC} -> {DEST}')

        log_file = REMOVED_DIR / 'removed_files.log'
        try:
            data = json.load(open(log_file, 'r', encoding='utf-8'))
        except Exception:
            data = {'timestamp': '20260208_224042', 'moved': [], 'missing': [], 'errors': []}

        data.setdefault('moved', []).append({'from': str(SRC), 'to': str(DEST)})

        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print('Log actualizado:', log_file)
    except Exception as e:
        print('Error moviendo main.py:', e)
