#!/usr/bin/env python3
"""Create platform archives without depending on host-specific archivers."""

from __future__ import annotations

import argparse
import os
import tarfile
import zipfile
from pathlib import Path

from external_components import platform_utils

SCRIPT_DIR = Path(__file__).resolve().parent
BIN_ROOT = SCRIPT_DIR / "bin"


def add_zip_entry(archive: zipfile.ZipFile, path: Path, arcname: str) -> None:
    info = zipfile.ZipInfo.from_file(path, arcname)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = (os.stat(path).st_mode & 0xFFFF) << 16
    with path.open("rb") as source, archive.open(info, "w") as target:
        while chunk := source.read(1024 * 1024):
            target.write(chunk)


def package_zip(build_dir: Path, archive_path: Path) -> None:
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(build_dir.rglob("*")):
            if path.is_file():
                add_zip_entry(archive, path, path.relative_to(build_dir).as_posix())


def package_tar_bz2(build_dir: Path, archive_path: Path) -> None:
    with tarfile.open(archive_path, "w:bz2") as archive:
        for path in sorted(build_dir.rglob("*")):
            archive.add(path, arcname=path.relative_to(build_dir).as_posix(), recursive=False)


def main() -> int:
    parser = argparse.ArgumentParser(description="Package a built generate_emu_config target.")
    parser.add_argument("--platform", choices=("windows", "linux"), required=True)
    parser.add_argument("--arch", choices=platform_utils.SUPPORTED_TARGET_ARCHES, required=True)
    parser.add_argument("--build-dir", type=Path, help="build directory (default: bin/<win|linux>-<arch>)")
    parser.add_argument("--out-dir", type=Path, default=BIN_ROOT / "package")
    args = parser.parse_args()

    short_os = "win" if args.platform == "windows" else "linux"
    build_dir = (args.build_dir or (BIN_ROOT / f"{short_os}-{args.arch}")).resolve()
    if not build_dir.is_dir():
        raise SystemExit(f"build directory not found: {build_dir}")
    if not (build_dir / "generate_emu_config").is_dir():
        raise SystemExit(f"generate_emu_config payload not found in: {build_dir}")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.platform == "windows":
        archive_path = (args.out_dir / f"generate_emu_config-{short_os}-{args.arch}.zip").resolve()
        if archive_path.exists():
            archive_path.unlink()
        package_zip(build_dir, archive_path)
    else:
        archive_path = (args.out_dir / f"generate_emu_config-{short_os}-{args.arch}.tar.bz2").resolve()
        if archive_path.exists():
            archive_path.unlink()
        package_tar_bz2(build_dir, archive_path)

    print(f"Packaged: {archive_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
