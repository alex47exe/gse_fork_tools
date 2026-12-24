import os
from typing import Optional
from external_components.path_utils import join_path


def _clean(value) -> str:
    return str(value).replace("\r", " ").replace("\n", " ").strip()


def _localized(value, language: str) -> str:
    if value is None:
        return ""
    if not isinstance(value, dict):
        return _clean(value)

    lang = _clean(language).lower()
    lookup = {_clean(key).lower(): item for key, item in value.items()}
    for key in (lang, "english", "en"):
        if key and key in lookup:
            return _clean(lookup[key])
    if lookup:
        return _clean(next(iter(lookup.values())))
    return ""


def generate_onlinefix_ini(
    base_out_dir: str,
    appid: int,
    language: str,
    dlc: list[tuple[int, str]],
    achs: list[dict],
    hashes: Optional[dict[str, str]] = None,
    fake_app_id: int = 480,
    unlock_all_dlc: bool = False) -> None:

    out_rel = ("steam_misc", "extra_crk", "OnlineFix", "OnlineFix.ini")
    onlinefix_ini_path = join_path(base_out_dir, *out_rel)
    out_dir = os.path.dirname(onlinefix_ini_path)
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    print(f"[ ] Generating OnlineFix config --- writing {os.path.join('<OUT_DIR>', *out_rel)}")
    print(f"[ ] __ copy OnlineFix.ini into the game folder beside the OnlineFix DLL")

    lines: list[str] = [
        "[Main]",
        f"RealAppId={appid}",
        f"FakeAppId={fake_app_id}",
        f"Language={_clean(language) or 'english'}",
        "BuildId=0",
        "InstallDir=",
        f"UnlockAllDLC={'true' if unlock_all_dlc else 'false'}",
        "",
        "[Misc]",
        "ExtraProtection=false",
        "PhotonIntegration=false",
        "EmulateTicket=false",
        "SteamRemotePlay=false",
        "",
        "[Interfaces]",
        "Apps=true",
        "User=true",
        "Utils=true",
        "Storage=true",
        "UserStats=true",
        "Friends=true",
        "UGC=true",
        "Inventory=true",
        "AppTicket=true",
    ]

    achievement_lines = []
    for ach in achs:
        api_name = _clean(ach.get("name", ""))
        if not api_name:
            continue
        display_name = _localized(ach.get("displayName"), language) or api_name
        achievement_lines.append(f"{api_name}={display_name}")

    if achievement_lines:
        lines.extend(("", "[Achievements]"))
        lines.extend(achievement_lines)

    if dlc:
        lines.extend(("", "[DLC]"))
        for dlc_id, dlc_name in dlc:
            lines.append(f"{dlc_id}={_clean(dlc_name)}")

    if hashes:
        lines.extend(("", "[Hashes]"))
        for key, value in hashes.items():
            lines.append(f"{_clean(key)}={_clean(value)}")
    else:
        print("[ ] __ OnlineFix [Hashes] omitted: its values are game-specific; preserve them from an existing OnlineFix.ini if needed")

    content = "\n".join(lines).rstrip() + "\n"
    with open(onlinefix_ini_path, "wt", encoding="utf-8") as f:
        f.write(content)
