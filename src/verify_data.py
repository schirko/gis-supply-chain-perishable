"""Check downloaded data files against data/CHECKSUMS.txt.

Run from the project folder:  python -m src.verify_data

Each line of CHECKSUMS.txt is "<sha256>  <bytes>  <path under data/>".
Prints OK, MISSING or CHANGED for every file and exits with code 1 if any
file is missing or different. Used during disaster recovery to prove that
restored or re-downloaded files are the same ones the results were built from.
"""
import hashlib
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    bad = 0
    for line in (DATA / "CHECKSUMS.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        digest, size, rel = line.split("  ", 2)
        path = DATA / rel
        if not path.exists():
            print(f"MISSING  {rel}")
            bad += 1
        elif path.stat().st_size != int(size) or sha256(path) != digest:
            print(f"CHANGED  {rel}")
            bad += 1
        else:
            print(f"OK       {rel}")
    print("All files match." if bad == 0 else f"{bad} file(s) missing or different.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
