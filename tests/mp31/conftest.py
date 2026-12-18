"""TileLang frontend tests; those that lower a kernel need TileLang and skip without it."""

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))


def _has_tilelang() -> bool:
    try:
        import tilelang
    except Exception:
        return False
    return bool(tilelang.__version__)


needs_tilelang = pytest.mark.skipif(not _has_tilelang(), reason="TileLang is not installed")
