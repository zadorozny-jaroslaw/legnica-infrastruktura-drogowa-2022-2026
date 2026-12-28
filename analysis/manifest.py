"""Utworzenie lub weryfikacja sum SHA-256 plików wydania."""
import argparse
from hashlib import sha256
from pathlib import Path
from model import ROOT

MANIFEST = ROOT / "SHA256SUMS"
EXCLUDE = {"build", ".git", ".venv", "venv", "__pycache__", ".pytest_cache"}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def release_paths():
    return sorted(
        p for p in ROOT.rglob("*")
        if p.is_file() and p != MANIFEST
        and not EXCLUDE.intersection(p.relative_to(ROOT).parts)
        and not p.name.endswith((".pyc", ".pyo"))
        and p.name not in {".DS_Store", "Thumbs.db", ".env"}
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Wygeneruj manifest nowego wydania")
    args = parser.parse_args()
    if args.write:
        MANIFEST.write_text("".join(
            f"{digest(p)}  {p.relative_to(ROOT).as_posix()}\n"
            for p in release_paths()
        ), encoding="utf-8")
    n = 0
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        expected, relative = line.split("  ", 1)
        p = ROOT / relative
        if not p.resolve().is_relative_to(ROOT.resolve()):
            raise SystemExit(f"Nieprawidłowa ścieżka w manifeście: {relative}")
        if not p.is_file() or digest(p) != expected:
            raise SystemExit(f"Różnica sumy kontrolnej lub brak pliku: {relative}")
        n += 1
    print(f"Zweryfikowano SHA-256: {n} plików")


if __name__ == "__main__":
    main()
