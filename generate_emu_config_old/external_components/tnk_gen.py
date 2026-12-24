import os
from steam_id_converter.SteamID import (
    SteamID
)
from external_components.path_utils import join_path


def _quote(value) -> str:
    text = str(value)
    text = text.replace("\\", "\\\\").replace('"', '\\"')
    text = text.replace("\r", " ").replace("\n", " ")
    return f'"{text}"'


def _localized_lines(values, default_language: str) -> list[str]:
    if not values:
        return []

    if isinstance(values, dict):
        items = values.items()
    else:
        items = ((default_language, values),)

    lines = []
    for language, text in items:
        if text is None:
            continue
        language = str(language).strip()
        text = str(text)
        if not language or not text:
            continue
        lines.append(f"{language} = {_quote(text)}")
    return lines


def _hidden_value(value) -> int:
    if isinstance(value, bool):
        return 1 if value else 0
    try:
        return 1 if int(value) else 0
    except (TypeError, ValueError):
        return 1 if str(value).strip().lower() in ("1", "true", "yes") else 0


def generate_tnk_ini(
    base_out_dir: str,
    appid: int,
    accountid: int,
    username: str,
    language: str,
    dlc: list[tuple[int, str]],
    achs: list[dict],
    country: str = "US",
    overlay: bool = False) -> None:

    out_dir = join_path(base_out_dir, "steam_misc", "extra_crk", "TENOKE")
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    tenoke_ini_path = join_path(out_dir, "tenoke.ini")
    print(f"[ ] Generating TENOKE config --- writing {os.path.join('<OUT_DIR>', 'steam_misc', 'extra_crk', 'TENOKE', 'tenoke.ini')}")
    print(f"[ ] __ copy tenoke.ini next to the game's steam_api64.dll (for example <Game>_Data\\Plugins\\x86_64)")

    steam_id = SteamID(accountid)
    steam32_id = int(steam_id.get_steam32_id())

    lines: list[str] = [
        "[TENOKE]",
        f"id = {appid}",
        f"user = {_quote(username)}",
        f"account = 0x{steam32_id:x}",
        "universe = 1",
        "account_type = 1",
        f"language = {_quote(language)}",
        f"country = {_quote(str(country).strip() or 'US')}",
        f"overlay = {'true' if overlay else 'false'}",
        "",
        "[DLC]",
    ]

    for dlc_id, dlc_name in dlc:
        lines.append(f"{dlc_id} = {_quote(dlc_name)}")
    lines.append("")

    valid_achievements = [ach for ach in achs if str(ach.get("name", "")).strip()]

    for ach in valid_achievements:
        api_name = str(ach["name"]).strip()
        lines.append(f"[ACHIEVEMENTS.{api_name}]")

        icon = ach.get("icon") or ach.get("icon_url")
        if icon:
            lines.append(f"icon = {_quote(icon)}")

        icon_gray = ach.get("icon_gray") or ach.get("icongray")
        if icon_gray:
            lines.append(f"icon_gray = {_quote(icon_gray)}")

        lines.append(f'hidden = "{_hidden_value(ach.get("hidden", 0))}"')
        lines.append("")

    for ach in valid_achievements:
        api_name = str(ach["name"]).strip()

        name_lines = _localized_lines(ach.get("displayName"), language)
        if name_lines:
            lines.append(f"[ACHIEVEMENTS.{api_name}.name]")
            lines.extend(name_lines)
            lines.append("")

        desc_lines = _localized_lines(ach.get("description"), language)
        if desc_lines:
            lines.append(f"[ACHIEVEMENTS.{api_name}.desc]")
            lines.extend(desc_lines)
            lines.append("")

    content = "\n".join(lines).rstrip() + "\n"
    with open(tenoke_ini_path, "wt", encoding="utf-8") as f:
        f.write(content)
