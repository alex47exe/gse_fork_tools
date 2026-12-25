import vdf
import sys
import os
import json
import copy
import traceback

STAT_TYPE_INT = '1'
STAT_TYPE_FLOAT = '2'
STAT_TYPE_AVGRATE = '3'
STAT_TYPE_BITS = '4'
STAT_TYPE_GROUP_ACHIEVEMENTS = '5'

_SCHEMA_TYPE_BY_ID = {
    1: 'INT',
    2: 'FLOAT',
    3: 'AVGRATE',
    4: 'ACHIEVEMENTS',
    5: 'GROUPACHIEVEMENTS',
}
_SCHEMA_TYPE_BY_NAME = {v: v for v in _SCHEMA_TYPE_BY_ID.values()}
_SCHEMA_TYPE_MAP = {}
for _id, _name in _SCHEMA_TYPE_BY_ID.items():
    _SCHEMA_TYPE_MAP[_id] = _name
    _SCHEMA_TYPE_MAP[str(_id)] = _name


def _schema_stat_type(stat: dict) -> str:
    for key in ('type', 'type_int'):
        raw = stat.get(key)
        if isinstance(raw, str):
            value = raw.strip().upper()
            if value in _SCHEMA_TYPE_BY_NAME:
                return _SCHEMA_TYPE_BY_NAME[value]
            if value in _SCHEMA_TYPE_MAP:
                return _SCHEMA_TYPE_MAP[value]
        elif isinstance(raw, int) and not isinstance(raw, bool):
            mapped = _SCHEMA_TYPE_MAP.get(raw)
            if mapped:
                return mapped
    raw = stat.get('type', '')
    return raw.strip().upper() if isinstance(raw, str) else ''


def _as_int(value, fallback: int = 0) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return fallback


