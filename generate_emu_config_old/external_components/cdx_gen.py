import hashlib
import os
from typing import Iterable, Optional
from steam_id_converter.SteamID import (
    SteamID
)
from external_components.path_utils import join_path


def _crack_hash(filename: str) -> str:
    return hashlib.md5(filename.encode("utf-8")).hexdigest()[:16]


def _crack_entries(emulator: str, filenames: Iterable[str]) -> list[str]:
    emulator_hash = _crack_hash(emulator)
    return [f"{_crack_hash(filename)}={emulator_hash}" for filename in filenames]

__codex_ini = r'''###
###        ÜÛÛÛÛÛ   Ü
###      °ÛÛÛÛ ßÛÛ Û² ßßßÛÛÛÛÛÛÛÜ     ßßßßßÛÛ²ÛÛÜ     Ü²ÛÛÛß
###     ±ÛÛÛß   ±ÛÛß        ßßÛÛÛÛ°           ßÛÛÛ  ±ÛÛÛß
###    ²ÛÛÛ      ß         ÛÛ²  ßÛÛÛ±           °ÛÛ²ÛÛÛ
###   ²ÛÛÛ        ÜÛÛÛÛÛÜ  ÛÛÛ   ßÛÛÛ ÜÛÛÛÛÛÛÜ  ±ÛÛÛÛÛ
###   ÛÛÛ°     °ÛÛÛÛß  ßÛ² ÛÛÛ    ÛÛÛ²ÛÛ²  °ÛÛ  ÛÛÛ²ÛÛÛ
###   ±ÛÛÛ     ÛÛÛÛ°    ÛÛ ÛÛÛ   °ÛÛÛÛÛÛÛÛÛÛÛß ÛÛÛ± ±ÛÛÛ
###    °ÛÛÛÜ ÜÛÛß²ÛÛÜ ÜÛÛ ²ÛÛ   ÛÛÛ±ÛÛÛ°     ÜÛÛÛ°   °ÛÛÛÜ
###      ßÛÛÛÛÛß   ßÛÛÛ²ß  ÛÛß °ÛÛÛ°  ßÛÛÛÛÛÛÛ²Ûß       ß²ÛÛÜ
###                        ÜÛÛÛÛÛÛ±
###          ßßßÛÛ²ÜÜÜÜÜÛ²ÛÛÛ²ßß    
###
###
### Game data is stored at %SystemDrive%\Users\Public\Documents\Steam\CODEX\{cdx_id}
###

[Settings]
###
### Game identifier (http://store.steampowered.com/app/{cdx_id})
###
AppId={cdx_id}
###
### Steam Account ID, set it to 0 to get a random Account ID
###
AccountId={cdx_accountid}
### 
### Name of the current player
###
UserName={cdx_username}
###
### Language that will be used in the game
###
Language={cdx_language}
###
### Enable lobby mode
###
LobbyEnabled=1
###
### Lobby port to listen on
###
#LobbyPort=31183
###
### Enable/Disable Steam overlay
###
Overlays=1
###
### Set Steam connection to offline mode
###
Offline=0
###
SelfProtect=0
###

[Interfaces]
###
### Steam Client API interface versions
###
SteamAppDisableUpdate=
SteamAppList=
SteamApps=
SteamAppTicket=
SteamClient=
SteamController=
SteamFriends=
SteamGameCoordinator=
SteamGameServerStats=
SteamGameServer=
SteamGameStats=
SteamHTMLSurface=
SteamHTTP=
SteamInput=
SteamInventory=
SteamMasterServerUpdater=
SteamMatchGameSearch=
SteamMatchMakingServers=
SteamMatchMaking=
SteamMusic=
SteamMusicRemote=
SteamNetworkingMessages=
SteamNetworkingSocketsSerialized=
SteamNetworkingSockets=
SteamNetworkingUtils=
SteamNetworking=
SteamParentalSettings=
SteamParties=
SteamRemotePlay=
SteamRemoteStorage=
SteamScreenshots=
SteamTimeline=
SteamTV=
SteamUGC=
SteamUnifiedMessages=
SteamUserStats=
SteamUser=
SteamUtils=
SteamVideo=
###

[DLC]
###
### Automatically unlock all DLCs
###
DLCUnlockall=0
###
### Identifiers for DLCs
###
#ID=Name
{cdx_dlc_list}
###

[AchievementIcons]
###
### Bitmap Icons for Achievements
###
#halloween_8 Achieved=steam_settings\\img\\halloween_8.jpg
#halloween_8 Unachieved=steam_settings\\img\\unachieved\\halloween_8.jpg
{cdx_ach_list}
###

[HTTP]
###
### Locally cached HTTP requested files
###
#MD5 Hash of URL=Path to File
###

[Avatar]
###
### Bitmap Avatar files
###
### 32x32 Pixel
#Small=Path of Avatar32.bmp relative to this .ini
###
### 64x64 Pixel
#Medium=Path of Avatar64.bmp relative to this .ini
###
### 184x184 Pixel
#Large=Path of Avatar184.bmp relative to this .ini
###

[Crack]
{cdx_crack_list}

'''

