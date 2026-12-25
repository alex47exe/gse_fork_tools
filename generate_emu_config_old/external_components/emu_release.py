"""Retrieve gse_fork releases and stage the emulator files bundled by generate_emu_config."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tarfile
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_REPOSITORY = "alex47exe/gse_fork"
DEFAULT_CACHE_DIR = Path(__file__).resolve().parent.parent / ".cache" / "gse_fork_releases"
_API_ROOT = "https://api.github.com/repos"
_7ZIP_NAMES = ("7z", "7za", "7zz", "7zr")

_ASSET_CANDIDATES = {
    ("windows", "x86"): {
        "release": ("emu-win-release.7z",),
        "debug": ("emu-win-debug.7z",),
    },
    ("windows", "x64"): {
        "release": ("emu-win-release.7z",),
        "debug": ("emu-win-debug.7z",),
    },
    ("windows", "arm64"): {
        "release": ("emu-win_arm-release.7z", "emu-winarm-release.7z", "emu-winarm-release-vs26.7z"),
        "debug": ("emu-win_arm-debug.7z", "emu-winarm-debug.7z", "emu-winarm-debug-vs26.7z"),
    },
    ("linux", "x86"): {
        "release": ("emu-linux-release.tar.bz2",),
        "debug": ("emu-linux-debug.tar.bz2",),
    },
    ("linux", "x64"): {
        "release": ("emu-linux-release.tar.bz2",),
        "debug": ("emu-linux-debug.tar.bz2",),
    },
    ("linux", "arm64"): {
        "release": ("emu-linux_arm-release.tar.bz2", "emu-linuxarm-release.tar.bz2", "emu-linuxarm-release-vs26.tar.bz2"),
        "debug": ("emu-linux_arm-debug.tar.bz2", "emu-linuxarm-debug.tar.bz2", "emu-linuxarm-debug-vs26.tar.bz2"),
    },
}

_WINDOWS_ARCH_DIRS = {
    "x86": ("x86", "x32"),
    "x64": ("x64",),
    "arm64": ("ARM64", "arm64"),
}
_WINDOWS_ARCH_FILES = {
    "x86": ("steam_api.dll", "steamclient.dll"),
    "x64": ("steam_api64.dll", "steamclient64.dll"),
    "arm64": ("steam_apiARM.dll", "steamclientARM.dll"),
}
_WINDOWS_TOOL_FILES = {
    "x86": {
        "generate_interfaces": ("generate_interfaces_x86.exe", "generate_interfaces_x32.exe"),
        "lobby_connect": ("lobby_connect_x86.exe", "lobby_connect_x32.exe"),
    },
    "x64": {
        "generate_interfaces": ("generate_interfaces_x64.exe",),
        "lobby_connect": ("lobby_connect_x64.exe",),
    },
    "arm64": {
        "generate_interfaces": ("generate_interfaces_ARM64.exe", "generate_interfaces_arm64.exe"),
        "lobby_connect": ("lobby_connect_ARM64.exe", "lobby_connect_arm64.exe"),
    },
}
_LINUX_ARCH_DIRS = {
    "x86": ("x86",),
    "x64": ("x64",),
    "arm64": ("ARM64", "arm64"),
}
_CONFIG_TEMPLATE_FILES = {
    "configs.app.ini": "configs.app.EXAMPLE.ini",
    "configs.main.ini": "configs.main.EXAMPLE.ini",
    "configs.overlay.ini": "configs.overlay.EXAMPLE.ini",
    "configs.user.ini": "configs.user.EXAMPLE.ini",
}


def _api_headers() -> dict[str, str]:
    headers = {
        "User-Agent": "gse-fork-tools",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _download_headers() -> dict[str, str]:
    return {"User-Agent": "gse-fork-tools", "Accept": "application/octet-stream"}


def _get_json(url: str) -> object:
    request = urllib.request.Request(url, headers=_api_headers())
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace").strip()[:300]
        raise RuntimeError(f"GitHub API request failed ({exc.code}): {url}\n{detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"GitHub API request failed: {url}\n{exc.reason}") from exc


def select_release(
    repository: str = DEFAULT_REPOSITORY,
    release_tag: str | None = None,
    include_prereleases: bool = False,
) -> dict:
    if release_tag:
        tag = urllib.parse.quote(release_tag, safe="")
        release = _get_json(f"{_API_ROOT}/{repository}/releases/tags/{tag}")
        if not isinstance(release, dict):
            raise RuntimeError(f"unexpected release response for {release_tag}")
        if release.get("draft"):
            raise RuntimeError(f"gse_fork release '{release_tag}' is a draft and cannot be downloaded")
        return release

    page = 1
    while page <= 5:
        releases = _get_json(f"{_API_ROOT}/{repository}/releases?per_page=100&page={page}")
        if not isinstance(releases, list) or not releases:
            break
        for release in releases:
            if release.get("draft"):
                continue
            if not include_prereleases and release.get("prerelease"):
                continue
            return release
        page += 1

    if include_prereleases:
        raise RuntimeError(f"no published releases found for {repository}")
    raise RuntimeError(
        f"no stable release found for {repository}; "
        "use --include-prereleases or --release-tag <tag> to select a prerelease"
    )


def _find_asset(release: dict, candidates: tuple[str, ...]) -> dict | None:
    assets = {
        str(asset.get("name", "")).lower(): asset
        for asset in release.get("assets", [])
    }
    for candidate in candidates:
        asset = assets.get(candidate.lower())
        if asset:
            return asset
    return None


def download_asset(asset: dict, cache_dir: Path = DEFAULT_CACHE_DIR) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    name = str(asset["name"])
    destination = cache_dir / name
    expected_size = asset.get("size")
    if destination.is_file() and (not expected_size or destination.stat().st_size == expected_size):
        return destination

    url = asset.get("browser_download_url")
    if not url:
        raise RuntimeError(f"release asset '{name}' has no download URL")

    temporary = destination.with_name(destination.name + ".part")
    if temporary.exists():
        temporary.unlink()
    try:
        print(f"[ ] downloading {name} ...", flush=True)
        request = urllib.request.Request(url, headers=_download_headers())
        with urllib.request.urlopen(request, timeout=180) as response, temporary.open("wb") as output:
            total = 0
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
                total += len(chunk)
        if expected_size and total != expected_size:
            raise RuntimeError(f"downloaded size mismatch for {name}: got {total}, expected {expected_size}")
        temporary.replace(destination)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"failed to download {name} ({exc.code})") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"failed to download {name}: {exc.reason}") from exc
    finally:
        if temporary.exists():
            temporary.unlink()
    return destination


def find_7zip(explicit: str | None = None, script_dir: Path | None = None) -> str:
    candidates: list[str] = []
    if explicit:
        candidates.append(explicit)
    env_value = os.environ.get("GSE_7Z")
    if env_value:
        candidates.append(env_value)
    candidates.extend(_7ZIP_NAMES)
    for candidate in candidates:
        if Path(candidate).is_file():
            return str(Path(candidate))
        resolved = shutil.which(candidate)
        if resolved and Path(resolved).is_file():
            return resolved
    base = script_dir or Path(__file__).resolve().parent.parent
    bundled = base / "_DEFAULT" / "platform" / "windows" / "steam_misc" / "tools" / "7za" / "7za.exe"
    if bundled.is_file():
        return str(bundled)
    raise RuntimeError(
        "7z/7za was not found; install 7-Zip/p7zip or pass --seven-zip when packaging Windows emulator files"
    )


def _normalize_member(name: str) -> str:
    normalized = name.replace("\\", "/")
    while normalized.startswith("./"):
        normalized = normalized[2:]
    return normalized


def _archive_suffix(archive: Path) -> str:
    lowered = archive.name.lower()
    if lowered.endswith(".7z"):
        return "7z"
    if lowered.endswith((".tar.bz2", ".tar.xz", ".tar.gz", ".tgz", ".tar")):
        return "tar"
    raise RuntimeError(f"unsupported emulator archive format: {archive.name}")


def list_archive_members(archive: Path, seven_zip: str | None = None) -> list[str]:
    if _archive_suffix(archive) == "tar":
        with tarfile.open(archive, "r:*") as tar:
            return [_normalize_member(member.name) for member in tar.getmembers() if member.isfile()]

    sevenzip = seven_zip or find_7zip()
    result = subprocess.run(
        [sevenzip, "l", "-slt", "-ba", str(archive)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"failed to list archive {archive.name}:\n{result.stderr or result.stdout}")
    members: list[str] = []
    block: dict[str, str] = {}
    def flush() -> None:
        nonlocal block
        path = block.get("Path")
        if path and not block.get("Attributes", "").startswith("D"):
            members.append(_normalize_member(path))
        block = {}
    for line in result.stdout.splitlines():
        if not line.strip():
            flush()
            continue
        if " = " in line:
            key, value = line.split(" = ", 1)
            block[key] = value
    flush()
    return members


def _choose_member(members: list[str], candidates: list[str] | tuple[str, ...]) -> str | None:
    lookup = {member.lower(): member for member in members}
    for candidate in candidates:
        found = lookup.get(candidate.lower())
        if found:
            return found
    return None


def _path_candidates(prefixes: tuple[str, ...], arch_dirs: tuple[str, ...], leaf: str) -> list[str]:
    candidates: list[str] = []
    for prefix in prefixes:
        base = f"{prefix}/" if prefix else ""
        for arch_dir in arch_dirs:
            candidates.append(f"{base}experimental/{arch_dir}/{leaf}")
    return candidates


def _tool_candidates(prefixes: tuple[str, ...], tool_folder: str, leaves) -> list[str]:
    candidates: list[str] = []
    for prefix in prefixes:
        base = f"{prefix}/" if prefix else ""
        for leaf in leaves:
            candidates.append(f"{base}tools/{tool_folder}/{leaf}")
    return candidates


def _extract_selected(
    archive: Path,
    wanted: dict[str, list[str] | tuple[str, ...]],
    output_dir: Path,
    seven_zip: str | None = None,
    preserve_mode: bool = False,
) -> dict[str, Path]:
    members = list_archive_members(archive, seven_zip)
    selected: list[tuple[str, str]] = []
    for output_name, candidates in wanted.items():
        member = _choose_member(members, candidates)
        if member:
            selected.append((member, output_name))

    output_dir.mkdir(parents=True, exist_ok=True)
    result: dict[str, Path] = {}
    if not selected:
        return result

    if _archive_suffix(archive) == "tar":
        with tarfile.open(archive, "r:*") as tar:
            tar_members = {
                _normalize_member(member.name).lower(): member
                for member in tar.getmembers()
                if member.isfile()
            }
            for member_name, output_name in selected:
                tar_member = tar_members.get(member_name.lower())
                if tar_member is None:
                    continue
                source = tar.extractfile(tar_member)
                if source is None:
                    continue
                target = output_dir / output_name
                target.parent.mkdir(parents=True, exist_ok=True)
                with source, target.open("wb") as destination:
                    shutil.copyfileobj(source, destination)
                if preserve_mode:
                    os.chmod(target, tar_member.mode & 0o777)
                result[output_name] = target
        return result

    sevenzip = seven_zip or find_7zip()
    flat_dir = Path(tempfile.mkdtemp(prefix="gse_7z_extract_", dir=str(output_dir.parent)))
    try:
        command = [
            sevenzip,
            "e",
            str(archive),
            f"-o{flat_dir}",
            "-y",
            *[member_name for member_name, _ in selected],
        ]
        listing = subprocess.run(command, capture_output=True, text=True, check=False)
        if listing.returncode != 0:
            raise RuntimeError(
                f"failed to extract {archive.name}:\n{listing.stderr or listing.stdout}"
            )
        extracted_files = {path.name.lower(): path for path in flat_dir.iterdir() if path.is_file()}
        for member_name, output_name in selected:
            source_name = Path(member_name).name.lower()
            source = extracted_files.get(source_name)
            if source is None:
                raise RuntimeError(f"archive {archive.name} did not extract '{member_name}'")
            target = output_dir / output_name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            result[output_name] = target
    finally:
        shutil.rmtree(flat_dir, ignore_errors=True)
    return result


def _create_7z(seven_zip: str, archive_path: Path, files: list[tuple[Path, str]]) -> None:
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    if archive_path.exists():
        archive_path.unlink()
    with tempfile.TemporaryDirectory(prefix="gse_7z_create_") as temporary:
        temp_root = Path(temporary)
        names: list[str] = []
        for source, inner_name in files:
            relative = Path(inner_name)
            destination = temp_root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            names.append(str(relative))
        result = subprocess.run(
            [seven_zip, "a", "-t7z", "-y", str(archive_path), *names],
            cwd=temp_root,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(
                f"failed to create {archive_path.name}:\n{result.stderr or result.stdout}"
            )


def _require(extracted: dict[str, Path], name: str, archive: Path, description: str) -> Path:
    path = extracted.get(name)
    if path is None or not path.is_file():
        raise RuntimeError(f"expected {description} ('{name}') was not found in {archive.name}")
    return path


def _stage_windows_x86_x64(
    release_archive: Path,
    debug_archive: Path,
    stage_root: Path,
    seven_zip: str,
    work_dir: Path,
) -> None:
    release_wanted: dict[str, list[str]] = {}
    for arch in ("x86", "x64"):
        for leaf in _WINDOWS_ARCH_FILES[arch]:
            output = f"release_{leaf}"
            release_wanted[output] = _path_candidates(("release", ""), _WINDOWS_ARCH_DIRS[arch], leaf)
        for tool_key, leaves in _WINDOWS_TOOL_FILES[arch].items():
            release_wanted[f"release_{tool_key}_{arch}.exe"] = _tool_candidates(("release", ""), tool_key, leaves)

    debug_wanted: dict[str, list[str]] = {}
    for arch in ("x86", "x64"):
        for leaf in _WINDOWS_ARCH_FILES[arch]:
            output = f"debug_{leaf}"
            debug_wanted[output] = _path_candidates(("debug", ""), _WINDOWS_ARCH_DIRS[arch], leaf)

    release_files = _extract_selected(release_archive, release_wanted, work_dir / "release", seven_zip)
    debug_files = _extract_selected(debug_archive, debug_wanted, work_dir / "debug", seven_zip)

    overlay = stage_root / "platform" / "windows"
    overlay.mkdir(parents=True, exist_ok=True)

    for arch in ("x86", "x64"):
        for leaf in _WINDOWS_ARCH_FILES[arch]:
            source = _require(release_files, f"release_{leaf}", release_archive, f"{arch} {leaf}")
            shutil.copy2(source, overlay / leaf)
            debug_source = _require(debug_files, f"debug_{leaf}", debug_archive, f"{arch} debug {leaf}")
            archive_stem = Path(leaf).stem
            _create_7z(
                seven_zip,
                overlay / f"{archive_stem}.7z",
                [
                    (source, f"release/{leaf}"),
                    (debug_source, f"debug/{leaf}"),
                ],
            )

    for tool_key, archive_name in (
        ("generate_interfaces", "steam_misc/tools/generate_interfaces/generate_interfaces.7z"),
        ("lobby_connect", "steam_misc/tools/lobby_connect/lobby_connect.7z"),
    ):
        x86 = _require(
            release_files,
            f"release_{tool_key}_x86.exe",
            release_archive,
            f"{tool_key} x86",
        )
        x64 = _require(
            release_files,
            f"release_{tool_key}_x64.exe",
            release_archive,
            f"{tool_key} x64",
        )
        if tool_key == "generate_interfaces":
            inner_names = ("generate_interfaces.exe", "generate_interfaces64.exe")
        else:
            inner_names = ("lobby_connect.exe", "lobby_connect64.exe")
        _create_7z(
            seven_zip,
            overlay / archive_name,
            [(x86, inner_names[0]), (x64, inner_names[1])],
        )


def _stage_windows_arm64(
    release_archive: Path,
    debug_archive: Path,
    stage_root: Path,
    seven_zip: str,
    work_dir: Path,
) -> None:
    release_wanted: dict[str, list[str]] = {}
    for leaf in _WINDOWS_ARCH_FILES["arm64"]:
        release_wanted[f"release_{leaf}"] = _path_candidates(
            ("release", ""), _WINDOWS_ARCH_DIRS["arm64"], leaf
        )
    for tool_key, leaves in _WINDOWS_TOOL_FILES["arm64"].items():
        release_wanted[f"release_{tool_key}.exe"] = _tool_candidates(("release", ""), tool_key, leaves)

    debug_wanted: dict[str, list[str]] = {}
    for leaf in _WINDOWS_ARCH_FILES["arm64"]:
        debug_wanted[f"debug_{leaf}"] = _path_candidates(
            ("debug", ""), _WINDOWS_ARCH_DIRS["arm64"], leaf
        )

    release_files = _extract_selected(release_archive, release_wanted, work_dir / "release", seven_zip)
    debug_files = _extract_selected(debug_archive, debug_wanted, work_dir / "debug", seven_zip)

    overlay = stage_root / "platform" / "windows-arm64"
    overlay.mkdir(parents=True, exist_ok=True)

    for leaf in _WINDOWS_ARCH_FILES["arm64"]:
        source = _require(release_files, f"release_{leaf}", release_archive, f"arm64 {leaf}")
        debug_source = _require(debug_files, f"debug_{leaf}", debug_archive, f"arm64 debug {leaf}")
        shutil.copy2(source, overlay / leaf)
        _create_7z(
            seven_zip,
            overlay / f"{Path(leaf).stem}.7z",
            [
                (source, f"release/{leaf}"),
                (debug_source, f"debug/{leaf}"),
            ],
        )

    for tool_key, archive_name, inner_name in (
        (
            "generate_interfaces",
            "steam_misc/tools/generate_interfaces/generate_interfaces.7z",
            "generate_interfaces64.exe",
        ),
        (
            "lobby_connect",
            "steam_misc/tools/lobby_connect/lobby_connect.7z",
            "lobby_connect64.exe",
        ),
    ):
        tool = _require(
            release_files,
            f"release_{tool_key}.exe",
            release_archive,
            f"arm64 {tool_key}",
        )
        _create_7z(seven_zip, overlay / archive_name, [(tool, inner_name)])


def _stage_config_templates(
    release_archive: Path,
    stage_root: Path,
    work_dir: Path,
    seven_zip: str | None = None,
) -> list[str]:
    wanted: dict[str, list[str]] = {}
    for output_name, source_name in _CONFIG_TEMPLATE_FILES.items():
        wanted[output_name] = [
            f"release/steam_settings.EXAMPLE/{source_name}",
            f"steam_settings.EXAMPLE/{source_name}",
        ]

    extracted = _extract_selected(release_archive, wanted, work_dir / "configs", seven_zip)
    target_dir = stage_root / "1" / "steam_settings"
    staged: list[str] = []
    for output_name in _CONFIG_TEMPLATE_FILES:
        source = extracted.get(output_name)
        if source is None:
            continue
        target_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target_dir / output_name)
        staged.append(output_name)

    missing = sorted(set(_CONFIG_TEMPLATE_FILES) - set(staged))
    if missing:
        print(
            f"[!] gse_fork release archive {release_archive.name} has no example templates for: "
            + ", ".join(missing)
            + " (keeping bundled presets for those files)",
            flush=True,
        )
    return staged


def _stage_linux(
    release_archive: Path,
    platform_arch: str,
    stage_root: Path,
    work_dir: Path,
) -> None:
    if platform_arch in ("x86", "x64"):
        arch_list = ("x86", "x64")
    else:
        arch_list = ("arm64",)

    wanted: dict[str, list[str]] = {}
    for arch in arch_list:
        arch_dirs = _LINUX_ARCH_DIRS[arch]
        wanted[f"{arch}_libsteam_api.so"] = _path_candidates(
            ("release", ""), arch_dirs, "libsteam_api.so"
        )
        wanted[f"{arch}_generate_interfaces"] = _tool_candidates(
            ("release", ""), "generate_interfaces", (f"generate_interfaces_{d}" for d in arch_dirs)
        )
        wanted[f"{arch}_lobby_connect"] = _tool_candidates(
            ("release", ""), "lobby_connect", (f"lobby_connect_{d}" for d in arch_dirs)
        )

    release_files = _extract_selected(
        release_archive,
        wanted,
        work_dir / "release",
        preserve_mode=True,
    )

    for arch in arch_list:
        overlay = stage_root / "platform" / f"linux-{arch}"
        overlay.mkdir(parents=True, exist_ok=True)
        library = _require(
            release_files,
            f"{arch}_libsteam_api.so",
            release_archive,
            f"linux {arch} libsteam_api.so",
        )
        target_library = overlay / "libsteam_api.so"
        shutil.copy2(library, target_library)
        os.chmod(target_library, 0o755)

        for tool_key, inner_name in (
            ("generate_interfaces", "steam_misc/tools/generate_interfaces/generate_interfaces"),
            ("lobby_connect", "steam_misc/tools/lobby_connect/lobby_connect"),
        ):
            source = _require(
                release_files,
                f"{arch}_{tool_key}",
                release_archive,
                f"linux {arch} {tool_key}",
            )
            target = overlay / inner_name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            os.chmod(target, 0o755)


def prepare_payload(
    *,
    platform: str,
    arch: str,
    stage_root: Path,
    release_tag: str | None = None,
    include_prereleases: bool = False,
    repository: str = DEFAULT_REPOSITORY,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    seven_zip: str | None = None,
) -> dict:
    if (platform, arch) not in _ASSET_CANDIDATES:
        raise RuntimeError(f"unsupported emulator payload target: {platform}-{arch}")

    release = select_release(
        repository=repository,
        release_tag=release_tag,
        include_prereleases=include_prereleases,
    )
    tag = str(release.get("tag_name", ""))
    asset_spec = _ASSET_CANDIDATES[(platform, arch)]
    release_asset = _find_asset(release, asset_spec["release"])
    if release_asset is None:
        available = ", ".join(sorted(str(asset.get("name", "")) for asset in release.get("assets", [])))
        raise RuntimeError(
            f"gse_fork release '{tag}' has no {platform}-{arch} release asset "
            f"(expected one of {', '.join(asset_spec['release'])}; available: {available}). "
            "ARM64 assets are currently only provided by prereleases; "
            "use --include-prereleases or --release-tag <tag>."
        )

    debug_asset = None
    if platform == "windows":
        debug_asset = _find_asset(release, asset_spec["debug"])
        if debug_asset is None:
            available = ", ".join(sorted(str(asset.get("name", "")) for asset in release.get("assets", [])))
            raise RuntimeError(
                f"gse_fork release '{tag}' has no {platform}-{arch} debug asset "
                f"(expected one of {', '.join(asset_spec['debug'])}; available: {available})"
            )

    print(f"[ ] gse_fork release: {tag} (prerelease={bool(release.get('prerelease'))})", flush=True)
    release_archive = download_asset(release_asset, cache_dir)
    debug_archive = download_asset(debug_asset, cache_dir) if debug_asset else None

    if stage_root.exists():
        shutil.rmtree(stage_root)
    stage_root.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="gse_emu_stage_") as temporary:
        work_dir = Path(temporary)
        sevenzip: str | None = None
        if platform == "windows":
            sevenzip = seven_zip or find_7zip()
            if arch in ("x86", "x64"):
                assert debug_archive is not None
                _stage_windows_x86_x64(release_archive, debug_archive, stage_root, sevenzip, work_dir)
            else:
                assert debug_archive is not None
                _stage_windows_arm64(release_archive, debug_archive, stage_root, sevenzip, work_dir)
        else:
            _stage_linux(release_archive, arch, stage_root, work_dir)

        config_templates = _stage_config_templates(release_archive, stage_root, work_dir, sevenzip)

    return {
        "repository": repository,
        "release_tag": tag,
        "prerelease": bool(release.get("prerelease")),
        "platform": platform,
        "arch": arch,
        "assets": [a["name"] for a in (release_asset, debug_asset) if a],
        "config_templates": config_templates,
    }
