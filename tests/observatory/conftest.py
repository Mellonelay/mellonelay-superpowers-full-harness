from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Iterator

import pytest


@pytest.fixture
def root() -> Iterator[Path]:
    """Provide an isolated, initially absent root without pytest symlinks."""
    parent = Path(tempfile.mkdtemp(prefix="mellonelay-observatory-"))
    try:
        yield parent / "root"
    finally:
        shutil.rmtree(parent, ignore_errors=True)
