import os
from external_components.path_utils import join_path


def _clean(value) -> str:
    return str(value).replace("\r", " ").replace("\n", " ").strip()


def generate_ali213_ini(
    base_out_dir: str,
    appid: int,
    username: str,
    language: str,
    dlc: list[tuple[int, str]],
    block_network: bool = True,
    redirect_files: bool = True) -> None:

    out_rel = ("steam_misc", "extra_crk", "ALI213", "SteamConfig.ini")
    ali213_ini_path = join_path(base_out_dir, *out_rel)
    out_dir = os.path.dirname(ali213_ini_path)
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    print(f"[ ] Generating ALI213 config --- writing {os.path.join('<OUT_DIR>', *out_rel)}")
    print(f"[ ] __ copy SteamConfig.ini into the game folder beside steam_api.dll/steam_api64.dll")

    lines: list[str] = [
        "[Settings]",
        f"; The Game AppID (https://store.steampowered.com/app/{appid}/)",
        f"AppID = {appid}",
        "",
        "; Source steam_api(64).dll version (optional)",
        "API =",
        "",
        "; Player name you'll have in-game",
        f"PlayerName = {_clean(username) or 'VALVE'}",
        "",
        "; Game Language",
        f"Language = {_clean(language) or 'english'}",
        "",
        "; Save types: 0=VALVE(game dir), 1=VALVE(my documents), 4=RELOADED,",
        "; 5=SKIDROW, 6=FLT, 7=CODEX(3.0.4+), 8=CODEX(1.0.0.0+)",
        "SaveType = 0",
        "",
        "UnLockListedDLCOnly=1",
        "",
        "[DLC]",
        "; To unlock a DLC, use this format: AppID = DLC Name",
    ]

    for dlc_id, dlc_name in dlc:
        lines.append(f"{dlc_id} = {_clean(dlc_name)}")

    lines.extend((
        "",
        "[Option]",
        "; Block network connections made by the game",
        f"FullBlockNetwork={'1' if block_network else '0'}",
        "",
        "; Redirect file handles to .valve",
        f"FileRedirectCheck={'1' if redirect_files else '0'}",
        "",
        "; DECRYPT_STEAM_STUB: 1=steam_api, 2=SteamClient, 0=disabled",
        "DECRYPT_STEAM_STUB=0",
    ))

    content = "\n".join(lines).rstrip() + "\n"
    with open(ali213_ini_path, "wt", encoding="utf-8") as f:
        f.write(content)
