#!/usr/bin/env python3
"""Build frozen generate_emu_config releases for the current platform/architecture.

The build venv is created with uv when available (stdlib venv + pip fallback).
PyInstaller only builds for the OS and interpreter architecture it is running
on, so `--platform` and `--arch` must match the host (including the selected
Python interpreter's bitness).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from external_components import emu_release, platform_utils

if sys.version_info < (3, 14):
    raise SystemExit("Python 3.14+ is required to build generate_emu_config")

SCRIPT_DIR = Path(__file__).resolve().parent
BIN_ROOT = SCRIPT_DIR / "bin"
ICON_FILE = SCRIPT_DIR / "icon" / "Froyoshark-Enkel-Steam.ico"

BUILD_TARGETS = (
    ("generate_emu_config.py", "generate_emu_config", ["--collect-submodules", "steam"]),
    ("controller_config_generator/parse_controller_vdf.py", "parse_controller_vdf", []),
    ("stats_schema_achievement_gen/achievements_gen.py", "parse_achievements_schema", []),
)


def platform_short_name(platform_name: str) -> str:
    return "win" if platform_name == "windows" else "linux"


def run(cmd: list[str], cwd: Path = SCRIPT_DIR) -> None:
    print("+", " ".join(f'"{part}"' if " " in part else part for part in cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def create_build_venv(uv: str | None, python: str, venv_dir: Path) -> Path:
    if venv_dir.exists():
        shutil.rmtree(venv_dir)
    requirements = str(SCRIPT_DIR / "requirements-build.txt")
    venv_python = venv_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if uv is not None:
        run([uv, "venv", "--python", python, str(venv_dir)])
        if not venv_python.is_file():
            raise SystemExit(f"uv did not create a Python executable at {venv_python}")
        run([uv, "pip", "install", "--python", str(venv_python), "-r", requirements])
    else:
        print("uv was not found; using Python's venv and pip instead", flush=True)
        run([python, "-m", "venv", str(venv_dir)])
        if not venv_python.is_file():
            raise SystemExit(f"venv did not create a Python executable at {venv_python}")
        run([str(venv_python), "-m", "pip", "install", "--upgrade", "pip"])
        run([str(venv_python), "-m", "pip", "install", "-r", requirements])
    return venv_python


def copy_dist_assets(
    dest: Path,
    target_os: str,
    emu_payload_root: Path | None = None,
    release_info: dict | None = None,
) -> None:
    shutil.copytree(SCRIPT_DIR / "_DEFAULT", dest / "_DEFAULT", dirs_exist_ok=True)
    if emu_payload_root is not None and emu_payload_root.is_dir():
        shutil.copytree(emu_payload_root, dest / "_DEFAULT", dirs_exist_ok=True)
    if release_info:
        lines = [
            f"repository: {release_info['repository']}",
            f"release_tag: {release_info['release_tag']}",
            f"prerelease: {str(release_info['prerelease']).lower()}",
            f"platform: {release_info['platform']}",
            f"arch: {release_info['arch']}",
            "assets: " + ", ".join(release_info.get("assets", [])),
        ]
        if release_info.get("config_templates"):
            lines.append("config_templates: " + ", ".join(release_info["config_templates"]))
        (dest / "EMU_RELEASE.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    for icon_name in ("steam_default_icon_locked.jpg", "steam_default_icon_unlocked.jpg", "README.md"):
        source = SCRIPT_DIR / icon_name
        if source.is_file():
            shutil.copy2(source, dest / icon_name)

    top_owners = SCRIPT_DIR / "top_owners_ids.txt"
    if top_owners.is_file():
        shutil.copy2(top_owners, dest / top_owners.name)
    else:
        (dest / "my_login.EXAMPLE.txt").write_text("Check the README\n", encoding="utf-8")
        (dest / "top_owners_ids.EXAMPLE.txt").write_text(
            "Check the README\nYou can use a website like: https://steamladder.com/games/\n",
            encoding="utf-8",
        )

    if target_os == "windows":
        post_build = SCRIPT_DIR / "post_build"
        if post_build.is_dir():
            shutil.copytree(post_build, dest, dirs_exist_ok=True)
        appid_finder = SCRIPT_DIR / "appid_finder"
        if appid_finder.is_dir():
            shutil.copytree(appid_finder, dest / "appid_finder", dirs_exist_ok=True)
    else:
        post_build_linux = SCRIPT_DIR / "post_build_linux"
        if post_build_linux.is_dir():
            shutil.copytree(post_build_linux, dest, dirs_exist_ok=True)


def smoke_test(executable: Path) -> None:
    result = subprocess.run(
        [str(executable)],
        cwd=executable.parent,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    output = (result.stdout or "") + (result.stderr or "")
    if "Usage:" not in output:
        raise SystemExit(f"Smoke test failed for {executable} (exit {result.returncode}):\n{output}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build generate_emu_config for the host OS/architecture.")
    parser.add_argument("--platform", choices=("windows", "linux"), default=platform_utils.host_os())
    parser.add_argument("--arch", choices=("x86", "x64", "arm64"), default=platform_utils.host_arch())
    parser.add_argument("--python", default=sys.executable, help="Python interpreter used to create the build venv")
    parser.add_argument("--uv", default=None, help="uv executable (default: auto-detect, fall back to venv + pip)")
    parser.add_argument("--venv", default=".venv-build", help="build venv directory name")
    parser.add_argument("--skip-smoke", action="store_true", help="skip running the built executable")
    parser.add_argument("--skip-emu-payload", action="store_true", help="do not download/bundle gse_fork emulator files")
    parser.add_argument("--release-tag", default=None, help="gse_fork release tag to bundle (default: latest stable)")
    parser.add_argument("--include-prereleases", action="store_true", help="select latest release including prereleases when no tag is set")
    parser.add_argument("--emu-repo", default=emu_release.DEFAULT_REPOSITORY, help="GitHub repository containing emulator release assets")
    parser.add_argument("--emu-cache-dir", type=Path, default=emu_release.DEFAULT_CACHE_DIR, help="cache directory for downloaded emulator assets")
    parser.add_argument("--seven-zip", default=None, help="7z executable used to extract/create Windows emulator archives")
    args = parser.parse_args()

    host_os = platform_utils.host_os()
    host_arch = platform_utils.host_arch()
    if args.platform != host_os or args.arch != host_arch:
        raise SystemExit(
            f"Cannot build {args.platform}-{args.arch} on {host_os}-{host_arch}: "
            "PyInstaller builds only for the running OS and interpreter architecture. "
            "Run this script under a matching Python interpreter (for x86 use a 32-bit Python)."
        )

    if args.uv is not None:
        if shutil.which(args.uv) is None and not Path(args.uv).is_file():
            raise SystemExit(f"uv executable not found: {args.uv}")
        uv = args.uv
    else:
        uv = shutil.which("uv")

    venv_dir = SCRIPT_DIR / args.venv
    venv_python = create_build_venv(uv, args.python, venv_dir)

    short_os = platform_short_name(args.platform)
    out_dir = BIN_ROOT / f"{short_os}-{args.arch}"
    temp_root = BIN_ROOT / "tmp" / f"{short_os}-{args.arch}"

    if out_dir.exists():
        shutil.rmtree(out_dir)
    if temp_root.exists():
        shutil.rmtree(temp_root)
    out_dir.mkdir(parents=True, exist_ok=True)
    temp_root.mkdir(parents=True, exist_ok=True)

    emu_payload_root = temp_root / "emu_payload"
    release_info: dict | None = None
    if not args.skip_emu_payload:
        release_info = emu_release.prepare_payload(
            platform=args.platform,
            arch=args.arch,
            stage_root=emu_payload_root,
            release_tag=args.release_tag,
            include_prereleases=args.include_prereleases,
            repository=args.emu_repo,
            cache_dir=args.emu_cache_dir,
            seven_zip=args.seven_zip,
        )
        print(
            f"[ ] gse_fork emulator payload: {release_info['release_tag']} "
            f"({', '.join(release_info['assets'])})",
            flush=True,
        )

    for script, name, extra_args in BUILD_TARGETS:
        for path in (SCRIPT_DIR / script, SCRIPT_DIR / f"{script}.py"):
            if path.is_file():
                script_path = path
                break
        else:
            raise SystemExit(f"missing build target script: {script}")

        cmd = [
            str(venv_python),
            "-m",
            "PyInstaller",
            str(script_path),
            "--distpath",
            str(out_dir),
            "--workpath",
            str(temp_root / name),
            "--specpath",
            str(temp_root),
            "-y",
            "--clean",
            "--onedir",
            "--name",
            name,
            "--noupx",
            "--console",
        ]
        if args.platform == "windows" and ICON_FILE.is_file():
            cmd += ["--icon", str(ICON_FILE)]
        elif args.platform != "windows":
            cmd += ["--icon", "NONE"]
        cmd += extra_args
        run(cmd)

    dist_dir = out_dir / "generate_emu_config"
    copy_dist_assets(dist_dir, args.platform, emu_payload_root, release_info)

    executable = dist_dir / ("generate_emu_config.exe" if args.platform == "windows" else "generate_emu_config")
    if not executable.is_file():
        raise SystemExit(f"expected built executable not found: {executable}")
    if os.name != "nt":
        executable.chmod(executable.stat().st_mode | 0o111)

    if not args.skip_smoke:
        smoke_test(executable)

    shutil.rmtree(temp_root, ignore_errors=True)
    print(f"Built: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
