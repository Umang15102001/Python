"""Build script creating the standalone executable and submission Release_Build.zip."""

from __future__ import annotations

import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


def build_release() -> Path:
    """Invoke PyInstaller on src/main.py and archive the release build into submission/."""
    project_root = Path(__file__).resolve().parent.parent
    dist_dir = project_root / "dist"
    build_dir = project_root / "build"
    submission_dir = project_root / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    # Clean prior build directories
    for folder in (dist_dir, build_dir):
        if folder.exists():
            shutil.rmtree(folder)

    pyinstaller_bin = Path(sys.executable).parent / "pyinstaller"
    cmd = [
        str(pyinstaller_bin),
        "--noconfirm",
        "--clean",
        "--windowed",
        "--name",
        "DriveSmartPro_CarRental",
        "--paths",
        str(project_root),
        str(project_root / "src" / "main.py"),
    ]
    subprocess.run(cmd, cwd=str(project_root), check=True)

    zip_path = submission_dir / "Release_Build.zip"
    if zip_path.exists():
        zip_path.unlink()

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in dist_dir.rglob("*"):
            if file_path.is_file() and not file_path.is_symlink():
                arcname = str(file_path.relative_to(dist_dir))
                info = zipfile.ZipInfo.from_file(file_path, arcname)
                info.compress_type = zipfile.ZIP_DEFLATED
                zf.writestr(info, file_path.read_bytes())

    print(f"Release build archived at: {zip_path}")
    return zip_path


if __name__ == "__main__":
    build_release()
