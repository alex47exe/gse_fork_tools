<p align="center">
  <img src="../assets/logo.svg" alt="GSE Fork Tools logo" width="84" height="84">
</p>

<h1 align="center">generate_emu_config</h1>

<p align="center">
  <img src="../assets/gen_emu_config_banner.svg" alt="generate_emu_config banner" width="100%">
</p>

`generate_emu_config` is the command-line generator for GSE/Goldberg Steam emulator setups. It builds a complete `steam_settings` folder, downloads supporting app metadata and media, and can generate configs for multiple other Steam emulators and DLC unlockers from the same Steam product data.

This is the actively maintained fork of [Detanup01/gbe_fork_tools](https://github.com/Detanup01/gbe_fork_tools). See the [root README](../Readme.md) for the project overview and repository layout.

## ✨ Overview

- Generates a complete preset-based `steam_settings` directory instead of a minimal fragment.
- Fetches Steam app details, depots, DLC, branches, supported languages, controller configurations, inventory, achievements and stats.
- Optionally downloads artwork, screenshots/thumbnails, low/max-quality videos and Steam Card Exchange market images.
- Generates additional configs for CODEX, RUNE, TENOKE, OnlineFix, ALI213, CreamAPI and SmokeAPI v4 / Smoke v5.
- Packages Achievement Watcher schemas into `steam_misc/extra_acw/extra_acw.zip`.
- Supports Windows, Linux and macOS Python environments with cross-platform path handling.

## 🗺️ How it works

```mermaid
flowchart TB
    subgraph INPUT [1. CLI, configuration and authentication]
        ARGS["generate_emu_config<br/>switches + app IDs"] --> VALIDATE["Parse and validate switches<br/>output mode, preset, skip flags"]
        VALIDATE --> AUTH{"Login method"}
        AUTH -->|"my_login.txt / env vars / saved token"| LOGIN["Steam WebSocket CM login<br/>port 443 + EResult.Fail retries"]
        AUTH -->|"-anon"| ANON["Anonymous session<br/>limited access"]
    end

    subgraph FETCH [2. Steam data acquisition]
        PRODUCT["Product and app details<br/>names, icons, logos, launch, UFS, cloud dirs"]
        DEPOTS["Depot and DLC lookup<br/>DLC names, branches, build ID, supported languages"]
        STATS["Achievement and stats schema<br/>public profile owners, icons, localized text"]
        CONFIG["Controller VDF configs"]
        INVENTORY["Inventory item definitions"]
    end

    subgraph BUILD [3. Preset assembly and enrichment]
        PRESET["Copy _DEFAULT chain<br/>_DEFAULT/0 → selected preset → optional _DEFAULT/&lt;appid&gt;"]
        CFG_APP["Update configs.app.ini<br/>DLC entries, cloud saves, branch settings"]
        CFG_USER["Update configs.user.ini<br/>account, language, country"]
        CFG_OTHER["Keep configs.main.ini<br/>configs.overlay.ini"]
    end

    subgraph OPTIONAL [4. Optional outputs controlled by switches]
        EMO["Extra config generators<br/>CODEX, RUNE, TENOKE, OnlineFix,<br/>ALI213, CreamAPI, SmokeAPI/Smoke"]
        MEDIA["Media downloaders<br/>app_images, app_details, scx_gen"]
        ACW["Achievement Watcher schemas<br/>ach_watcher_gen"]
        BACKUP["Metadata and backup archive<br/>app_info/, app_backup/"]
    end

    subgraph RESULT [5. Output tree under _OUTPUT/appid]
        SETTINGS["steam_settings/<br/>steam_appid.txt, configs.*.ini,<br/>achievements.json, stats.json, items.json,<br/>controller/, img/, depots.txt, branches.json"]
        MISC["steam_misc/<br/>app_info/, app_backup/, app_screens/,<br/>app_videos/, app_scx/, extra_acw/, extra_crk/"]
    end

    LOGIN --> PRODUCT
    LOGIN --> DEPOTS
    LOGIN --> STATS
    LOGIN --> CONFIG
    LOGIN --> INVENTORY
    ANON -.->|"limited"| PRODUCT
    ANON -.->|"limited"| DEPOTS
    PRODUCT --> PRESET
    PRESET --> CFG_APP
    PRESET --> CFG_USER
    PRESET --> CFG_OTHER
    DEPOTS --> CFG_APP
    PRODUCT --> CFG_USER
    DEPOTS --> EMO
    STATS --> EMO
    CFG_USER --> EMO
    PRODUCT --> MEDIA
    STATS --> ACW
    PRODUCT --> BACKUP
    VALIDATE -.->|"-cdx / -rne / -tenoke / -onlinefix / -emu_all"| EMO
    VALIDATE -.->|"-img / -scr / -vids / -scx"| MEDIA
    VALIDATE -.->|"-acw"| ACW
    CFG_APP --> SETTINGS
    CFG_USER --> SETTINGS
    CFG_OTHER --> SETTINGS
    STATS --> SETTINGS
    CONFIG --> SETTINGS
    INVENTORY --> SETTINGS
    PRESET --> SETTINGS
    EMO --> MISC
    MEDIA --> MISC
    ACW --> MISC
    BACKUP --> MISC

    classDef input fill:#e3f2fd,stroke:#1565c0,color:#0d47a1;
    classDef fetch fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20;
    classDef build fill:#fff3e0,stroke:#ef6c00,color:#e65100;
    classDef optional fill:#fce4ec,stroke:#ad1457,color:#880e4f;
    classDef result fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c;
    class ARGS,VALIDATE,AUTH,LOGIN,ANON input;
    class PRODUCT,DEPOTS,STATS,CONFIG,INVENTORY fetch;
    class PRESET,CFG_APP,CFG_USER,CFG_OTHER build;
    class EMO,MEDIA,ACW,BACKUP optional;
    class SETTINGS,MISC result;
```

The generator never invents a minimal config from scratch: it starts with the repository's complete commented preset templates, then updates or adds only the app-specific data.

## 🔀 Key differences from upstream

| Area | Upstream `Detanup01/gbe_fork_tools` | This fork |
| --- | --- | --- |
| Config generation | Writes config files from hard-coded fragments. | Copies complete `_DEFAULT/0` and `_DEFAULT/1` presets, supports `-def1`…`-def5`, and allows per-app overrides through `_DEFAULT/<appid>`. |
| Extra emulator configs | CODEX INI and Achievement Watcher output. | Adds CODEX API-only/SteamClient profiles, RUNE Regular/Steakclient/Steamclient profiles, TENOKE, OnlineFix, ALI213, CreamAPI, SmokeAPI v4, Smoke v5 and `-emu_all`. |
| Steam authentication/connectivity | Default TCP CM transport. | WebSocket CM transport on port 443 with retry handling for `EResult.Fail`, token persistence (`-tok`) and clearer errors. |
| Cross-platform paths | Contains Windows-oriented path fragments. | Shared `join_path()` normalization, `os.sep`-safe joins, Linux/Darwin path handling and username redaction that tolerates missing `USER`/`USERNAME`. |
| Cloud saves | Basic `cloud_dirs` handling. | Preserves UFS directory order, deduplicates paths, fixes empty `dirN=` removal and handles `GameInstall` correctly while emitting both Windows and Linux sections. |
| Config encoding/correctness | Minimal fragments and some non-ASCII metadata issues. | Seeds comments and defaults from presets, updates with ConfigObj, preserves UTF-8 across INI/JSON/TXT, fixes DLC placeholders and normalizes achievement metadata fields. |
| Reliability and media | Basic connectivity/download handling. | HTTPS + DNS fallback checks, threaded downloads with retries, artwork/screenshot/video/SCX collection and Achievement Watcher packaging. |
| App ID discovery | App IDs are supplied manually. | Adds `-find`, Google/Bing fallback search and the Windows `appid_finder` AutoIt helper. |
| Packaging and docs | Basic scripts and brief usage notes. | Preset folders, Windows `.cfg`/`.exe` launchers, `bat/` profiles, packaging scripts, workflows, helper tools and detailed documentation. |

## 🧩 Emulator and DLC-unlocker generator matrix

All outputs are placed below `steam_misc/extra_crk/` inside the app output folder.

| Generator | Module | Switches | Output path | Type / notes |
| --- | --- | --- | --- | --- |
| <img src="../assets/icons/codex.svg" width="22" height="22" alt=""> **CODEX** | `external_components/cdx_gen.py` | `-cdx`, `-cdx_sc`, `-cdx_all` | `CODEX/steam_emu.ini`, `CODEX/SteamClient/steam_emu.ini` | Offline emulator; ASCII logo, `[Crack]` entries, optional interface versions. API-only includes `[AchievementIcons]`, `[HTTP]`, `[Avatar]`. |
| <img src="../assets/icons/rune.svg" width="22" height="22" alt=""> **RUNE** | `external_components/rne_gen.py` | `-rne`, `-rne_steak`, `-rne_sc`, `-rne_all` | `RUNE/steam_emu.ini`, `RUNE/Steakclient/steak_emu.ini`, `RUNE/SteamClient/steam_emu.ini` | Offline emulator; ASCII logo, `[Crack]` entries. Profiles share settings and differ in output filename/path. |
| <img src="../assets/icons/tenoke.svg" width="22" height="22" alt=""> **TENOKE** | `external_components/tnk_gen.py` | `-tenoke` / `-tnk` | `TENOKE/tenoke.ini` | Offline config with DLC list, localized achievement names/descriptions, account/country and overlay fields. |
| <img src="../assets/icons/onlinefix.svg" width="22" height="22" alt=""> **OnlineFix** | `external_components/onlinefix_gen.py` | `-onlinefix` / `-onfix` | `OnlineFix/OnlineFix.ini` | Online fix + emulation config; DLC/achievement mapping. `[Hashes]` omitted unless supplied explicitly. |
| <img src="../assets/icons/ali213.svg" width="22" height="22" alt=""> **ALI213** | `external_components/ali213_gen.py` | `-ali213` | `ALI213/SteamConfig.ini` | Offline emulator; DLC list plus network, redirect and Steam-stub options. |
| <img src="../assets/icons/creamapi.svg" width="22" height="22" alt=""> **CreamAPI** | `external_components/creamapi_gen.py` | `-creamapi` / `-cream` | `CreamAPI/cream_api.ini` | DLC unlocker proxy; requires original Steam API and legitimate Steam. |
| <img src="../assets/icons/smoke.svg" width="22" height="22" alt=""> **SmokeAPI v4** | `external_components/smoke_gen.py` | `-smokeapi` | `SmokeAPI/SmokeAPI.config.json` | Legacy DLC/inventory unlocker (JSON schema v4); requires original Steam API. |
| <img src="../assets/icons/smoke.svg" width="22" height="22" alt=""> **Smoke v5** | `external_components/smoke_gen.py` | `-smoke` / `-smoke_v5` | `Smoke/smoke.config.zon` | Active Smoke replacement (ZON format); requires original Steam API. |
| 🧰 **All generators** | — | `-emu_all` | All of the above | Generates all CODEX/RUNE profiles, TENOKE, OnlineFix, ALI213, CreamAPI, SmokeAPI v4 and Smoke v5. |

> CreamAPI and SmokeAPI/Smoke are DLC/inventory unlocker proxies that require the game's original Steam API and a legitimate Steam setup. They are not standalone offline emulators like Goldberg, CODEX, RUNE or TENOKE.

```mermaid
flowchart LR
    subgraph INPUTS [Shared inputs]
        APP["appid"]
        IDENT["configs.user.ini<br/>account_name, account_steamid"]
        LANG["configs.user.ini<br/>language, ip_country"]
        DLC["DLC list<br/>id + name"]
        ACH["Achievement schema<br/>name, displayName, description,<br/>icons, hidden"]
    end

    subgraph GENERATORS [Generator modules]
        CDX["cdx_gen.py<br/>-cdx / -cdx_sc / -cdx_all"]
        RNE["rne_gen.py<br/>-rne / -rne_steak / -rne_sc / -rne_all"]
        TNK["tnk_gen.py<br/>-tenoke / -tnk"]
        ONF["onlinefix_gen.py<br/>-onlinefix / -onfix"]
        ALI["ali213_gen.py<br/>-ali213"]
        CRM["creamapi_gen.py<br/>-creamapi / -cream"]
        SMK["smoke_gen.py<br/>-smokeapi / -smoke / -smoke_all"]
    end

    subgraph OUTPUTS [steam_misc/extra_crk/]
        CDXOUT["CODEX/steam_emu.ini<br/>CODEX/SteamClient/steam_emu.ini"]
        RNEOUT["RUNE/steam_emu.ini<br/>RUNE/Steakclient/steak_emu.ini<br/>RUNE/SteamClient/steam_emu.ini"]
        TNKOUT["TENOKE/tenoke.ini"]
        ONFOUT["OnlineFix/OnlineFix.ini"]
        ALIOUT["ALI213/SteamConfig.ini"]
        CRMOUT["CreamAPI/cream_api.ini"]
        SMKOUT["SmokeAPI/SmokeAPI.config.json<br/>Smoke/smoke.config.zon"]
    end

    APP --> CDX
    APP --> RNE
    APP --> TNK
    APP --> ONF
    APP --> ALI
    APP --> CRM
    APP --> SMK
    IDENT --> CDX
    IDENT --> RNE
    IDENT --> TNK
    IDENT --> ALI
    LANG --> CDX
    LANG --> RNE
    LANG --> TNK
    LANG --> ONF
    LANG --> ALI
    LANG --> CRM
    DLC --> CDX
    DLC --> RNE
    DLC --> TNK
    DLC --> ONF
    DLC --> ALI
    DLC --> CRM
    DLC --> SMK
    ACH --> CDX
    ACH --> RNE
    ACH --> TNK
    ACH --> ONF
    CDX --> CDXOUT
    RNE --> RNEOUT
    TNK --> TNKOUT
    ONF --> ONFOUT
    ALI --> ALIOUT
    CRM --> CRMOUT
    SMK --> SMKOUT

    classDef input fill:#e3f2fd,stroke:#1565c0,color:#0d47a1;
    classDef gen fill:#fff3e0,stroke:#ef6c00,color:#e65100;
    classDef out fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20;
    class APP,IDENT,LANG,DLC,ACH input;
    class CDX,RNE,TNK,ONF,ALI,CRM,SMK gen;
    class CDXOUT,RNEOUT,TNKOUT,ONFOUT,ALIOUT,CRMOUT,SMKOUT out;
```

## 📦 Requirements

- Python 3.12+ when running from source or building
- A Steam account for full data access. Anonymous login (`-anon`) is supported but has limited access to Steam data.
- An Internet connection. Connectivity is checked over HTTPS with a DNS fallback.
- Dependencies from [`requirements.txt`](./requirements.txt)

## ⚙️ Setup

You can install and run the generator with either a standard Python virtual environment or [`uv`](https://docs.astral.sh/uv/getting-started/installation/).

### 🐍 Python virtual environment + pip

**Windows (PowerShell):**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python generate_emu_config.py 480
```

If PowerShell execution policy blocks `.ps1` activation, invoke the environment directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe generate_emu_config.py 480
```

**Linux / macOS:**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python generate_emu_config.py 480
```

Replace `python3.12` with `python3` if your Python 3.12+ interpreter uses that name.

### ⚡ uv

`uv` can create the `.venv`, install the dependencies and run the script without activation. The same commands work in PowerShell and Bash:

```bash
uv venv --python 3.12
uv pip install -r requirements.txt
uv run python generate_emu_config.py 480
```

`uv run` automatically uses the `.venv` in the current folder. If Python 3.12 is unavailable locally, newer `uv` versions can download a suitable Python; alternatively omit `--python 3.12` to use an installed compatible interpreter.

After setup, use `python generate_emu_config.py ...` with the venv active, or `uv run python generate_emu_config.py ...` from the tool folder.

## 🚀 Usage

```bash
generate_emu_config [switches] <appid 1> [appid 2] ...
```

Run with no arguments to print the current switch list:

```bash
python generate_emu_config.py
# or: uv run python generate_emu_config.py
```

Examples:

```bash
# minimal config for one app
generate_emu_config 480

# one app with extra media, market items, all emulator configs and Achievement Watcher schemas
generate_emu_config -img -scr -vids_max -scx -emu_all -acw -clr 421050

# CODEX/RUNE profiles, TENOKE and other emulator/DLC-unlocker configs only
generate_emu_config -cdx_all -rne_all -tenoke -onlinefix -ali213 -creamapi -smoke_all 421050

# batch generation using the default preset
generate_emu_config -img -scr -vids_low -scx -acw 421050 480
```

## 🎛️ Switches

### General

| Switch | Description |
| --- | --- |
| `-def1` | Use `_DEFAULT/1` as the preset folder (default). `-def2` … `-def5` select `_DEFAULT/2` … `_DEFAULT/5` if you create them. |
| `-rel_out` | Put `_OUTPUT/<appid>` relative to the folder containing the calling `.bat`, `.sh`, or app. |
| `-rel_raw` | Put the generated files in the same folder as the calling `.bat`, `.sh`, or app. `-clr` is ignored in this mode. |
| `-name` | Use `<safe app name> _ <appid>` as the output folder name instead of just `<appid>`. |
| `-clr` | Delete the output folder before generating (not available with `-rel_raw`). |
| `-anon` | Log in anonymously. Data is limited; achievements and some app information may be unavailable. |
| `-tok` | Save the account refresh token to `refresh_tokens.json` for reuse on later runs. |
| `-find` | Start app ID finder mode; intended for use with `-rel_raw`. On Windows the `appid_finder/` helper launches the AutoIt workflow. |

### Additional content

| Switch | Description |
| --- | --- |
| `-img` | Download common app artwork: Steam background, icon, logo, etc. |
| `-scr` | Download screenshots and their thumbnails when available. |
| `-vids_low` | Download low-quality app videos when available. |
| `-vids_max` | Download maximum-quality app videos when available. |
| `-scx` | Download Steam Card Exchange market images: trading cards, badges, backgrounds, emoticons, stickers, avatars, etc. |
| `-cdx` | Generate the CODEX API-only/classic `steam_emu.ini` under `steam_misc/extra_crk/CODEX/`. |
| `-cdx_sc` | Generate the CODEX SteamClient `steam_emu.ini` under `steam_misc/extra_crk/CODEX/SteamClient/`. |
| `-cdx_all` | Generate both CODEX profiles. |
| `-rne` | Generate the RUNE Regular `steam_emu.ini` under `steam_misc/extra_crk/RUNE/`. |
| `-rne_steak` | Generate the RUNE Steakclient `steak_emu.ini` under `steam_misc/extra_crk/RUNE/Steakclient/`. |
| `-rne_sc` | Generate the RUNE Steamclient `steam_emu.ini` under `steam_misc/extra_crk/RUNE/SteamClient/`. |
| `-rne_all` | Generate all RUNE profiles. |
| `-tenoke` | Generate TENOKE `tenoke.ini` under `steam_misc/extra_crk/TENOKE/`. Alias: `-tnk`. |
| `-onlinefix` | Generate OnlineFix `OnlineFix.ini` under `steam_misc/extra_crk/OnlineFix/`. Alias: `-onfix`. |
| `-ali213` | Generate ALI213 `SteamConfig.ini` under `steam_misc/extra_crk/ALI213/`. |
| `-creamapi` | Generate CreamAPI `cream_api.ini` under `steam_misc/extra_crk/CreamAPI/`. Alias: `-cream`. |
| `-smokeapi` | Generate legacy SmokeAPI v4 `SmokeAPI.config.json` under `steam_misc/extra_crk/SmokeAPI/`. |
| `-smoke` | Generate active Smoke v5 `smoke.config.zon` under `steam_misc/extra_crk/Smoke/`. Alias: `-smoke_v5`. |
| `-smoke_all` | Generate both SmokeAPI v4 and Smoke v5 configs. |
| `-emu_all` | Generate all CODEX profiles, all RUNE profiles, TENOKE, OnlineFix, ALI213, CreamAPI, SmokeAPI v4 and Smoke v5 configs. |
| `-acw` | Generate Achievement Watcher schemas for all supported languages and pack them into `steam_misc/extra_acw/extra_acw.zip`. |

### Skip content

| Switch | Description |
| --- | --- |
| `-skip_ach` | Skip downloading and generating achievements, stats and achievement images. |
| `-skip_con` | Skip downloading and generating controller configuration action sets. |
| `-skip_inv` | Skip downloading and generating inventory files. |
| `-skip_cld` | Skip parsing cloud-save directories. |

## 🧱 Presets (`_DEFAULT`)

Generated configs start from complete commented templates instead of minimal fragments:

- `_DEFAULT/0` — shared base copied first. Contains the emulator version marker and helper tools.
- `_DEFAULT/<preset>` — complete preset selected with `-def1` … `-def5` (`_DEFAULT/1` is included and is the default).
- `_DEFAULT/<appid>` — optional per-app override copied last if the folder exists.

Folders are copied in the order `0` → selected preset → `<appid>`, so later files override earlier ones.

```mermaid
flowchart LR
    subgraph BASE [_DEFAULT/0 - shared base]
        B1["Emulator version marker"]
        B2["steam_misc/tools/<br/>7za, au3 scripts, helper launchers"]
    end

    subgraph PRESET [_DEFAULT/preset - complete config, default 1]
        P1["steam_settings/configs.*.ini<br/>configs.app.ini, configs.main.ini,<br/>configs.overlay.ini, configs.user.ini"]
        P2["Fonts, controller glyphs,<br/>overlay sounds, avatars"]
    end

    subgraph APP [_DEFAULT/appid - optional override]
        A1["Per-app files copied last<br/>override earlier preset layers"]
    end

    subgraph OUT [_OUTPUT/appid/]
        O1["steam_settings/"]
        O2["steam_misc/"]
    end

    B1 --> P1
    B2 --> O2
    P1 --> A1
    P2 --> A1
    A1 --> O1
    A1 --> O2
    B1 --> O1
    P2 --> O1
```

The bundled default preset includes:

- `steam_settings/configs.app.ini`
- `steam_settings/configs.main.ini`
- `steam_settings/configs.overlay.ini`
- `steam_settings/configs.user.ini`
- controller glyphs, fonts, overlay sounds and default avatars

To create your own preset, copy `_DEFAULT/1` to `_DEFAULT/2` (or another slot) and edit the files.

## 🔐 Authentication

You can enter credentials interactively or automate them.

### `my_login.txt`

Create `my_login.txt` beside the tool:

```text
your_username
your_password
```

Do not distribute this file.

### Environment variables

Environment variables override `my_login.txt`:

- `GSE_CFG_USERNAME`
- `GSE_CFG_PASSWORD`

Windows example:

```bat
set GSE_CFG_USERNAME=my_username
set GSE_CFG_PASSWORD=123abc
generate_emu_config.exe 480
```

Linux example:

```bash
export GSE_CFG_USERNAME=my_username
export GSE_CFG_PASSWORD=123abc
./generate_emu_config 480
```

### Saved tokens

With `-tok`, successful logins save a refresh token to `refresh_tokens.json` beside the tool. Later runs can reuse the saved account. If multiple accounts are saved, the tool prompts you to select one.

The generator uses Steam WebSocket CM connections (port 443) for current Steam authentication behavior. If login fails, make sure your firewall/VPN allows outgoing connections to Steam CM servers.

## 📋 `top_owners_ids.txt`

Achievement and stats data is queried using public Steam IDs in Steam64 format. A default list is built into the script and a sample list is included in this folder.

To extend it:

1. Open <https://steamladder.com/ladder/games/> in a browser.
2. Save the page as `top_owners_ids.html` beside the tool (HTML only).
3. The next run generates `top_owners_ids.txt` from the saved page automatically.

You can also create `top_owners_ids.txt` manually with one Steam64 ID per line. When you log in with a non-anonymous account, that account's ID is added to the top of the list.

When generated from `top_owners_ids.html`, the helper also writes `top_owners_ids_alt1.txt` and `top_owners_ids_alt2.txt` for easy copying in comma-separated formats.

## 📤 Output layout

By default the output is written under `_OUTPUT/` beside the tool:

```text
_OUTPUT/
  <appid or "safe game name _ appid">/
    steam_settings/
      steam_appid.txt
      configs.app.ini
      configs.main.ini
      configs.overlay.ini
      configs.user.ini
      supported_languages.txt
      depots.txt
      branches.json
      achievements.json
      stats.json
      items.json
      default_items.json
      img/
      controller/
    steam_misc/
      app_info/
        app_product_info.json
        app_details.json
        config_ufs.json
        launch_config.json
        dlc_product_info.json
      app_backup/
      app_screens/
      app_videos/
      app_scx/
      extra_acw/
        extra_acw.zip
      extra_crk/
        CODEX/steam_emu.ini
        CODEX/SteamClient/steam_emu.ini
        RUNE/steam_emu.ini
        RUNE/Steakclient/steak_emu.ini
        RUNE/SteamClient/steam_emu.ini
        TENOKE/tenoke.ini
        OnlineFix/OnlineFix.ini
        ALI213/SteamConfig.ini
        CreamAPI/cream_api.ini
        SmokeAPI/SmokeAPI.config.json
        Smoke/smoke.config.zon
```

Some folders/files are created only when the corresponding switch is enabled or when Steam data is available.

### CODEX/RUNE `[Crack]` entries

The `[Crack]` section in CODEX and RUNE `steam_emu.ini` files maps filenames associated with the crack to the emulator identity:

- Left side: the first 16 hex characters of `md5(filename)`
- Right side: the first 16 hex characters of `md5("CODEX")` or `md5("RUNE")`

The generator emits standard entries for `steam_emu.ini` and the renamed Steam API backups:

- CODEX: `steam_api.cdx`, `steam_api64.cdx`
- RUNE: `steam_api.rne`, `steam_api64.rne`, `steam_api.cdx`, `steam_api64.cdx`

The CODEX API-only profile includes `[AchievementIcons]`, `[HTTP]` and `[Avatar]`; the SteamClient profile omits those sections. The RUNE profiles share the same INI settings and only differ in output filename/path (`steam_emu.ini` vs `steak_emu.ini`).

### TENOKE config

`-tenoke` writes `steam_misc/extra_crk/TENOKE/tenoke.ini` with:

- `[TENOKE]`: app ID, user name, hexadecimal account ID, universe, account type, language, country from `ip_country` in `configs.user.ini`, and overlay disabled by default
- `[DLC]`: DLC IDs and quoted names
- `[ACHIEVEMENTS.<api>]`: `icon`, `icon_gray` and `hidden`
- `[ACHIEVEMENTS.<api>.name]` / `.desc`: localized names and descriptions

Copy `tenoke.ini` next to the game's `steam_api64.dll` (for Unity games usually `<Game>_Data/Plugins/x86_64/`).

### OnlineFix config

`-onlinefix` writes `steam_misc/extra_crk/OnlineFix/OnlineFix.ini` with:

- `[Main]`: `RealAppId`, `FakeAppId` (480/Spacewar), language, build ID, install directory and DLC unlock flag
- `[Misc]`: ticket emulation, extra protection, Photon and Steam Remote Play flags
- `[Interfaces]`: Apps/User/Utils/Storage/UserStats/Friends/UGC/Inventory/AppTicket
- `[Achievements]`: Steam achievement API names mapped to display names, when achievements are available
- `[DLC]`: DLC IDs and names

OnlineFix's `[Hashes]` section is omitted by default because it contains game-specific opaque values that cannot be derived from Steam metadata. If you already have an `OnlineFix.ini` with `[Hashes]`, preserve that section when merging.

Copy `OnlineFix.ini` into the game folder beside the OnlineFix DLL.

### ALI213 config

`-ali213` writes `steam_misc/extra_crk/ALI213/SteamConfig.ini` with:

- `[Settings]`: `AppID`, player name, language, `SaveType`, and `UnLockListedDLCOnly`
- `[DLC]`: DLC IDs and names
- `[Option]`: network blocking, file redirects and Steam stub decryption

`API` is left blank because the matching `steam_api` version is optional and game-specific. Copy `SteamConfig.ini` into the game folder beside `steam_api.dll` / `steam_api64.dll`.

### CreamAPI and Smoke configs

These are **DLC/inventory unlocker proxies** that require the game's original Steam API and a legitimate Steam setup; they are not standalone offline emulators like Goldberg/CODEX/RUNE/TENOKE.

- `-creamapi` writes `steam_misc/extra_crk/CreamAPI/cream_api.ini` with `[steam]`, `[steam_misc]` and the detected DLC list in `[dlc]`. Keep backups of the original `steam_api.dll` / `steam_api64.dll` as `steam_api_o.dll` / `steam_api64_o.dll`.
- `-smokeapi` writes `steam_misc/extra_crk/SmokeAPI/SmokeAPI.config.json` using schema version 4. The detected DLC list is placed under `extra_dlcs`.
- `-smoke` writes `steam_misc/extra_crk/Smoke/smoke.config.zon` for the active Smoke v5 replacement, using ZON format. The detected DLC list is placed under `.extra_dlcs`.
- `-smoke_all` writes both Smoke config profiles.

Copy the selected config next to the unlocker library (renamed proxy DLL or injected DLL) in the game folder.

### Defaults and interface overrides

- **CODEX/RUNE**: `AppId`, `AccountId`, `UserName` and `Language` come from the app/config data; `LobbyEnabled=1`, `Overlays=1`, `Offline=0`, `DLCUnlockall=0`. CODEX API-only also emits `SelfProtect=0`, `[AchievementIcons]`, `[HTTP]` and `[Avatar]`; CODEX SteamClient omits those. All RUNE profiles share the same settings, including `SelfProtect=0` and `BlockConnection=0`.
- **TENOKE**: `universe=1`, `account_type=1`, `country` from `ip_country` (`US` by default), `overlay=false`, and achievement `hidden="0"` unless specified.
- **OnlineFix**: `FakeAppId=480`, `BuildId=0`, `UnlockAllDLC=false`, all service interfaces enabled, and no `[Hashes]` section unless supplied explicitly.
- **ALI213**: `SaveType=0`, `UnLockListedDLCOnly=1`, `FullBlockNetwork=1`, `FileRedirectCheck=1`, `DECRYPT_STEAM_STUB=0`; `API` is left blank.
- **CreamAPI**: `orgapi=steam_api_o.dll`, `orgapi64=steam_api64_o.dll`, `extraprotection=false`, `forceoffline=false`, `disableuserinterface=false`; `unlockall=true` only when no DLC list was found.
- **SmokeAPI v4 / Smoke v5**: `default_app_status` is `unlocked`, logging is off, inventory auto-injection is on, overrides are empty, and detected DLCs are placed in `extra_dlcs` / `.extra_dlcs`.

The CODEX and RUNE `[Interfaces]` sections list all 39 interface keys recognized by GSE's `generate_interfaces` helper, with empty values by default. Running `gse_generate_interfaces` fills them from the original `steam_api(64).dll` and generates `steam_settings/steam_interfaces.txt`; the bundled helper updates `CODEX/steam_emu.ini` and `RUNE/steam_emu.ini` (not the extra profile paths). Other formats do not use interface-version overrides: OnlineFix's `[Interfaces]` contains boolean feature toggles, while ALI213, TENOKE, CreamAPI and Smoke have no `[Interfaces]` section.

### What is generated

| File / folder | Source |
| --- | --- |
| `steam_settings/steam_appid.txt` | Requested app ID |
| `configs.app.ini` | Preset, DLC list, cloud-save dirs, app branch settings |
| `configs.main.ini`, `configs.overlay.ini`, `configs.user.ini` | Complete commented defaults from the selected preset |
| `supported_languages.txt` | Steam `common.supported_languages` |
| `depots.txt`, `branches.json` | Steam product/depot info |
| `achievements.json`, `stats.json`, `img/` | Achievement schema from public profile owners |
| `items.json`, `default_items.json` | Steam Inventory archive |
| `controller/` | Parsed Steam controller VDF action sets |
| `steam_misc/app_info/` | App product info, store details and launch/UFS metadata |
| `steam_misc/app_backup/` | Downloaded backup files (zipped) |
| `steam_misc/extra_acw/` | Achievement Watcher schema archive |
| `steam_misc/extra_crk/` | CODEX / RUNE / TENOKE emulator configs, OnlineFix, ALI213, CreamAPI and SmokeAPI/Smoke configs |
| `steam_misc/app_scx/` | Steam Card Exchange images and INI metadata |
| `steam_misc/app_screens/`, `app_videos/` | Screenshots, thumbnails and videos |

## 🌍 Cross-platform notes

- Path joins use `os.path` and the shared `join_path()` helper, so Windows-style path fragments work on Windows, Linux and macOS.
- Python code includes `Darwin` handling for path redaction and launcher detection.
- Printed `DEF_DIR` and `OUT_DIR` paths mask the local username (`%username%` on Windows, `$user` on Linux/macOS) and safely fall back when the environment variable is missing.
- Build scripts and GitHub Actions workflows are included for Windows and Linux. There is no macOS build workflow in this repository yet; macOS users can run from Python source with the dependencies installed.

## 🧰 Bundled helpers and Windows launchers

- Preconfigured Windows launcher profiles are included as `.cfg` + `.exe` pairs:
  - `generate_emu_config.py_ini` — installs the Python dependencies
  - `generate_emu_config.py_run_user` — normal generation with `-cdx -rne -acw -clr -tok`
  - `generate_emu_config.py_run_anon` — anonymous/extra-media profile
  - `generate_emu_config.py_run_test` — full extra-content profile
- Matching scripts are in [`bat/`](./bat), and packaged `.exe` equivalents are in [`post_build/`](./post_build).
- `_DEFAULT/0` is the shared base copied into every output. It includes the emulator version marker, `gse_acw_helper`, `gse_debug_switch`, `gse_generate_interfaces` and `gse_lobby_connect` launchers, plus `steam_misc/tools` helpers (`7za`, `au3` and batch scripts).
- `external_components/pcgw_page.py` is an optional PCGamingWiki download helper module; it is not invoked by the default generation flow.

## 🏗️ Building from source

Windows:

```bat
cd generate_emu_config_old
recreate_venv_win.bat
rebuild_win.bat
```

Linux (Debian/Ubuntu; the setup script uses `apt`):

```bash
cd generate_emu_config_old
sudo ./recreate_venv_linux.sh
sudo ./rebuild_linux.sh
```

Build outputs are written under `bin/win` or `bin/linux`. Optional packaging scripts are `package_win.bat` and `package_linux.sh`.

## 🩺 Troubleshooting

- **Offline / no internet error:** the connection check tries HTTPS first and falls back to DNS servers `8.8.8.8` and `1.1.1.1`. Check proxy, VPN, firewall and DNS settings.
- **Steam login hangs or fails:** ensure outgoing access to Steam CM WebSocket port `443` is allowed. Legacy TCP CM ports `27017-27037` may also be checked by older network setups. Prefer a Steam Guard-protected account if you see repeated `client_id` errors.
- **No achievements found:** add an owner ID that owns the game to `top_owners_ids.txt`, or use a logged-in account that owns it.
- **Missing achievement images:** recent versions try multiple Steam CDN hosts and URL formats for each image. If an image is still missing, include the app ID and the missing file name in an issue report.
- **Regenerating cleanly:** use `-clr` with the default output mode. `-clr` is intentionally ignored with `-rel_raw`.

## 🙏 Attributions and credits

- Original tool and Goldberg emulator work: Mr_Goldberg and contributors.
- Upstream tools repository: [Detanup01/gbe_fork_tools](https://github.com/Detanup01/gbe_fork_tools).
- Windows icon by [FroyoShark](https://www.iconarchive.com/artist/froyoshark.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- README banner, logo and emulator glyph icons are original SVG assets in [`../assets/`](../assets).
- See the repository [`LICENSE`](../LICENSE) and component-specific license files for details.