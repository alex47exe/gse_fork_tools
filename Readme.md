<p align="center">
  <img src="assets/banner.svg" alt="GSE Fork Tools banner" width="100%">
</p>

<h1 align="center">GSE Fork Tools</h1>

<p align="center">
  <img src="assets/logo.svg" alt="GSE Fork Tools logo" width="72" height="72">
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.12%2B-blue" alt="Python 3.12+"></a>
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

```mermaid
flowchart TB
    subgraph INPUT [1. Input and authentication]
        CLI["generate_emu_config<br/>switches + App IDs"] --> PARSE["Parse arguments<br/>output mode, preset, skip flags, feature switches"]
        PARSE --> AUTH{"Credentials source?"}
        AUTH -->|"my_login.txt / env vars / saved token"| LOGIN["Steam WebSocket CM login<br/>port 443, retries on EResult.Fail"]
        AUTH -->|"-anon"| ANON["Anonymous session<br/>limited Steam data"]
    end

    subgraph DATA [2. Steam metadata and media lookup]
        PRODUCT["App details<br/>name, icon/logo, launch config, UFS, cloud dirs"]
        DEPOTS["Depots and branches<br/>DLC names, build ID, supported languages"]
        STATS["Achievement schema and stats<br/>achievement image names"]
        UGC["Controller VDF configs<br/>inventory items"]
        MEDIA["Media catalogue<br/>artwork, screenshots, videos, SCX"]
    end

    subgraph BUILD [3. Config assembly and optional outputs]
        PRESET["Copy preset chain<br/>_DEFAULT/0 → selected preset → optional _DEFAULT/&lt;appid&gt;"]
        SETTINGS["Write steam_settings/<br/>configs.*.ini, achievements.json, stats.json, items.json, controller/, depots.txt, branches.json"]
        EXTRA["Optional emulator configs<br/>CODEX, RUNE, TENOKE, OnlineFix, ALI213, CreamAPI, SmokeAPI/Smoke"]
        DOWNLOADS["Optional media downloads<br/>-img, -scr, -vids_low/-vids_max, -scx"]
        ACW["Optional Achievement Watcher archive<br/>-acw"]
    end

    subgraph RESULT [4. Output package]
        OUT["_OUTPUT/&lt;appid&gt;/<br/>steam_settings/ + steam_misc/"]
    end

    LOGIN --> PRODUCT
    LOGIN --> DEPOTS
    LOGIN --> STATS
    LOGIN --> UGC
    LOGIN --> MEDIA
    ANON -.->|"limited"| PRODUCT
    ANON -.->|"limited"| DEPOTS
    PRODUCT --> PRESET
    PRESET --> SETTINGS
    DEPOTS --> SETTINGS
    STATS --> SETTINGS
    UGC --> SETTINGS
    PRODUCT --> EXTRA
    DEPOTS --> EXTRA
    STATS --> EXTRA
    MEDIA --> DOWNLOADS
    STATS --> ACW
    PARSE -.->|"-cdx / -rne / -tenoke / -onlinefix / -emu_all"| EXTRA
    PARSE -.->|"-img / -scr / -vids / -scx"| DOWNLOADS
    PARSE -.->|"-acw"| ACW
    SETTINGS --> OUT
    EXTRA --> OUT
    DOWNLOADS --> OUT
    ACW --> OUT

    classDef input fill:#e3f2fd,stroke:#1565c0,color:#0d47a1;
    classDef data fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20;
    classDef build fill:#fff3e0,stroke:#ef6c00,color:#e65100;
    classDef out fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c;
    class CLI,PARSE,AUTH,LOGIN,ANON input;
    class PRODUCT,DEPOTS,STATS,UGC,MEDIA data;
    class PRESET,SETTINGS,EXTRA,DOWNLOADS,ACW build;
    class OUT out;
```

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
| [`assets/`](./assets) | Original SVG banner, logo and emulator glyph icons used by the READMEs. |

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

- **Python 3.12+** when running from source or building.
- A **Steam account** for full data; anonymous mode (`-anon`) has limited access.
- Internet connection; connectivity is checked over HTTPS with DNS fallback.
- Windows, Linux or macOS for Python path handling. Build scripts/workflows are provided for Windows and Linux; macOS users can run from source with the dependencies installed.

## ⚡ Quick start

Run the setup commands from the repository root; each block enters `generate_emu_config_old/` first.

### 🐍 Option 1 — Python virtual environment and pip

Create an isolated environment with Python 3.12 or newer, install `requirements.txt`, and run the script.

**Windows (PowerShell):**

```powershell
cd generate_emu_config_old
py -3.12 -m venv .venv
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
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python generate_emu_config.py 480
```

If `python3.12` is not installed under that exact name, use `python3 -m venv .venv` with a Python 3.12+ interpreter.

### ⚡ Option 2 — uv (Python environment and package manager)

[`uv`](https://docs.astral.sh/uv/getting-started/installation/) can create the environment, manage Python versions and run the script without activation. The same commands work in PowerShell and Bash:

```bash
cd generate_emu_config_old
uv venv --python 3.12
uv pip install -r requirements.txt
uv run python generate_emu_config.py 480
```

`uv` will use the `.venv` created in the tool folder. If Python 3.12 is not installed locally, newer `uv` versions can fetch a suitable interpreter automatically. You can also omit `--python 3.12` to use an already-installed compatible Python.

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
- Launcher/startup code includes `Darwin` handling for macOS-specific path redaction and app detection.
- Windows and Linux build workflows are included under `.github/workflows`; there is no macOS build pipeline yet.

## 🏗️ Building from source

Windows:

```bat
cd generate_emu_config_old
recreate_venv_win.bat
rebuild_win.bat
```

Linux:

```bash
cd generate_emu_config_old
sudo ./recreate_venv_linux.sh
sudo ./rebuild_linux.sh
```

Build outputs are written under `generate_emu_config_old/bin/win` or `bin/linux`. Optional packaging scripts are `package_win.bat` and `package_linux.sh`.

## 🙏 Credits

- Original `generate_emu_config` and Goldberg emulator work: Mr_Goldberg and contributors.
- README banner, logo and emulator glyph icons are original SVG assets in [`assets/`](./assets).
- Upstream tools repository: [Detanup01/gbe_fork_tools](https://github.com/Detanup01/gbe_fork_tools).
- Windows icon by [FroyoShark](https://www.iconarchive.com/artist/froyoshark.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- See [LICENSE](./LICENSE) and component-specific license files for details.