__codex_steamclient_ini = r'''###
###        ÜÛÛÛÛÛ   Ü
###      °ÛÛÛÛ ßÛÛ Û² ßßßÛÛÛÛÛÛÛÜ     ßßßßßÛÛ²ÛÛÜ     Ü²ÛÛÛß
###     ±ÛÛÛß   ±ÛÛß        ßßÛÛÛÛ°           ßÛÛÛ  ±ÛÛÛß
###    ²ÛÛÛ      ß         ÛÛ²  ßÛÛÛ±           °ÛÛ²ÛÛÛ
###   ²ÛÛÛ        ÜÛÛÛÛÛÜ  ÛÛÛ   ßÛÛÛ ÜÛÛÛÛÛÛÜ  ±ÛÛÛÛÛ
###   ÛÛÛ°     °ÛÛÛÛß  ßÛ² ÛÛÛ    ÛÛÛ²ÛÛ²  °ÛÛ  ÛÛÛ²ÛÛÛ
###   ±ÛÛÛ     ÛÛÛÛ°    ÛÛ ÛÛÛ   °ÛÛÛÛÛÛÛÛÛÛÛß ÛÛÛ± ±ÛÛÛ
###    °ÛÛÛÜ ÜÛÛß²ÛÛÜ ÜÛÛ ²ÛÛ   ÛÛÛ±ÛÛÛ°     ÜÛÛÛ°   °ÛÛÛÜ
###      ßÛÛÛÛÛß   ßÛÛÛ²ß  ÛÛß °ÛÛÛ°  ßÛÛÛÛÛÛÛ²Ûß       ß²ÛÛÜ
###                        ÜÛÛÛÛÛÛ±
###          ßßßÛÛ²ÜÜÜÜÜÛ²ÛÛÛ²ßß    
###
###
### Game data is stored at %SystemDrive%\Users\Public\Documents\Steam\CODEX\{cdx_id}
###

[Settings]
###
### Game identifier (http://store.steampowered.com/app/{cdx_id})
###
AppId={cdx_id}
###
### Steam Account ID, set it to 0 to get a random Account ID
###
AccountId={cdx_accountid}
### 
### Name of the current player
###
UserName={cdx_username}
###
### Language that will be used in the game
###
Language={cdx_language}
###
### Enable lobby mode
###
LobbyEnabled=1
###
### Lobby port to listen on
###
#LobbyPort=31183
###
### Enable/Disable Steam overlay
###
Overlays=1
###
### Set Steam connection to offline mode
###
Offline=0
###

[Interfaces]
###
### Steam Client API interface versions
###
SteamAppDisableUpdate=
SteamAppList=
SteamApps=
SteamAppTicket=
SteamClient=
SteamController=
SteamFriends=
SteamGameCoordinator=
SteamGameServerStats=
SteamGameServer=
SteamGameStats=
SteamHTMLSurface=
SteamHTTP=
SteamInput=
SteamInventory=
SteamMasterServerUpdater=
SteamMatchGameSearch=
SteamMatchMakingServers=
SteamMatchMaking=
SteamMusic=
SteamMusicRemote=
SteamNetworkingMessages=
SteamNetworkingSocketsSerialized=
SteamNetworkingSockets=
SteamNetworkingUtils=
SteamNetworking=
SteamParentalSettings=
SteamParties=
SteamRemotePlay=
SteamRemoteStorage=
SteamScreenshots=
SteamTimeline=
SteamTV=
SteamUGC=
SteamUnifiedMessages=
SteamUserStats=
SteamUser=
SteamUtils=
SteamVideo=
###

[DLC]
###
### Automatically unlock all DLCs
###
DLCUnlockall=0
###
### Identifiers for DLCs
###
#ID=Name
{cdx_dlc_list}
###

[Crack]
{cdx_crack_list}

'''

