# generate_emu_config_old

`generate_emu_config` is the command-line tool that generates a complete `steam_settings` folder and supporting metadata for a GSE/Goldberg Steam emulator setup.

This is the improved fork of [Detanup01/gbe_fork_tools](https://github.com/Detanup01/gbe_fork_tools). See the [root README](../Readme.md) for a comparison with upstream.

## Requirements

- Python 3.12+ when running from source or building
- A Steam account for full data access. Anonymous login (`-anon`) is supported but has limited access to Steam data.
- An Internet connection. Connectivity is checked over HTTPS with a DNS fallback.
- Dependencies from [`requirements.txt`](./requirements.txt)

## Usage

```bash
generate_emu_config [switches] <appid 1> [appid 2] ...
```

Run with no arguments to print the current switch list:

```bash
python generate_emu_config.py
```

Examples:

```bash
# minimal config for one app
generate_emu_config 480

# one app with extra media, market items, CODEX/RUNE configs and Achievement Watcher schemas
generate_emu_config -img -scr -vids_max -scx -cdx -rne -acw -clr 421050

# batch generation using the default preset
generate_emu_config -img -scr -vids_low -scx -acw 421050 480
```

## Switches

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
| `-cdx` | Generate a `steam_emu.ini` for the CODEX Steam emu under `steam_misc/extra_crk/CODEX/`. |
| `-rne` | Generate a `steam_emu.ini` for the RUNE Steam emu under `steam_misc/extra_crk/RUNE/`. |
| `-acw` | Generate Achievement Watcher schemas for all supported languages and pack them into `steam_misc/extra_acw/extra_acw.zip`. |

### Skip content

| Switch | Description |
| --- | --- |
| `-skip_ach` | Skip downloading and generating achievements, stats and achievement images. |
| `-skip_con` | Skip downloading and generating controller configuration action sets. |
| `-skip_inv` | Skip downloading and generating inventory files. |
| `-skip_cld` | Skip parsing cloud-save directories. |

## Presets (`_DEFAULT`)

Generated configs start from complete commented templates instead of minimal fragments:

- `_DEFAULT/0` — shared base copied first. Contains the emulator version marker and helper tools.
- `_DEFAULT/<preset>` — complete preset selected with `-def1` … `-def5` (`_DEFAULT/1` is included and is the default).
- `_DEFAULT/<appid>` — optional per-app override copied last if the folder exists.

Folders are copied in the order `0` → selected preset → `<appid>`, so later files override earlier ones.

The bundled default preset includes:

- `steam_settings/configs.app.ini`
- `steam_settings/configs.main.ini`
- `steam_settings/configs.overlay.ini`
- `steam_settings/configs.user.ini`
- controller glyphs, fonts, overlay sounds and default avatars

To create your own preset, copy `_DEFAULT/1` to `_DEFAULT/2` (or another slot) and edit the files.

## Authentication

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

## `top_owners_ids.txt`

Achievement and stats data is queried using public Steam IDs in Steam64 format. A default list is built into the script and a sample list is included in this folder.

To extend it:

1. Open <https://steamladder.com/ladder/games/> in a browser.
2. Save the page as `top_owners_ids.html` beside the tool (HTML only).
3. The next run generates `top_owners_ids.txt` from the saved page automatically.

You can also create `top_owners_ids.txt` manually with one Steam64 ID per line. When you log in with a non-anonymous account, that account's ID is added to the top of the list.

## Output layout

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
        RUNE/steam_emu.ini
```

Some folders/files are created only when the corresponding switch is enabled or when Steam data is available.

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
| `steam_misc/extra_crk/` | CODEX / RUNE `steam_emu.ini` files |
| `steam_misc/app_scx/` | Steam Card Exchange images and INI metadata |
| `steam_misc/app_screens/`, `app_videos/` | Screenshots, thumbnails and videos |

## Cross-platform notes

- Path joins use `os.path` and the shared `join_path()` helper, so Windows-style path fragments work on Windows, Linux and macOS.
- Python code includes `Darwin` handling for path redaction and launcher detection.
- Build scripts and GitHub Actions workflows are included for Windows and Linux. There is no macOS build workflow in this repository yet; macOS users can run from Python source with the dependencies installed.

## Building from source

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

## Troubleshooting

- **Offline / no internet error:** the connection check tries HTTPS first and falls back to DNS servers `8.8.8.8` and `1.1.1.1`. Check proxy, VPN, firewall and DNS settings.
- **Steam login hangs or fails:** ensure outgoing access to Steam CM WebSocket port `443` is allowed. Legacy TCP CM ports `27017-27037` may also be checked by older network setups. Prefer a Steam Guard-protected account if you see repeated `client_id` errors.
- **No achievements found:** add an owner ID that owns the game to `top_owners_ids.txt`, or use a logged-in account that owns it.
- **Missing achievement images:** recent versions try multiple Steam CDN hosts and URL formats for each image. If an image is still missing, include the app ID and the missing file name in an issue report.
- **Regenerating cleanly:** use `-clr` with the default output mode. `-clr` is intentionally ignored with `-rel_raw`.

## Attributions and credits

- Original tool and Goldberg emulator work: Mr_Goldberg and contributors.
- Upstream tools repository: [Detanup01/gbe_fork_tools](https://github.com/Detanup01/gbe_fork_tools).
- Windows icon by [FroyoShark](https://www.iconarchive.com/artist/froyoshark.html), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- See the repository [`LICENSE`](../LICENSE) and component-specific license files for details.