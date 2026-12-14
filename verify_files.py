import hashlib
from pathlib import Path
root = Path(__file__).resolve().parent
lines = (root / "SHA256SUMS.txt").read_text(encoding="utf8").splitlines()
for row in lines:
    digest, name = row.split("  ", 1)
    path = root / name
    if path.name != name or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit("Check failed: " + name)
print("Verified", len(lines), "files")
