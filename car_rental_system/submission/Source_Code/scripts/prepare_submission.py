"""Assemble the clean Source_Code folder inside submission/ for Blackboard upload."""

from __future__ import annotations

import shutil
from pathlib import Path

EXCLUDE_DIRS = {
    ".venv",
    "build",
    "dist",
    "submission",
    "data",
    ".pytest_cache",
    ".ruff_cache",
    "__pycache__",
}
EXCLUDE_FILES = {".coverage", "DriveSmartPro_CarRental.spec"}


def prepare_source_folder() -> Path:
    """Copy clean source code, tests, docs, scripts, and config into submission/Source_Code."""
    root = Path(__file__).resolve().parent.parent
    target = root / "submission" / "Source_Code"
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=True)

    for item in root.iterdir():
        if item.name in EXCLUDE_DIRS or item.name in EXCLUDE_FILES:
            continue
        dest = target / item.name
        if item.is_dir():
            shutil.copytree(
                item,
                dest,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
            )
        else:
            shutil.copy2(item, dest)

    print(f"Prepared clean Source_Code folder at: {target}")
    return target


if __name__ == "__main__":
    prepare_source_folder()
