import json
import os
from external_components.path_utils import join_path

__SMOKEAPI_SCHEMA = "https://raw.githubusercontent.com/acidicoala/SmokeAPI/refs/tags/v4.0.0/res/SmokeAPI.schema.json"


def _clean(value) -> str:
    return str(value).replace("\r", " ").replace("\n", " ").strip()


def _zon_quote(value) -> str:
    text = _clean(value)
    text = text.replace("\\", "\\\\").replace('"', '\\"').replace("\t", "\\t")
    return f'"{text}"'


def _normalize_smoke_profile(profile: str) -> str:
    normalized = (profile or "smokeapi").strip().lower().replace("-", "_")
    aliases = {
        "smokeapi": "smokeapi",
        "smoke_api": "smokeapi",
        "v4": "smokeapi",
        "json": "smokeapi",
        "legacy": "smokeapi",
        "smoke": "smoke",
        "v5": "smoke",
        "zon": "smoke",
        "current": "smoke",
    }
    if normalized not in aliases:
        raise ValueError(f"Unknown Smoke profile: {profile}")
    return aliases[normalized]


def _write_smokeapi_json(path: str, appid: int, dlc: list[tuple[int, str]], logging: bool) -> None:
    extra_dlcs = {}
    if dlc:
        extra_dlcs[str(appid)] = {
            "dlcs": {
                str(dlc_id): _clean(dlc_name)
                for dlc_id, dlc_name in dlc
            }
        }

    config = {
        "$schema": __SMOKEAPI_SCHEMA,
        "$version": 4,
        "logging": bool(logging),
        "log_steam_http": False,
        "default_app_status": "unlocked",
        "override_app_status": {},
        "override_dlc_status": {},
        "auto_inject_inventory": True,
        "extra_inventory_items": [],
        "extra_dlcs": extra_dlcs,
    }

    with open(path, "wt", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
        f.write("\n")


def _write_smoke_zon(path: str, appid: int, dlc: list[tuple[int, str]], logging: bool) -> None:
    lines: list[str] = [
        ".{",
        "    .version = 4,",
        f"    .logging = {'true' if logging else 'false'},",
        "    .default_app_status = .unlocked,",
        "    .auto_inject_inventory = true,",
        "    .override_app_status = .{},",
        "    .override_dlc_status = .{},",
    ]

    if dlc:
        lines.extend((
            "    .extra_dlcs = .{",
            "        .{",
            f"            .app_id = {appid},",
            "            .dlcs = .{",
        ))
        for dlc_id, dlc_name in dlc:
            lines.append(f"                .{{ .id = {dlc_id}, .name = {_zon_quote(dlc_name)} }},")
        lines.extend((
            "            },",
            "        },",
            "    },",
        ))
    else:
        lines.append("    .extra_dlcs = .{},")

    lines.extend((
        "    .extra_inventory_items = .{},",
        "}",
    ))

    with open(path, "wt", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def generate_smoke_config(
    base_out_dir: str,
    appid: int,
    dlc: list[tuple[int, str]],
    profile: str = "smokeapi",
    logging: bool = False) -> None:

    profile = _normalize_smoke_profile(profile)
    if profile == "smokeapi":
        out_rel = ("steam_misc", "extra_crk", "SmokeAPI", "SmokeAPI.config.json")
        profile_label = "SmokeAPI v4"
    else:
        out_rel = ("steam_misc", "extra_crk", "Smoke", "smoke.config.zon")
        profile_label = "Smoke v5"

    config_path = join_path(base_out_dir, *out_rel)
    out_dir = os.path.dirname(config_path)
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    print(f"[ ] Generating {profile_label} config --- writing {os.path.join('<OUT_DIR>', *out_rel)}")
    print(f"[ ] __ copy the config next to the SmokeAPI/smoke library (renamed proxy or injected DLL)")
    print(f"[ ] __ SmokeAPI/Smoke are DLC/inventory unlockers and require the original Steam API, not a standalone offline emulator")

    if profile == "smokeapi":
        _write_smokeapi_json(config_path, appid, dlc, logging)
    else:
        _write_smoke_zon(config_path, appid, dlc, logging)
