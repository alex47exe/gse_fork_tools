"""Host and target platform helpers for generate_emu_config."""

from __future__ import annotations

import os
import platform
import shutil
import sys

SUPPORTED_TARGET_OSES = ("windows", "linux")
SUPPORTED_TARGET_ARCHES = ("x86", "x64", "arm64")

_OS_ALIASES = {
    "win": "windows",
    "windows": "windows",
    "nt": "windows",
    "linux": "linux",
    "linux2": "linux",
    "darwin": "darwin",
    "macos": "darwin",
    "osx": "darwin",
}

_ARCH_ALIASES = {
    "x86": "x86",
    "i386": "x86",
    "i686": "x86",
    "x86_32": "x86",
    "win32": "x86",
    "x64": "x64",
    "x86_64": "x64",
    "amd64": "x64",
    "arm64": "arm64",
    "aarch64": "arm64",
}


def normalize_os(value: str) -> str:
    key = value.strip().lower()
    if key not in _OS_ALIASES:
        raise ValueError(f"unsupported OS '{value}' (expected: windows, linux)")
    return _OS_ALIASES[key]


def normalize_target_os(value: str) -> tuple[str, bool]:
    """Return the canonical emulator OS and whether this is a Wine/Proton target.

    Wine and Proton run Windows executables and load the Windows emulator build,
    so they map to the Windows helper/launcher platform while also setting the
    emulator's ``is_under_proton`` option.
    """
    key = value.strip().lower()
    if key in ("wine", "proton"):
        return ("windows", True)
    return (normalize_os(key), False)


def normalize_arch(value: str) -> str:
    key = value.strip().lower()
    if key not in _ARCH_ALIASES:
        raise ValueError(f"unsupported architecture '{value}' (expected: x86, x64, arm64)")
    return _ARCH_ALIASES[key]


def host_os() -> str:
    return normalize_os(platform.system())


def host_arch() -> str:
    # Interpreter bitness matters more than the OS machine type when a 32-bit
    # Python is running on a 64-bit/ARM64 OS.
    if sys.maxsize <= 2**32:
        return "x86"
    machine = platform.machine().lower()
    if machine in ("arm64", "aarch64"):
        return "arm64"
    return "x64"


def is_launcher_for_os(app_exe: str, target_os: str) -> bool:
    lower = app_exe.lower()
    if target_os == "windows":
        return lower.endswith(".exe")
    if target_os == "linux":
        return lower.endswith(".sh")
    if target_os == "darwin":
        return lower.endswith(".app")
    return False


def copy_platform_overlay(root_def_dir: str, base_out_dir: str, target_os: str, target_arch: str) -> list[str]:
    """Copy matching platform helper payloads over a generated config tree.

    The arch-specific folder wins over the generic OS folder when both exist.
    Returns the copied overlay names, if any.
    """
    copied: list[str] = []
    platform_root = os.path.join(root_def_dir, "platform")
    for name in (target_os, f"{target_os}-{target_arch}"):
        source = os.path.join(platform_root, name)
        if os.path.isdir(source):
            shutil.copytree(source, base_out_dir, dirs_exist_ok=True)
            copied.append(name)
    return copied
