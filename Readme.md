# GSE Fork Tools

Improved fork of [Detanup01/gbe_fork_tools](https://github.com/Detanup01/gbe_fork_tools), focused on the overhauled `generate_emu_config_old` Python CLI that builds complete `steam_settings` folders and extra metadata for GSE/Goldberg emulator setups.

> `generate_emu_config_old` is **not** an obsolete version. It is the actively improved generator that used to live in `gse_fork` before being moved here, with many bug fixes, extra features, new file structure, presets and helper tools.

## Repository contents

- [generate_emu_config_old/](./generate_emu_config_old) — the main CLI tool, presets, helper components and build scripts.
- [generate_emu_config_old/_DEFAULT/](./generate_emu_config_old/_DEFAULT) — preset folders copied into every generated config (`0` = shared base, `1` = default complete preset).
- [generate_emu_config_old/external_components/](./generate_emu_config_old/external_components) — achievement/stat, controller, image, cloud-save, CODEX/RUNE/TENOKE, OnlineFix/ALI213/CreamAPI/Smoke, SCX and other helper modules.
- [generate_emu_config_old/controller_config_generator/](./generate_emu_config_old/controller_config_generator) — standalone `parse_controller_vdf` VDF-to-action-sets tool.
- [generate_emu_config_old/stats_schema_achievement_gen/](./generate_emu_config_old/stats_schema_achievement_gen) — standalone `parse_achievements_schema` utility.
- [generate_emu_config_old/appid_finder/](./generate_emu_config_old/appid_finder) — Windows AutoIt helper for finding an app ID from a game folder name.
- [generate_emu_config_old/bat/](./generate_emu_config_old/bat) and [post_build/](./generate_emu_config_old/post_build) — Windows launcher profiles and packaged `.exe` launchers.
- [generate_emu_config_old/search_engines_scraper/](./generate_emu_config_old/search_engines_scraper) — Google/Bing fallback used by app ID search.
- [generate_emu_config_old/steam_id_converter/](./generate_emu_config_old/steam_id_converter) — SteamID conversion helper.
- [generate_emu_config_old/README.md](./generate_emu_config_old/README.md) — detailed usage, switches, output layout and authentication docs.

## Notable improvements compared to upstream

| Area | Upstream `Detanup01/gbe_fork_tools` | This fork |
| --- | --- | --- |
| Config presets | Generates config files from hard-coded fragments in the script. | Ships complete, commented presets in `_DEFAULT/0` (shared base) and `_DEFAULT/1` (default complete preset). Supports `-def1` through `-def5`, plus per-app overrides in `_DEFAULT/<appid>`. |
| Extra generators | CODEX INI and Achievement Watcher output. | Adds CODEX API-only and SteamClient profiles (`-cdx`, `-cdx_sc`, `-cdx_all`), RUNE Regular/Steakclient/Steamclient profiles (`-rne`, `-rne_steak`, `-rne_sc`, `-rne_all`), TENOKE `tenoke.ini` generation (`-tenoke` / `-tnk`), OnlineFix (`-onlinefix`), ALI213 (`-ali213`), CreamAPI (`-creamapi`), SmokeAPI v4/Smoke v5 (`-smokeapi`, `-smoke`, `-smoke_all`), `-emu_all`, Steam Card Exchange market images (`-scx`), low/max video quality (`-vids_low` / `-vids_max`), common artwork (`-img`), screenshots and thumbnails (`-scr`), and Achievement Watcher packaging (`-acw`). |
| App ID discovery | App IDs are passed manually. | Adds `-find` app ID search, Google/Bing fallback scraper and Windows `appid_finder` AutoIt helper. |
| Steam connectivity | Connects with the default TCP CM transport. | Uses WebSocket CM transport on port 443 and retries `EResult.Fail` timeouts (up to 5 attempts) with a clear error message — required for current Steam authentication behavior. |
| Cloud saves | Basic `cloud_dirs` support. | Preserves UFS directory order, deduplicates paths, fixes empty `dirN=` removal, and handles `GameInstall` correctly; still emits both Windows and Linux cloud-save sections. |
| Config/encoding correctness | Minimal generated INI fragments; some non-ASCII metadata issues. | Seeds configs from full commented templates, updates them with ConfigObj, preserves UTF-8 in INI/JSON/TXT files, keeps comments, fixes DLC placeholder handling and normalizes achievement metadata string fields. |
| Reliability | Basic internet check and download paths. | Adds HTTPS + DNS fallback internet detection, threaded downloads with retries, clearer error messages, and safer fallback checks. |
| Cross-platform paths | Some Windows-hard-coded path fragments. | Uses a shared cross-platform `join_path()` helper and `os.sep`-safe joins across the generator and helper components; includes Linux fixes and macOS/Darwin branches for path redaction and launcher detection. |
| Packaging and launchers | Source tree plus basic build scripts. | Adds preset folders, Windows `.cfg`/`.exe` launchers, `bat/` profiles, `post_build/` packaging, helper tools and `top_owners_ids.txt`. |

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
| `-de`, `-cve` | Customize the `_DEFAULT` preset folders and use `-def1`…`-def5` |

Unchanged switches: `-cdx`, `-anon`, `-name`, `-skip_ach`, `-skip_con`, `-skip_inv`.  
New switches: `-cdx_sc`, `-cdx_all`, `-rne`, `-rne_steak`, `-rne_sc`, `-rne_all`, `-tenoke` / `-tnk`, `-onlinefix`, `-ali213`, `-creamapi`, `-smokeapi`, `-smoke`, `-smoke_all`, `-emu_all`, `-scx`, `-find`, `-def2`…`-def5`, `-rel_out`, `-rel_raw`.

## Requirements

- **Python 3.12+** when running from source or building (`generate_emu_config_old/requirements.txt`).
- A **Steam account** for full data; anonymous mode (`-anon`) has limited access.
- Internet connection. The generator checks HTTPS connectivity and falls back to DNS reachability.
- Windows, Linux, or macOS for Python path handling. Build scripts/workflows are provided for Windows and Linux; a macOS build pipeline is not included yet.

## Quick start

From `generate_emu_config_old/` after installing requirements:

```bash
python generate_emu_config.py 480
python generate_emu_config.py -img -scr -vids_max -scx -emu_all -acw -clr 421050 480
```

Run with no arguments to print the full switch list:

```bash
python generate_emu_config.py
```

See [generate_emu_config_old/README.md](./generate_emu_config_old/README.md) for:
- authentication via `my_login.txt`, environment variables and `-tok`
- `top_owners_ids.txt` / `top_owners_ids.html` usage
- all switches, presets and output folders
- generated config defaults and interface-override behavior
- build instructions for Windows and Linux

## Building from source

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

Build outputs are placed in `generate_emu_config_old/bin/win` or `bin/linux`. GitHub Actions workflows also build Windows and Linux packages.

## Credits

- Original `generate_emu_config` and Goldberg emulator work: Mr_Goldberg and contributors.
- Upstream tools repository: [Detanup01/gbe_fork_tools](https://github.com/Detanup01/gbe_fork_tools).
- Windows icon by [FroyoShark](https://www.iconarchive.com/artist/froyoshark.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- See [LICENSE](./LICENSE) and component-specific license files for details.