__CODEX_CRACK_FILES = (
    "steam_emu.ini",
    "steam_api.cdx",
    "steam_api64.cdx",
)

def _normalize_cdx_profile(profile: str) -> str:
    normalized = (profile or "api").strip().lower().replace("-", "_")
    aliases = {
        "api": "api",
        "api_only": "api",
        "classic": "api",
        "steamclient": "steamclient",
        "steam_client": "steamclient",
        "sc": "steamclient",
    }
    if normalized not in aliases:
        raise ValueError(f"Unknown CODEX profile: {profile}")
    return aliases[normalized]

def generate_cdx_ini(
    base_out_dir : str,
    appid: int,
    accountid: int,
    username: str,
    language: str,
    dlc: list[tuple[int, str]],
    achs: list[dict],
    crack_files: Optional[Iterable[str]] = None,
    profile: str = "api") -> None:

    profile = _normalize_cdx_profile(profile)
    if profile == "api":
        out_rel = ("steam_misc", "extra_crk", "CODEX", "steam_emu.ini")
        template = __codex_ini
        profile_label = "CODEX API-only"
    else:
        out_rel = ("steam_misc", "extra_crk", "CODEX", "SteamClient", "steam_emu.ini")
        template = __codex_steamclient_ini
        profile_label = "CODEX SteamClient"

    codex_ini_path = join_path(base_out_dir, *out_rel)
    out_dir = os.path.dirname(codex_ini_path)
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    print(f"[ ] Generating {profile_label} config --- writing {os.path.join('<OUT_DIR>', *out_rel)}")
    print(f"[ ] __ if to be used, make sure it has the correct interface versions")

    dlc_list = [f"{d[0]}={d[1]}" for d in dlc]
    achs_list = []
    for ach in achs:
        icon = ach.get("icon", None)
        if icon:
            icon = f"steam_settings\\img\\{icon}"
        else:
            icon = 'steam_settings\\img\\steam_default_icon_unlocked.jpg'

        icon_gray = ach.get("icon_gray", None)
        if icon_gray:
            icon_gray = f"steam_settings\\img\\{icon_gray}"
        else:
            icon_gray = 'steam_settings\\img\\steam_default_icon_locked.jpg'

        icongray = ach.get("icongray", None)
        if icongray:
            icon_gray = f"steam_settings\\img\\{icongray}"

        achs_list.append(f'{ach["name"]} Achieved={icon}') # unlocked
        achs_list.append(f'{ach["name"]} Unachieved={icon_gray}') # locked

    steam_id = SteamID(accountid)
    if crack_files is None:
        crack_files = __CODEX_CRACK_FILES

    formatted_ini = template.format(
        cdx_id = appid,
        cdx_username = username,
        cdx_accountid = steam_id.get_steam32_id(),
        cdx_language = language,
        cdx_dlc_list = "\n".join(dlc_list),
        cdx_ach_list = "\n".join(achs_list),
        cdx_crack_list = "\n".join(_crack_entries("CODEX", crack_files))
    )
    
    with open(codex_ini_path, "wt", encoding='utf-8') as f:
        f.writelines(formatted_ini)