def generate_steamhunters_groups(appid: int, config_directory: str) -> bool:
    """Fetch raw SteamHunters achievement groups and write pretty-printed JSON."""
    import urllib.request

    url = f"https://steamhunters.com/api/GetAchievementGroups/v1?appid={appid}"
    req = urllib.request.Request(url, headers={
        "Accept": "application/json",
        "X-Requested-With": "Steam",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/89.0.142.86 Safari/537.36",
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))
    except Exception as e:
        print(f"[?] Couldn't retrieve SteamHunters groups for appid {appid}: {e}")
        return False

    groups = data.get("groups") if isinstance(data, dict) else None
    if not isinstance(groups, list) or not groups:
        print(f"[?] No SteamHunters achievement groups for appid {appid}")
        return False

    if not os.path.exists(config_directory):
        os.makedirs(config_directory)
    out_path = os.path.join(config_directory, "achievements.sh.json")
    with open(out_path, 'wt', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')
    print(f"[+] Found {len(groups)} SteamHunters achievement group(s) --- writing to <OUT_DIR>\\steam_settings\\achievements.sh.json")
    return True


def generate_stats_achievements(
        schema, config_directory
    ) -> tuple[list[dict], list[dict], bool, bool]:
    schema = vdf.binary_loads(schema)
    # print(schema)
    achievements_out : list[dict] = []
    stats_out : list[dict] = []
    groups_out : list[dict] = []
    schema_appid = next(iter(schema), None)

    for appid in schema:
        sch = schema[appid]
        stat_info = sch.get('stats', {})
        group_members: dict[str, list[str]] = {}
        for s in stat_info:
            stat = stat_info[s]
            gtype = _schema_stat_type(stat)
            if gtype in ('ACHIEVEMENTS', 'GROUPACHIEVEMENTS'):
                achs = stat.get('bits', {})
                for ach_num in achs:
                    out = {}
                    ach = achs[ach_num]
                    out['hidden'] = 0
                    display = ach.get('display', {})
                    if isinstance(display, dict):
                        for x in display:
                            value = display[x]
                            if f'{x}'.lower() == 'name':
                                x = 'displayName'
                                if isinstance(value, dict):
                                    value = {k: str(v) for k, v in value.items()}
                                else:
                                    value = str(value)
                            elif f'{x}'.lower() == 'desc':
                                x = 'description'
                                if isinstance(value, dict):
                                    value = {k: str(v) for k, v in value.items()}
                                else:
                                    value = str(value)
                            elif x == 'Hidden' or f'{x}'.lower() == 'hidden':
                                x = 'hidden'
                                try:
                                    value = int(value)
                                except Exception:
                                    pass
                            out[x] = value
                    out.setdefault('displayName', '')
                    out.setdefault('description', '')
                    out['name'] = ach['name']
                    out['_group'] = str(s)
                    out['_bit'] = str(ach_num)
                    if 'groupid' in ach:
                        group_members.setdefault(str(ach['groupid']), []).append(ach['name'])
                    if 'progress' in ach and isinstance(ach['progress'], dict):
                        progress = copy.deepcopy(ach['progress'])
                        if 'min_val' in progress:
                            progress['min_val'] = str(progress['min_val'])
                        if 'max_val' in progress:
                            progress['max_val'] = str(progress['max_val'])
                        value_node = progress.get('value')
                        if isinstance(value_node, dict):
                            value_node.setdefault('operation', 'statvalue')
                        out['progress'] = progress
                    achievements_out += [out]
            else:
                out = {}
                out['default'] = '0'
                out['global'] = '0'
                out['name'] = stat.get('name', 'stat_%s' % s)
                out['_group'] = str(s)
                if 'min' in stat:
                    out['min'] = stat['min']
                if gtype == 'INT':
                    out['type'] = 'int'
                elif gtype == 'FLOAT':
                    out['type'] = 'float'
                elif gtype == 'AVGRATE':
                    out['type'] = 'avgrate'
                if 'Default' in stat:
                    out['default'] = stat['Default']
                elif 'default' in stat:
                    out['default'] = stat['default']

                stats_out += [out]

            # print(stat_info[s])

        groups_node = sch.get('groups', {})
        if isinstance(groups_node, dict):
            for gid, gval in groups_node.items():
                if not isinstance(gval, dict):
                    continue
                entry = {
                    'groupid': str(gid),
                    'name': gval.get('name', ''),
                    'order': _as_int(gval.get('order', gid if str(gid).isdigit() else 0), 0),
                    'achievementApiNames': group_members.get(str(gid), []),
                }
                if 'dlcappid' in gval:
                    dlc_appid = _as_int(gval['dlcappid'], 0)
                    if dlc_appid > 0:
                        entry['dlcappid'] = dlc_appid
                groups_out.append(entry)

    def _group_sort_key(group: dict):
        gid = group['groupid']
        if gid.isdigit():
            return (group.get('order', 0), 0, int(gid))
        return (group.get('order', 0), 1, gid)

    groups_out.sort(key=_group_sort_key)
    copy_default_unlocked_img = False
    copy_default_locked_img = False
    output_ach = copy.deepcopy(achievements_out)
    for out_ach in output_ach:
        icon = out_ach.get("icon", None)
        if icon:
            icon = f"{icon}"
            out_ach["icon"] = icon if icon.startswith("img/") else f"img/{icon}"
        else:
            out_ach["icon"] = r'img/steam_default_icon_unlocked.jpg'
            copy_default_unlocked_img = True

        icon_gray = out_ach.get("icon_gray", None) or out_ach.get("icongray", None)
        if icon_gray:
            icon_gray = f"{icon_gray}"
            out_ach["icon_gray"] = icon_gray if icon_gray.startswith("img/") else f"img/{icon_gray}"
            out_ach.pop("icongray", None)
        else:
            out_ach["icon_gray"] = r'img/steam_default_icon_locked.jpg'
            copy_default_locked_img = True

    output_stats : list[str] = []
    for s in stats_out:
        default_num = 0
        global_num = 0
        if f"{s['type']}".lower() == 'int':
            try:
                default_num = int(s['default'])
                global_num = int(s['global'])
            except ValueError:
                try:
                    default_num = int(float(s['default']))
                    global_num = int(float(s['global']))
                except ValueError:
                    # we set this to min if someone is failed to set to a fucking int value. and after this and still throwing error I gonna throw the dev out of the windows whoever misstyped that!!!
                    # fixes 282800 | STAT_OJ46_C12 (<---THIS ONE)
                    if 'min' in s:
                        default_num = int(s['min'])
                    else:
                        raise ValueError('min not exist in (s) and no way to get the data. please report with the appid')
        else:
            default_num = float(s['default'])
            global_num = float(s['global'])

        s['default']=f"{default_num}"
        s['global']=f"{global_num}"
        if 'min' in s: 
            del s['min']
    output_stats = copy.deepcopy(stats_out)

    # print(output_ach)
    # print(output_stats)

    if not os.path.exists(config_directory):
        os.makedirs(config_directory)

    if output_ach:
        with open(os.path.join(config_directory, "achievements.json"), 'wt', encoding='utf-8') as f:
            json.dump(output_ach, f, indent=2, ensure_ascii=False)

    if output_stats:
        with open(os.path.join(config_directory, "stats.json"), 'wt', encoding='utf-8') as f:
            json.dump(output_stats, f, indent=2, ensure_ascii=False)
            print(f"[ ] Found {len(output_stats)} stats --- writing to <OUT_DIR>\\steam_settings\\stats.json'")
    else:
        print(f"[?] No stats found - skip creating <OUT_DIR>\\steam_settings\\stats.json")

    sets_path = os.path.join(config_directory, "achievements.sets.json")
    sh_path = os.path.join(config_directory, "achievements.sh.json")
    if groups_out:
        with open(sets_path, 'wt', encoding='utf-8') as f:
            json.dump(groups_out, f, indent=2, ensure_ascii=False)
            f.write('\n')
        print(f"[+] Found {len(groups_out)} native achievement group(s) --- writing to <OUT_DIR>\\steam_settings\\achievements.sets.json")
        if os.path.exists(sh_path):
            os.remove(sh_path)
    else:
        if os.path.exists(sets_path):
            os.remove(sets_path)
        if schema_appid is not None and str(schema_appid).isdigit():
            generate_steamhunters_groups(int(schema_appid), config_directory)

    return (achievements_out, stats_out,
            copy_default_unlocked_img, copy_default_locked_img)

def help():
    exe_name = os.path.basename(sys.argv[0])
    print(f"\nUsage: {exe_name} UserGameStatsSchema_480.bin [UserGameStatsSchema_2370.bin] ... ")
    print(f" Example: {exe_name} UserGameStatsSchema_480.bin")
    print(f" Example: {exe_name} UserGameStatsSchema_480.bin UserGameStatsSchema_2370.bin")
    print("\nAt least 1 .bin file must be provided\n")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        help()
        sys.exit(1)

    for bin_file in sys.argv[1:]:
        try:
            print(f"[ ] Parsing schema file '{bin_file}'")
            schema: bytes = b''
            with open(bin_file, 'rb') as f:
                schema = f.read()
            if schema:
                filename = os.path.basename(bin_file)
                outdir = os.path.join(f"{filename}_output", "steam_settings")
                print(f"[ ] __ output dir: '{outdir}'")
                generate_stats_achievements(schema, outdir)
            else:
                print("[X] Couldn't load file", file=sys.stderr)
            
            print('**********************************\n')
        except Exception as e:
            print("Unexpected error:")
            print(e)
            print("-----------------------")
            for line in traceback.format_exception(e):
                print(line)
            print("-----------------------")
        
    sys.exit(0)
