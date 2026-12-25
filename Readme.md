<p align="center">
  <img src="assets/banner.svg" alt="GSE Fork Tools banner" width="100%">
</p>

<h1 align="center">GSE Fork Tools</h1>

<p align="center">
  <img src="assets/logo.svg" alt="GSE Fork Tools logo" width="72" height="72">
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.14%2B-blue" alt="Python 3.14+"></a>
  <a href="#cross-platform-support"><img src="https://img.shields.io/badge/platforms-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey" alt="Platforms"></a>
  <a href="https://github.com/Detanup01/gbe_fork_tools"><img src="https://img.shields.io/badge/upstream-Detanup01%2Fgbe__fork__tools-informational" alt="Upstream"></a>
</p>

An actively maintained fork of [Detanup01/gbe_fork_tools](https://github.com/Detanup01/gbe_fork_tools), focused on the overhauled `generate_emu_config_old` CLI that builds complete `steam_settings` folders, Steam metadata archives, media bundles and multi-emulator configs.

> **`generate_emu_config_old` is not an obsolete version.** It is the actively improved generator that used to live in `gse_fork` before moving here. It ships with bug fixes, new file layouts, complete config presets, helper tools and a much wider set of emulator/DLC-unlocker config generators.

## 🚀 What this fork provides

- **Complete `steam_settings` generation** for GSE/Goldberg: presets, DLC/depot lists, branches, achievements, stats, inventory, controller mappings, cloud saves and app metadata.
- **Multi-emulator config generators**: CODEX, RUNE, TENOKE, OnlineFix, ALI213, CreamAPI and SmokeAPI v4 / Smoke v5.
- **Rich media collection**: Steam artwork, screenshots and thumbnails, low/max quality videos, Steam Card Exchange images.
- **Achievement Watcher packaging** with schemas for all supported languages.
- **Reliable Steam connectivity** over WebSocket CM on port 443, with retry handling and token persistence.
- **Cross-platform path handling** for Windows, Linux and macOS Python environments, plus Windows build/launcher assets.
- **Detailed documentation** covering switches, presets, authentication, output layout, generated defaults and troubleshooting.

## 🗺️ How it works

<p align="center">
  <img src="assets/flow-overview.svg" alt="GSE Fork Tools workflow overview" width="100%">
</p>

At a high level, `generate_emu_config`:

1. Parses switches and app IDs.
2. Authenticates to Steam (interactive, `my_login.txt`, environment variables, saved token, or `-anon`).
3. Fetches product/depot/DLC/branch/controller/achievement/UGC data and optional media.
4. Copies the `_DEFAULT` preset chain (`0` → selected preset → optional per-app override).
5. Populates `steam_settings` and supporting `steam_misc` content into `_OUTPUT/<appid>/`.
6. Optionally emits emulator/DLC-unlocker configs, Achievement Watcher archives and extra media.

## 📁 Repository layout

| Path | Purpose |
| --- | --- |
| [`generate_emu_config_old/`](./generate_emu_config_old) | Main CLI, presets, helper components, launcher profiles and build scripts. |
| [`generate_emu_config_old/_DEFAULT/`](./generate_emu_config_old/_DEFAULT) | Preset layers copied into every generated config (`0` shared base, `1` default complete preset, optional `<appid>` overrides). |
| [`generate_emu_config_old/external_components/`](./generate_emu_config_old/external_components) | App media/metadata, achievement/stat, controller, cloud-save, SCX, Achievement Watcher and emulator config generator modules. |
| [`generate_emu_config_old/controller_config_generator/`](./generate_emu_config_old/controller_config_generator) | Standalone `parse_controller_vdf` VDF-to-action-sets utility. |
| [`generate_emu_config_old/stats_schema_achievement_gen/`](./generate_emu_config_old/stats_schema_achievement_gen) | Standalone `parse_achievements_schema` utility. |
| [`generate_emu_config_old/appid_finder/`](./generate_emu_config_old/appid_finder) | Windows AutoIt helper for locating app IDs from game folders. |
| [`generate_emu_config_old/bat/`](./generate_emu_config_old/bat) and [`post_build/`](./generate_emu_config_old/post_build) | Windows launcher profiles and packaged `.exe` equivalents. |
| [`generate_emu_config_old/search_engines_scraper/`](./generate_emu_config_old/search_engines_scraper) | Google/Bing fallback scraper used by app ID search. |
| [`generate_emu_config_old/steam_id_converter/`](./generate_emu_config_old/steam_id_converter) | SteamID conversion helper. |
| [`generate_emu_config_old/README.md`](./generate_emu_config_old/README.md) | Full usage guide: switches, presets, authentication, output layout, generated defaults and troubleshooting. |
| [`assets/`](./assets) | Original SVG banner, logo, emulator glyph icons and workflow diagrams used by the READMEs. |

## 🧩 Emulator and DLC-unlocker configs

All extra configs are written under `steam_misc/extra_crk/` below the app output folder:

| Generator | Switches | Output | Type / notes |
| --- | --- | --- | --- |
| <img src="assets/icons/codex.svg" width="22" height="22" alt=""> **CODEX** | `-cdx`, `-cdx_sc`, `-cdx_all` | `CODEX/steam_emu.ini`, `CODEX/SteamClient/steam_emu.ini` | Offline emulator profiles; ASCII logo, `[Crack]` entries, optional interface overrides. API-only includes `[AchievementIcons]`, `[HTTP]`, `[Avatar]`. |
| <img src="assets/icons/rune.svg" width="22" height="22" alt=""> **RUNE** | `-rne`, `-rne_steak`, `-rne_sc`, `-rne_all` | `RUNE/steam_emu.ini`, `RUNE/Steakclient/steak_emu.ini`, `RUNE/SteamClient/steam_emu.ini` | Offline emulator profiles; ASCII logo, `[Crack]` entries. |
| <img src="assets/icons/tenoke.svg" width="22" height="22" alt=""> **TENOKE** | `-tenoke` / `-tnk` | `TENOKE/tenoke.ini` | Offline config with localized achievement names/descriptions, DLC list and account/country fields. |
| <img src="assets/icons/onlinefix.svg" width="22" height="22" alt=""> **OnlineFix** | `-onlinefix` / `-onfix` | `OnlineFix/OnlineFix.ini` | Online fix + emulation config; DLC/achievement mapping, `[Hashes]` omitted by default. |
| <img src="assets/icons/ali213.svg" width="22" height="22" alt=""> **ALI213** | `-ali213` | `ALI213/SteamConfig.ini` | Offline emulator config with DLC list and network/file-redirect options. |
| <img src="assets/icons/creamapi.svg" width="22" height="22" alt=""> **CreamAPI** | `-creamapi` / `-cream` | `CreamAPI/cream_api.ini` | DLC unlocker proxy; requires the original Steam API and a legitimate Steam setup. |
| <img src="assets/icons/smoke.svg" width="22" height="22" alt=""> **SmokeAPI v4** | `-smokeapi` | `SmokeAPI/SmokeAPI.config.json` | Legacy DLC/inventory unlocker config (JSON schema v4); requires original Steam API. |
| <img src="assets/icons/smoke.svg" width="22" height="22" alt=""> **Smoke v5** | `-smoke` / `-smoke_v5` | `Smoke/smoke.config.zon` | Active Smoke replacement config (ZON format); requires original Steam API. |
| 🧰 **All generators** | `-emu_all` | All of the above | Generates every CODEX/RUNE profile plus TENOKE, OnlineFix, ALI213, CreamAPI, SmokeAPI v4 and Smoke v5. |

> CreamAPI and Smoke are DLC/inventory unlocker proxies and require the original Steam API. They are not standalone offline emulators like Goldberg, CODEX, RUNE or TENOKE.

## 🛠️ Improvements compared to upstream

| Area | Upstream `Detanup01/gbe_fork_tools` | This fork |
| --- | --- | --- |
| Config presets | Generates config files from hard-coded fragments in the script. | Ships complete, commented presets in `_DEFAULT/0` (shared base) and `_DEFAULT/1` (default preset); supports `-def1`…`-def5` and per-app overrides in `_DEFAULT/<appid>`. |
| Emulator generators | CODEX INI and Achievement Watcher output. | Adds CODEX API-only/SteamClient profiles, RUNE Regular/Steakclient/Steamclient profiles, TENOKE, OnlineFix, ALI213, CreamAPI, SmokeAPI v4, Smoke v5 and `-emu_all`. |
| App ID discovery | App IDs are passed manually. | Adds `-find` app ID search, Google/Bing fallback scraper and Windows `appid_finder` AutoIt helper. |
| Steam connectivity | Default TCP CM transport. | WebSocket CM transport on port 443 with retry handling for `EResult.Fail` timeouts and clearer error messages. |
| Cloud saves | Basic `cloud_dirs` support. | Preserves UFS directory order, deduplicates paths, fixes empty `dirN=` removal and handles `GameInstall` correctly; emits Windows and Linux cloud-save sections. |
| Config/encoding correctness | Minimal generated INI fragments; some non-ASCII metadata issues. | Seeds from full commented templates, updates with ConfigObj, preserves UTF-8 in INI/JSON/TXT files, keeps comments, fixes DLC placeholders and normalizes achievement metadata strings. |
| Reliability | Basic internet check and download paths. | HTTPS + DNS fallback connectivity checks, threaded downloads with retries, clearer errors and safer fallback behavior. |
| Cross-platform support | Some Windows-hard-coded path fragments. | Shared `join_path()` helper, `os.sep`-safe joins across generators/helpers, Linux/Darwin handling and safe username redaction when `USER`/`USERNAME` is unset. |
| Media and metadata | Basic media hooks. | Common artwork, screenshots/thumbnails, low/max videos, Steam Card Exchange images, Achievement Watcher packaging and richer app/launch/UFS/cloud metadata. |
| Packaging and launchers | Source tree plus basic build scripts. | Preset folders, Windows `.cfg`/`.exe` launchers, `bat/` profiles, `post_build/` packaging, helper tools and `top_owners_ids.txt`. |
| Documentation | Basic usage notes. | Detailed switch reference, preset model, authentication guide, output layout, generated defaults, interface behavior, troubleshooting and cross-platform notes. |

### Upstream switch changes

Some switch names changed in this fork:

| Upstream switch | This fork |
| --- | --- |
| `-shots` | `-scr` (also downloads thumbnails) |
| `-thumbs` | Included with `-scr` |
| `-vid` | `-vids_low` or `-vids_max` |
| `-imgs` | `-img` |
| `-aw` | `-acw` |
| `-clean` | `-clr` |
| `-token` | `-tok` |
| `-reldir` | `-rel_out` or `-rel_raw` |
| `-skip_cloud_dirs` | `-skip_cld` |
| `-de`, `-cve` | Customize `_DEFAULT` preset folders and use `-def1`…`-def5` |

Unchanged switches: `-cdx`, `-anon`, `-name`, `-skip_ach`, `-skip_con`, `-skip_inv`.

New switches: `-cdx_sc`, `-cdx_all`, `-rne`, `-rne_steak`, `-rne_sc`, `-rne_all`, `-tenoke` / `-tnk`, `-onlinefix`, `-ali213`, `-creamapi`, `-smokeapi`, `-smoke`, `-smoke_all`, `-emu_all`, `-scx`, `-find`, `-def2`…`-def5`, `-rel_out`, `-rel_raw`.

## 📦 Requirements

- **Python 3.14+** when running from source or building.
- A **Steam account** for full data; anonymous mode (`-anon`) has limited access.
- Internet connection; connectivity is checked over HTTPS with DNS fallback.
- Windows, Linux or macOS for running from source. Frozen builds target every emulator platform: Windows `x86`/`x64`/`arm64` and Linux `x86`/`x64`/`arm64`. PyInstaller cannot cross-compile, so each build must run under a matching OS and Python bitness.

## ⚡ Quick start

Run the setup commands from the repository root; each block enters `generate_emu_config_old/` first. [`uv`](https://docs.astral.sh/uv/getting-started/installation/) is the recommended way to create the Python 3.14 environment and run the uncompiled script.

### ⚡ Option 1 — uv (recommended)

`uv` can install Python 3.14, create `.venv`, install the locked dependencies and run the script without activation. The same commands work in PowerShell and Bash:

```bash
cd generate_emu_config_old
uv sync --python 3.14
uv run python generate_emu_config.py 480
```

If Python 3.14 is not installed locally, `uv` can download it automatically. The local setup/build wrappers will also try to install `uv` automatically when it is missing (via the official installer), then fall back to Python 3.14 `venv` + `pip` if `uv` cannot be installed.

### 🐍 Option 2 — Python virtual environment and pip

Create an isolated environment with Python 3.14 or newer, install `requirements.txt`, and run the script.

**Windows (PowerShell):**

```powershell
cd generate_emu_config_old
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python generate_emu_config.py 480
```

If PowerShell blocks activation, run the environment's Python directly instead:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe generate_emu_config.py 480
```

**Linux / macOS:**

```bash
cd generate_emu_config_old
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python generate_emu_config.py 480
```

If `python3.14` is not installed under that exact name, use `python3 -m venv .venv` with a Python 3.14+ interpreter.

### Running the tool

After setup, run the full example with either `python` or `uv run python`:

```bash
# Python (with the venv active)
python generate_emu_config.py -img -scr -vids_max -scx -emu_all -acw -clr 421050 480

# uv (no activation needed)
uv run python generate_emu_config.py -img -scr -vids_max -scx -emu_all -acw -clr 421050 480
```

Run with no arguments to print the current switch list:

```bash
python generate_emu_config.py
# or: uv run python generate_emu_config.py
```

Useful examples:

```bash
# complete GSE config using the default preset
generate_emu_config 480

# CODEX/RUNE profiles, TENOKE and other emulator/DLC-unlocker configs only
generate_emu_config -cdx_all -rne_all -tenoke -onlinefix -ali213 -creamapi -smoke_all 421050

# anonymous login with extra media
generate_emu_config -anon -img -scr -scx 480

# generate helpers/launcher detection for a specific target OS and architecture
generate_emu_config --target-os=linux --target-arch=arm64 480

# Windows game running through Wine/Proton on Linux or Linux ARM
generate_emu_config --target-os=proton 480
```

See [generate_emu_config_old/README.md](./generate_emu_config_old/README.md) for:
- authentication via `my_login.txt`, environment variables, saved tokens and `-tok`
- `top_owners_ids.txt` / `top_owners_ids.html` usage
- all switches, presets and output folders
- generated config defaults and interface-override behavior
- build instructions for Windows and Linux
- troubleshooting and cross-platform notes

## Cross-platform support

- Path joins use `os.path` and the shared `join_path()` helper, so Windows-style path fragments work on Linux/macOS as well.
- Printed paths safely redact the local username and handle missing `USER`/`USERNAME` variables without crashing.
- `--target-os=<windows|linux|wine|proton>` and `--target-arch=<x86|x64|arm64>` control launcher detection and which platform helper overlay is copied into generated configs. By default the host OS/interpreter architecture is used.
- For Windows games running through Wine/Proton on Linux or Linux ARM, use `--target-os=wine` or `--target-os=proton`: this selects Windows `.exe` launcher detection and the Windows helper overlay, and sets `is_under_proton=1` in `configs.main.ini`. The generated `steam_settings` includes both `app::cloud_save::win` and `app::cloud_save::linux` sections, so the emulator build loaded inside the prefix uses the matching one.
- Platform helpers live in `_DEFAULT/platform/<os>` and optional `_DEFAULT/platform/<os>-<arch>` folders. Windows-only launchers, batch scripts and AutoIt tools are no longer copied into native Linux outputs; Wine/Proton targets do receive them.
- Frozen builds target every emulator platform: Windows `x86`/`x64`/`arm64` and Linux `x86`/`x64`/`arm64`. GitHub Actions workflows are included for all six targets; there is no macOS build pipeline.
- PyInstaller cannot cross-compile: run the build under the target OS and matching Python bitness. `uv` can download 64-bit/ARM64 Python 3.14, but 32-bit targets need an installed 32-bit Python 3.14 (`GSE_PYTHON` selects it).
- Linux `x86` (and some Windows `x86`) dependencies such as `gevent`, `greenlet` and `pycryptodomex` have no 32-bit Python 3.14 wheels and are compiled from source; install a C/C++ toolchain and Python development headers.

## 🏗️ Building from source

Build scripts use `uv` to create an isolated Python 3.14 build environment and run the stdlib build/package drivers. The wrappers try to install `uv` automatically when it is missing, then fall back to Python's `venv` + `pip` if `uv` is unavailable; `build_release.py` also supports that fallback when invoked directly.

Windows:

```bat
cd generate_emu_config_old
recreate_venv_win.bat
rebuild_win.bat
package_win.bat
```

Pass `x86` or `arm64` to build another Windows target, for example `rebuild_win.bat x86`. For `x86`, install 32-bit Python 3.14 or set `GSE_PYTHON` to its `python.exe`.

Linux:

```bash
cd generate_emu_config_old
./recreate_venv_linux.sh
./rebuild_linux.sh
./package_linux.sh
```

Pass the target architecture as the first argument, for example `./rebuild_linux.sh arm64`. For Linux `x86`, run under a 32-bit userland with 32-bit Python 3.14 and set `GSE_PYTHON` if it is not on `PATH`.

Build outputs are written to `generate_emu_config_old/bin/win-<arch>` or `bin/linux-<arch>`. Archives are written to `bin/package/generate_emu_config-win-<arch>.zip` and `bin/package/generate_emu_config-linux-<arch>.tar.bz2`.

### Emulator release payloads

`build_release.py` fetches the matching emulator files from [`alex47exe/gse_fork`](https://github.com/alex47exe/gse_fork/releases) and bundles them into the frozen generator:

- Default: latest **stable** release.
- `--include-prereleases`: select the latest published release, including prereleases.
- `--release-tag <tag>`: select an exact gse_fork release tag.
- Windows `x86`/`x64` → `emu-win-release.7z` + `emu-win-debug.7z`; Windows `arm64` → `emu-win_arm-release.7z` + `emu-win_arm-debug.7z`.
- Linux `x86`/`x64` → `emu-linux-release.tar.bz2`; Linux `arm64` → `emu-linux_arm-release.tar.bz2`.

The selected emulator binaries are staged into `_DEFAULT/platform/...` (Windows API DLLs, debug-switch 7z archives and helper tool archives; Linux `libsteam_api.so` and Linux helper tools) and merged into the built package. The release archive's `steam_settings.EXAMPLE/configs.*.EXAMPLE.ini` templates are also extracted into `_DEFAULT/1/steam_settings/`, overriding the bundled copies so packaged configs match the selected emulator release. `EMU_RELEASE.txt` in the built package records the repository, release tag, prerelease flag, selected assets and extracted config templates. Windows archive packing uses the bundled `7za.exe` automatically (or `--seven-zip`); Linux extraction uses Python’s standard library. Downloads are cached under `generate_emu_config_old/.cache/gse_fork_releases` (override with `--emu-cache-dir`), and `GITHUB_TOKEN`/`GH_TOKEN` is used for GitHub API requests when available.

ARM64 assets are currently present only in prereleases; if the selected stable release lacks them, the build stops with a clear message telling you to use `--include-prereleases` or `--release-tag <tag>`. Use `--skip-emu-payload` for local development builds that should not download emulator files.

The release workflow exposes `gse_release_tag` and `include_prereleases` inputs; pull-request builds select the latest release including prereleases so ARM64 targets can be built. The `Rebuild` wrappers accept the same extra arguments after the architecture, for example:

```bat
rebuild_win.bat arm64 --include-prereleases
```

```bash
./rebuild_linux.sh arm64 --release-tag 2026_12_25
```

## 🙏 Credits

- Original `generate_emu_config` and Goldberg emulator work: Mr_Goldberg and contributors.
- README banner, logo, emulator glyph icons and workflow diagrams are original SVG assets in [`assets/`](./assets).
- Upstream tools repository: [Detanup01/gbe_fork_tools](https://github.com/Detanup01/gbe_fork_tools).
- Windows icon by [FroyoShark](https://www.iconarchive.com/artist/froyoshark.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- See [LICENSE](./LICENSE) and component-specific license files for details.
