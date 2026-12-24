import os
from typing import Optional
from external_components.path_utils import join_path


def _clean(value) -> str:
    return str(value).replace("\r", " ").replace("\n", " ").strip()


def generate_creamapi_ini(
    base_out_dir: str,
    appid: int,
    language: str,
    dlc: list[tuple[int, str]],
    unlock_all: Optional[bool] = None) -> None:

    out_rel = ("steam_misc", "extra_crk", "CreamAPI", "cream_api.ini")
    creamapi_ini_path = join_path(base_out_dir, *out_rel)
    out_dir = os.path.dirname(creamapi_ini_path)
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    print(f"[ ] Generating CreamAPI config --- writing {os.path.join('<OUT_DIR>', *out_rel)}")
    print(f"[ ] __ copy cream_api.ini into the game folder; keep a backup of the original steam_api(64).dll as steam_api_o.dll/steam_api64_o.dll")
    print(f"[ ] __ CreamAPI is a DLC unlocker proxy and requires the original Steam API, not a standalone offline emulator")

    if unlock_all is None:
        unlock_all = not dlc

    lines: list[str] = [
        "[steam]",
        f"appid = {appid}",
        f"language = {_clean(language) or 'english'}",
        f"unlockall = {'true' if unlock_all else 'false'}",
        "orgapi = steam_api_o.dll",
        "orgapi64 = steam_api64_o.dll",
        "extraprotection = false",
        "forceoffline = false",
        ";lowviolence = true",
        ";purchasetimestamp = 0",
        "",
        "[steam_misc]",
        "disableuserinterface = false",
        "",
        "[dlc]",
        "; Format: <dlc_id> = <dlc_description>",
    ]

    for dlc_id, dlc_name in dlc:
        lines.append(f"{dlc_id} = {_clean(dlc_name)}")

    content = "\n".join(lines).rstrip() + "\n"
    with open(creamapi_ini_path, "wt", encoding="utf-8") as f:
        f.write(content)
