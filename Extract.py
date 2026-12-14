"""Reassemble the original archive and verify it before extracting."""
import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = 'PolySEM-Win64-Py313.zip'
DIGEST = 'f6c28862cb096deeca437bae013b18073b05b25660316332d4b7162c707d78a3'

def main():
    out = ROOT / NAME
    tmp = out.with_suffix('.partial')
    check = hashlib.sha256()
    with tmp.open('wb') as f:
        for i in range(47):
            data = (ROOT / 'parts' / f'PolySEM.zip.{i:03d}').read_bytes()
            check.update(data)
            f.write(data)
    if check.hexdigest() != DIGEST:
        tmp.unlink()
        raise SystemExit('SHA256 mismatch. Download the entire offline branch again.')
    if out.exists():
        if hashlib.sha256(out.read_bytes()).hexdigest() != DIGEST:
            raise SystemExit('Move the existing ZIP to another folder before retrying.')
        tmp.unlink()
    else:
        tmp.rename(out)
    print('Verified:', out)
    if '--zip-only' in sys.argv:
        return
    if (ROOT / 'PolySEM-313').exists():
        raise SystemExit('PolySEM-313 already exists. Use a fresh directory to extract.')
    with zipfile.ZipFile(out) as z:
        z.extractall(ROOT)
    print('Ready. Open PolySEM-313 and double-click Start-Offline.cmd.')

if __name__ == '__main__':
    main()
