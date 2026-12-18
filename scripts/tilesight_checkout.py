"""Verify the local S5000 source distribution without a Git checkout."""
from pathlib import Path
from hashlib import sha256
import sys

BUNDLED_ROOT = Path(__file__).resolve().parents[1]
MANIFEST = BUNDLED_ROOT / "SOURCE.sha256"


def digest(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def source_files():
    return sorted((path for folder in ("tilesight", "scripts", "workloads")
                  for path in (BUNDLED_ROOT / folder).rglob("*")
                  if path.is_file() and path.suffix in (".py", ".json")), key=lambda path: path.relative_to(BUNDLED_ROOT).as_posix())


def manifest_text():
    return "".join(f"{digest(path)}  {path.relative_to(BUNDLED_ROOT).as_posix()}\n"
                   for path in source_files())


SOURCE_SHA256 = digest(MANIFEST) if MANIFEST.is_file() else None
_bound = None


def bind_tilesight(root, *, sampling=False):
    global _bound
    if Path(root).expanduser().resolve() != BUNDLED_ROOT:
        raise ValueError("This distribution uses only its local tilesight package")
    package = BUNDLED_ROOT / "tilesight"
    current = manifest_text()
    if not SOURCE_SHA256 or sha256(current.encode()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Source verification failed. Run python verify_source.py for details.")
    loaded = [m for name, m in tuple(sys.modules.items())
              if name == "tilesight" or name.startswith("tilesight.")]
    if loaded and (_bound != SOURCE_SHA256 or any(
            not getattr(m, "__file__", None) or
            not Path(m.__file__).resolve().is_relative_to(package) for m in loaded)):
        raise ValueError("A different or unverified TileSight package is loaded. Start a fresh process.")
    if not sys.path or sys.path[0] != str(BUNDLED_ROOT):
        sys.path.insert(0, str(BUNDLED_ROOT))
    _bound = SOURCE_SHA256
    return _bound
