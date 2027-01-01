import re
from concurrent.futures import ThreadPoolExecutor
import brawlstats
import requests
from colorama import Fore, Back, init, Style
init(autoreset=True)
from datetime import datetime, timezone, timedelta
from settings import settings, brawltoolboxPY_version
import random
from tags_manager import display_control_panel

client = brawlstats.Client(settings["api_token"])

UNOFFICIAL_BASE = "https://api.BSInfoX.com"

def confirm_next(prompt):
    answer = input(prompt).strip().lower()
    return answer in ("", "y")

def fetch_unofficial(tag: str) -> dict:
    clean = tag.lstrip('#').upper()
    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/player/{clean}?lang={settings['apiLangGlobal']}&data=full",
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json().get("data", {})
            if not isinstance(data, dict):
                return {}

            stats = data.get("stats", {})
            legacy = data.get("legacy", {})
            player_id = data.get("id", {})
            if not isinstance(player_id, dict):
                player_id = {}
            scid = data.get("scid", {})
            if not isinstance(scid, dict):
                scid = {}
            battle_card = data.get("battleCard", {})
            favorite_brawler = battle_card.get("favoriteBrawler", {})

            brawlers = data.get("brawlers", [])
            normalized_brawlers = []
            for brawler in brawlers:
                if not isinstance(brawler, dict):
                    continue
                normalized_brawler = dict(brawler)
                normalized_brawler["mastery"] = brawler.get("masteryPoints")
                normalized_brawlers.append(normalized_brawler)
            total_mastery_points = sum(
                brawler.get("masteryPoints", 0)
                for brawler in normalized_brawlers
                if isinstance(brawler.get("masteryPoints"), (int, float))
            )

            normalized = dict(data)
            normalized["brawlers"] = normalized_brawlers
            normalized.update({
                "high_data": player_id.get("high"),
                "low_data": player_id.get("low"),
                "scid1": scid.get("scid"),
                "creationYear": stats.get("accountCreatedYear"),
                "playedHours": stats.get("playedHours"),
                "prestige": legacy.get("prestige"),
                "title": battle_card.get("titleId"),
                "famePoints": stats.get("fame"),
                "fameTierName": stats.get("fameTierName"),
                "masteryPoints": total_mastery_points,
                "legacyRanks": legacy.get("rank35BrawlerCount"),
                "challengeWins": stats.get("bestChallengeWins"),
                "highestWinStreak": stats.get("maxWinStreak"),
                "favouriteBrawler": favorite_brawler.get("id"),
                "recordRank": stats.get("recordLevel"),
                "recordPoints": stats.get("recordPoints"),
                "brawlPass": data.get("hasBrawlPass"),
                "seasonHighestTrophies": legacy.get("seasonHighestTrophies"),
                "highestBossFightLevel": legacy.get("highestBossFightLevel"),
                "highestRampageLevel": legacy.get("highestRampageLevel"),
                "highestPowerPlayPoints": legacy.get("highestPowerPlayPoints"),
                "highestPowerPlayRank": legacy.get("highestPowerPlayRank"),
                "highestSoloLeague": legacy.get("highestSoloLeague"),
                "highestTeamLeague": legacy.get("highestTeamLeague"),
                "highestClubLeague": legacy.get("highestClubLeague"),
            })
            return normalized
        else:
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для тега {clean}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса: {e}")
    return {}

def fetch_player_online(tag: str, lang: str = settings['apiLangGlobal']) -> dict:
    clean = tag.lstrip('#').upper()
    try:
        resp = requests.get(f"{UNOFFICIAL_BASE}/player_online/{clean}?lang={settings['apiLangGlobal']}", timeout=10)
        if resp.status_code == 200:
            response_data = resp.json()
            if not isinstance(response_data, dict):
                print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный ответ онлайн-статуса для тега {clean}")
                return {}
            data = response_data.get("data", {})
            if isinstance(data, dict):
                return data
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректные данные онлайн-статуса для тега {clean}")
        else:
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для онлайн-статуса тега {clean}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса онлайн-статуса: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON онлайн-статуса: {e}")
    return {}

def fetch_release_counts() -> dict:
    release_count_keys = (
        "releaseBrawlerCount",
        "releaseGadgetCount",
        "releaseStarPowerCount",
        "releaseHyperChargeCount",
        "releaseGearCount",
        "releaseBuffieCount",
    )
    try:
        resp = requests.get(f"{UNOFFICIAL_BASE}/game_info", params={"lang": "en"}, timeout=10)
        if resp.status_code != 200:
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для game_info")
            return {}

        game_info = resp.json()
        if not isinstance(game_info, dict):
            print(Fore.LIGHTBLACK_EX + "[BSInfoX API] Некорректный ответ game_info")
            return {}

        release_counts = {key: game_info.get(key) for key in release_count_keys}
        if any(isinstance(value, bool) or not isinstance(value, int) or value < 0
               for value in release_counts.values()):
            print(Fore.LIGHTBLACK_EX + "[BSInfoX API] Некорректные release counts в game_info")
            return {}
        return release_counts
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса game_info: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON game_info: {e}")
    return {}

def translate_title_id(title_id: int, lang: str = settings['apiLangGlobal']) -> tuple:
    if title_id is None:
        return "Неизвестно", "Неизвестно"
    try:
        resp = requests.get(f"{UNOFFICIAL_BASE}/title/{title_id}?lang={settings['apiLangGlobal']}", timeout=10)
        if resp.status_code == 200:
            title_data = resp.json().get("title", {})
            return title_data.get("name", "Неизвестно"), title_data.get("gradient", "Неизвестно")
            
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для title {title_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса title: {e}")
    return "Неизвестно", "Неизвестно"

def translate_name_color_argb(color_argb: str) -> str:
    if color_argb is None:
        return "Неизвестно"

    try:
        resp = requests.get(f"{UNOFFICIAL_BASE}/name_color", timeout=10)
        if resp.status_code == 200:
            name_colors = resp.json().get("nameColor", [])
            if isinstance(name_colors, list):
                for name_color in name_colors:
                    if (
                        isinstance(name_color, dict)
                        and isinstance(name_color.get("argb"), str)
                        and name_color["argb"].lower() == color_argb.lower()
                    ):
                        return name_color.get("gradient", "Неизвестно")
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Цвет имени ARGB {color_argb} не найден")
        else:
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для name_color")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса name_color: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON name_color: {e}")
    return "Неизвестно"

def translate_fav_brawler_id(favouriteBrawler: int, lang: str = settings['apiLangGlobal']) -> tuple:
    if favouriteBrawler is None:
        return "Неизвестно", "Неизвестно"
    try:
        resp = requests.get(f"{UNOFFICIAL_BASE}/brawlers/{favouriteBrawler}?lang={settings['apiLangGlobal']}&level=1", timeout=10)
        if resp.status_code == 200:
            brawler_data = resp.json().get("brawler", {})
            return brawler_data.get("name", "Неизвестно"), brawler_data.get("gradient", "Неизвестно")

        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для бравлера {favouriteBrawler}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса бравлера: {e}")
    return "Неизвестно", "Неизвестно"


def elo_color(elo):
    if not isinstance(elo, (int, float)):
        return Fore.WHITE
    ranges = [
        (1499,  Fore.WHITE),
        (2999,  Fore.LIGHTYELLOW_EX),
        (4499,  Fore.LIGHTCYAN_EX),
        (5999,  Fore.MAGENTA),
        (8249,  Fore.RED),
        (11249,  Fore.GREEN),
        (11250, Fore.BLACK),
        (80000, Fore.BLACK),
    ]
    for threshold, color in ranges:
        if elo <= threshold:
            return color
    return Fore.WHITE

def translate_fav_brawler_skin_id(favouriteBrawler: int, lang: str = settings['apiLangGlobal']) -> tuple:
    if favouriteBrawler is None:
        return "Неизвестно", "N/A"

    try:
        b = unofficial_brawlers_by_id.get(favouriteBrawler)
    except Exception:
        b = None

    if b:
        skin = b.get('skin') or (b.get('skins')[0] if isinstance(b.get('skins'), list) and b.get('skins') else None)
        if isinstance(skin, dict):
            return skin.get('name', 'Неизвестно'), skin.get('id', 'N/A')

    try:
        resp = requests.get(f"{UNOFFICIAL_BASE}/brawlers/{favouriteBrawler}?lang={settings['apiLangGlobal']}&level=1", timeout=10)
        if resp.status_code == 200:
            bdata = resp.json().get('brawler', {})
            skin = bdata.get('skin') or (bdata.get('skins')[0] if isinstance(bdata.get('skins'), list) and bdata.get('skins') else None)
            if isinstance(skin, dict):
                return skin.get('name', 'Неизвестно'), skin.get('id', 'N/A')
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для бравлера-скина {favouriteBrawler}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса бравлера-скина: {e}")

    return "Неизвестно", "N/A"


def translate_bc_pin_id(pin_id: int) -> str:
    if pin_id is None:
        return "Неизвестно"
    try:
        resp = requests.get(f"{UNOFFICIAL_BASE}/pins/{pin_id}", timeout=10)
        if resp.status_code == 200:
            pin_data = resp.json().get("pin", {})
            return pin_data.get("name", "Неизвестно")
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для pin {pin_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса pin: {e}")
    return "Неизвестно"


def translate_player_thumbnail_name(icon_id: int) -> str:
    if icon_id is None:
        return "Неизвестно"
    try:
        resp = requests.get(f"{UNOFFICIAL_BASE}/player_thumbnail/{icon_id}", timeout=10)
        if resp.status_code == 200:
            thumbnail_data = resp.json().get("playerThumbnail", {})
            return thumbnail_data.get("name", "Неизвестно")
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для иконки {icon_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса иконки: {e}")
    return "Неизвестно"


def translate_bc_frame(frameID: int) -> str:
    if frameID is None:
        return "Неизвестно"
    try:
        resp = requests.get(f"{UNOFFICIAL_BASE}/frame/{frameID}", timeout=10)
        if resp.status_code == 200:
            frame_data = resp.json().get("frame", {})
            name = frame_data.get("name", "Неизвестно")
            frame_type = frame_data.get("type", "Неизвестно")
            if name == "Неизвестно" and frame_type == "Неизвестно":
                return f"{frameID}"
            return f"{name} | {frame_type}"
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для frame {frameID}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса frame: {e}")
    return f"{frameID}"

translate_fav_brawler_id_skin = translate_fav_brawler_skin_id

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '============================================================================================================================================')
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                             ___          __ _ _     ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                             | _ \_ _ ___ / _(_) |___ ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                             |  _/ '_/ _ \  _| | / -_)    ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                             |_| |_| \___/_| |_|_\___|    ") 


print(Style.BRIGHT + Fore.LIGHTGREEN_EX + '                                                                   -  КОМАНДЫ  - \n')
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + "                    1. /stag" + Fore.WHITE + " - Использовать главный сохраненный тег" + Style.BRIGHT + Fore.LIGHTCYAN_EX + "                 2. /rtag" + Fore.WHITE + " - Сгенерировать случайный тег" + Fore.LIGHTBLACK_EX + " (Может не работать)\n")
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + "                    3. /ltag" + Fore.WHITE + " - Открыть панель управления тегами" + Style.BRIGHT + Fore.LIGHTCYAN_EX + "                     4. /find" + Fore.WHITE + " - Найти игроков по имени\n")

stag = settings["main_Saved_playerTAG"]

def generate_random_tag():
    allowed_chars = ['0', '2', '8', '9', 'P', 'Y', 'L', 'Q', 'G', 'R', 'J', 'C', 'U', 'V']
    tag_length = random.randint(9, 9)
    tag = ''.join(random.choice(allowed_chars) for _ in range(tag_length))
    return tag
print(Fore.LIGHTGREEN_EX + "┌")
player_tag_input = input(Fore.LIGHTGREEN_EX + "└> Введите Тег или используйте Команду: ")

if player_tag_input.lower() == '/rtag':
    player_tag_input = generate_random_tag()
    print(Fore.LIGHTGREEN_EX + f"Сгенерированный тег: {player_tag_input}")
elif player_tag_input.lower() == '/stag':
    if stag:
        player_tag_input = stag
        print(Fore.LIGHTGREEN_EX + f"Использован сохраненный тег: {player_tag_input}")
    else:
        print(Fore.LIGHTRED_EX + "Сохраненный тег не установлен")
        player_tag_input = input(Fore.LIGHTGREEN_EX + "Введите тег: ")
elif player_tag_input.lower() == '/ltag':
    selected_tag = display_control_panel("playerStats")
    if selected_tag:
        player_tag_input = selected_tag
        print(Fore.LIGHTGREEN_EX + f"Выбран тег: {player_tag_input}")
    else:
        print(Fore.LIGHTYELLOW_EX + "Панель закрыта без выбора")
        player_tag_input = input(Fore.LIGHTGREEN_EX + "Введите тег: ")
elif player_tag_input.lower() == '/find':

    search_name = input(Fore.LIGHTGREEN_EX + "Введите имя для поиска: ")
    search_limit = int(input(Fore.LIGHTGREEN_EX + "Введите лимит результатов поиска (по умолчанию 50): ") or 50)
    search_page = int(input(Fore.LIGHTGREEN_EX + "Введите страницу поиска (по умолчанию 1): ") or 1)
    print(Fore.CYAN + "\n ● Фильтры поиска: \n" + Fore.WHITE + " N: По Имени \n T: Кубки \n HT: Макс. кубки \n HR: Рекорд по Эло \n R: Текущее Эло \n")
    search_filter = (input(Fore.LIGHTGREEN_EX + "Введите фильтр поиска (по умолчанию N): ") or "N").upper()

    filter_mapping = {
        "N": "relevance",
        "T": "trophies",
        "HT": "highest_trophies",
        "HR": "highest_ranked",
        "R": "ranked",
    }


    print(Fore.LIGHTBLACK_EX + f"\nПоиск игроков с именем '{search_name}'...")
    try:
        if search_filter not in filter_mapping:
            print(Fore.LIGHTYELLOW_EX + f"Неизвестный фильтр '{search_filter}', используется поиск по имени.")
        search_response = requests.get(
            f"{UNOFFICIAL_BASE}/player/search",
            params={
                "query": search_name,
                "limit": search_limit,
                "page": search_page,
                "exact": "false",
                "exclude_exact": "false",
                "sort": filter_mapping.get(search_filter, "relevance"),
                "include_counts": "true",
            },
            timeout=10,
        )
        search_response.raise_for_status()
        search_data = search_response.json()
        if (
            not isinstance(search_data, dict)
            or not isinstance(search_data.get("results"), list)
            or any(not isinstance(player, dict) for player in search_data["results"])
        ):
            raise ValueError("Некорректный ответ поиска игроков")

        search_results = search_data["results"]
        if search_results:
            result_count = len(search_results)
            if result_count % 10 == 1 and result_count % 100 != 11:
                result_verb, player_form = "Найден", "игрок"
            elif result_count % 10 in (2, 3, 4) and result_count % 100 not in (12, 13, 14):
                result_verb, player_form = "Найдено", "игрока"
            else:
                result_verb, player_form = "Найдено", "игроков"
            print(Fore.LIGHTGREEN_EX + f"{result_verb} {result_count} {player_form}:")
            for player in search_results:
                print(
                    Fore.WHITE
                    + f" - Имя: {player.get('name', 'Неизвестно')}"
                    + f" | Тег: {player.get('tag', 'Неизвестно')}"
                    + f" | " + Fore.LIGHTYELLOW_EX + f"Кубки: {player.get('trophies', 'Неизвестно')}" + Fore.WHITE
                    + f" | Рекорд Эло: {elo_color(player.get('highestRankedPoints', 'Неизвестно'))}{player.get('highestRankedPoints', 'Неизвестно')}" + Fore.WHITE
                    + f" | Клуб: {player.get('clubName') or 'Нет клуба'}"
                )
        else:
            print(Fore.LIGHTYELLOW_EX + "Игроки не найдены.")
    except (requests.RequestException, ValueError) as e:
        print(Fore.LIGHTRED_EX + f"Ошибка при поиске игроков: {e}")
    player_tag_input = input(Fore.LIGHTGREEN_EX + "\nВведите тег: ")

print(Fore.LIGHTBLACK_EX + "API requests ▷ 2 APIs...", end=" ", flush=True)
with ThreadPoolExecutor(max_workers=4) as pool:
    fut_official   = pool.submit(client.get_profile, player_tag_input)
    fut_unofficial = pool.submit(fetch_unofficial,   player_tag_input)
    fut_online     = pool.submit(fetch_player_online, player_tag_input)
    fut_release_counts = pool.submit(fetch_release_counts)
    profile          = fut_official.result()    # brawlstats profile object
    unofficial_data  = fut_unofficial.result()
    online_data      = fut_online.result()
    release_counts   = fut_release_counts.result()
print(Fore.GREEN + "готово!\n")
unofficial_brawlers_by_id: dict[int, dict] = {
    b["id"]: b for b in unofficial_data.get("brawlers", [])
}

absolute_total_wins = profile.x3vs3_victories + profile.solo_victories + profile.duo_victories
absolute_total_SD = profile.solo_victories + profile.duo_victories
absolute_total_brawlers = release_counts.get("releaseBrawlerCount", len(profile.brawlers))
absolute_total_gears = release_counts.get("releaseGearCount", 0)

if unofficial_data:
    high_data = unofficial_data.get("high_data")
    low_data  = unofficial_data.get("low_data")
    scid1    = unofficial_data.get("scid1")
    local_botName = unofficial_data.get("localizeBotName")
    creation_year  = unofficial_data.get("creationYear")
    played_hours   = unofficial_data.get("playedHours")
    old_prestige       = unofficial_data.get("prestige")
    title_id       = unofficial_data.get("title")
    fame_points    = unofficial_data.get("famePoints")
    fame_tier_name = unofficial_data.get("fameTierName")
    mastery_pts    = unofficial_data.get("masteryPoints")
    legacy_ranks   = unofficial_data.get("legacyRanks")
    challenge_wins = unofficial_data.get("challengeWins")
    hw_streak      = unofficial_data.get("highestWinStreak")
    fav_brawler    = unofficial_data.get("favouriteBrawler")
    record_rank    = unofficial_data.get("recordRank")
    record_pts     = unofficial_data.get("recordPoints")
    brawlPassbought = unofficial_data.get("brawlPass")
    seasonHighestTrophies = unofficial_data.get("seasonHighestTrophies")
    highest_boss_fight_level = unofficial_data.get("highestBossFightLevel")
    highest_rampage_level = unofficial_data.get("highestRampageLevel")
    highest_power_play_points = unofficial_data.get("highestPowerPlayPoints")
    highest_power_play_rank = unofficial_data.get("highestPowerPlayRank")
    highest_solo_league = unofficial_data.get("highestSoloLeague")
    highest_team_league = unofficial_data.get("highestTeamLeague")
    highest_club_league = unofficial_data.get("highestClubLeague")

def fame_tier_custom(fame_points_ranges_custom):
    if not isinstance(fame_points_ranges_custom, (int, float)):
        return "Неизвестно", Fore.WHITE
    tiers = [
        (5999,  "ВСЕМИРНАЯ СЛАВА", Fore.WHITE),
        (15599, "ЛУННАЯ СЛАВА", Fore.LIGHTCYAN_EX),
        (29099, "МАРСИАНСКАЯ СЛАВА", Fore.LIGHTRED_EX),
        (53099, "САТУРНИАНСКАЯ СЛАВА", Fore.YELLOW),
        (89099, "СОЛНЕЧНАЯ СЛАВА", Fore.LIGHTYELLOW_EX),
        (149099, "МЕТЕОРИТНАЯ СЛАВА", Fore.BLACK),
        (299099, "ИНОПЛАНЕТНАЯ СЛАВА", Fore.GREEN),
        (10000000, "КОСМООПЕРНАЯ СЛАВА", Fore.MAGENTA),
    ]
    for threshold, fame_name, fame_color in tiers:
        if fame_points_ranges_custom <= threshold:
            return fame_name, fame_color
    return "Неизвестно", Fore.WHITE

_, fame_color = fame_tier_custom(fame_points)


def get_pve_level(pve_level):
    if pve_level is None:
        return "Неизвестно"
    
    pve_level_mapping = {
    0: "Обычный",
    1: "Сложный",
    2: "Эксперт",
    3: "Мастер",
    4: "Безумие",
    5: "Безумие II",
    6: "Безумие III",
    7: "Безумие IV",
    8: "Безумие V",
    9: "Безумие VI",
    10: "Безумие VII",
    11: "Безумие VIII",
    12: "Безумие IX",
    13: "Безумие X",
    14: "Безумие XI",
    15: "Безумие XII",
    16: "Безумие XIII",
    17: "Безумие XIV",
    18: "Безумие XV",
    19: "Безумие XVI",
    20: "Безумие XVI",
}
    return pve_level_mapping.get(pve_level, "Неизвестно")

def get_rank_name_legacy(rank_legacy):
    if rank_legacy is None:
        return "Неизвестно"
    
    rank_legacy_mapping = {
    1: "Бронза I",
    2: "Бронза II",
    3: "Бронза III",
    4: "Серебро I",
    5: "Серебро II",
    6: "Серебро III",
    7: "Золото I",
    8: "Золото II",
    9: "Золото III",
    10: "Алмаз I ",
    11: "Алмаз II",
    12: "Алмаз III",
    13: "Мифик. I",
    14: "Мифик. II",
    15: "Мифик. III",
    16: "Лега. I",
    17: "Лега. II",
    18: "Лега. III",
    19: "Мастер",
}
    return rank_legacy_mapping.get(rank_legacy, "Неизвестно")

def get_rank_name(rank_name):
    if rank_name is None:
        return "Неизвестно"
    
    rank_name_mapping = {
    1: "Бронза I",
    2: "Бронза II",
    3: "Бронза III",
    4: "Серебро I",
    5: "Серебро II",
    6: "Серебро III",
    7: "Золото I",
    8: "Золото II",
    9: "Золото III",
    10: "Алмаз I ",
    11: "Алмаз II",
    12: "Алмаз III",
    13: "Мифик. I",
    14: "Мифик. II",
    15: "Мифик. III",
    16: "Лега. I",
    17: "Лега. II",
    18: "Лега. III",
    19: "Мастер I",
    20: "Мастер II",
    21: "Мастер III",
    22: "ПРО Ранг"
}
    return rank_name_mapping.get(rank_name, "Неизвестно")

def get_records_color(record_rank):
    if record_rank is None:
        return Fore.WHITE
    
    records_mapping = {
        1: Fore.WHITE,
        2: Fore.WHITE,
        3: Fore.YELLOW,
        4: Fore.CYAN,
        5: Fore.MAGENTA,
        6: Fore.RED,
        7: Fore.LIGHTYELLOW_EX,
        8: Fore.LIGHTGREEN_EX,
        9: Fore.LIGHTRED_EX,  
        10: Fore.MAGENTA,
        11: Fore.MAGENTA,
        12: Fore.CYAN,
        
    }
    return records_mapping.get(record_rank, Fore.WHITE)

def get_old_rank_color(rank):
    old_rank_mapping = {
        1: Fore.WHITE,       # Bronze I
        2: Fore.WHITE,       # Bronze II
        3: Fore.WHITE,       # Bronze III
        4: Fore.CYAN,        # Silver I
        5: Fore.CYAN,        # Silver II
        6: Fore.CYAN,        # Silver III
        7: Fore.LIGHTYELLOW_EX,  # Gold I
        8: Fore.LIGHTYELLOW_EX,  # Gold II
        9: Fore.LIGHTYELLOW_EX,  # Gold III
        10: Fore.LIGHTCYAN_EX,   # Diamond I
        11: Fore.LIGHTCYAN_EX,   # Diamond II
        12: Fore.LIGHTCYAN_EX,   # Diamond III
        13: Fore.MAGENTA,         # Mythic I 
        14: Fore.MAGENTA,         # Mythic II
        15: Fore.MAGENTA,         # Mythic III
        16: Fore.RED,             # Legendary I
        17: Fore.RED,             # Legendary II
        18: Fore.RED,             # Legendary III
        19: Fore.YELLOW,          # Master
    }
    return old_rank_mapping.get(rank, Fore.WHITE)

record_color = get_records_color(record_rank)
highest_solo_league_color = get_old_rank_color(highest_solo_league)
highest_team_league_color = get_old_rank_color(highest_team_league)
highest_club_league_color = get_old_rank_color(highest_club_league)

def get_rank_color(rankedRank):
    if rankedRank is None:
        return Fore.WHITE
    
    rank_mapping = {
        1: Fore.WHITE,       # Bronze I
        2: Fore.WHITE,       # Bronze II
        3: Fore.WHITE,       # Bronze III
        4: Fore.CYAN,        # Silver I
        5: Fore.CYAN,        # Silver II
        6: Fore.CYAN,        # Silver III
        7: Fore.LIGHTYELLOW_EX,  # Gold I
        8: Fore.LIGHTYELLOW_EX,  # Gold II
        9: Fore.LIGHTYELLOW_EX,  # Gold III
        10: Fore.LIGHTCYAN_EX,   # Diamond I
        11: Fore.LIGHTCYAN_EX,   # Diamond II
        12: Fore.LIGHTCYAN_EX,   # Diamond III
        13: Fore.MAGENTA,         # Mythic I 
        14: Fore.MAGENTA,         # Mythic II
        15: Fore.MAGENTA,         # Mythic III
        16: Fore.RED,             # Legendary I
        17: Fore.RED,             # Legendary II
        18: Fore.RED,             # Legendary III
        19: Fore.GREEN,          # Master I
        20: Fore.GREEN,          # Master II
        21: Fore.GREEN,          # Masters III
        22: Fore.BLACK,           # Pro
    }
    return rank_mapping.get(rankedRank, Fore.WHITE)

#scid_display = "null" if scid1 is None else scid1
# SCID: {scid_display},

print(Style.BRIGHT + Fore.LIGHTBLACK_EX + "-----  Account ID Data -----")
print(Fore.LIGHTBLACK_EX + f"High: {high_data}, Low: {low_data} \nBot Name: {local_botName} \nPower Play PTS: {highest_power_play_points}, Rank: {highest_power_play_rank} \n")

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '----- ОСНОВНАЯ ИНФОРМАЦИЯ -----                                                     ----- ОЛД СТАТИСТИКА ----- ') 
max_win_streak = unofficial_data.get("stats", {}).get("maxWinStreak")
max_win_streak_brawler = unofficial_data.get("stats", {}).get("maxWinStreakBrawler")
if max_win_streak is not None and isinstance(max_win_streak_brawler, dict):
    max_win_streak_text = (
        Fore.WHITE + " ● Макс. винстрик: " + Fore.LIGHTYELLOW_EX
        + f"{max_win_streak_brawler.get('name', 'N/A')} - {max_win_streak}"
    )
else:
    max_win_streak_text = Fore.WHITE + " ● Макс. винстрик: " + Fore.WHITE + "N/A"

BSC_challange_comp = ""
if str(profile.isQualifiedFromChampionshipChallenge) == "False":
    BSC_challange_comp = Fore.LIGHTRED_EX + "Нет"
else:
    BSC_challange_comp = Fore.LIGHTGREEN_EX + "Да"

stats_rows = [
    (f"{profile.name}" + Fore.CYAN + f" | " + Fore.WHITE + f"{profile.tag}", Fore.WHITE, f"● Уровень: " + Fore.CYAN + f"{profile.exp_level} (Опыт: {profile.exp_points})"),
    (f" ● Цвет ника (ARGB): {profile.name_color}" + Fore.CYAN + f" | " + Fore.WHITE + f"{translate_name_color_argb(profile.name_color)}", Fore.WHITE, f"● Время за большого бойца: " + Fore.LIGHTCYAN_EX + f"{profile.bestTimeAsBigBrawler} сек."),
    (f" ● Сервер ID Иконки: {profile.icon.id}"  + Fore.CYAN + f" | " + Fore.WHITE + f"{translate_player_thumbnail_name(profile.icon.id)}", Fore.WHITE, f"● Старые Престижи: " + Fore.CYAN + f"{old_prestige}"),
    (f" ● Кубки: " + Fore.LIGHTYELLOW_EX + f"{profile.trophies} " + Fore.WHITE + "(Рекорд: " + Fore.LIGHTYELLOW_EX + f"{profile.highest_trophies}" + Fore.CYAN + " / " + Fore.WHITE + f"Рекорд по системе Max Tier: " + Fore.LIGHTYELLOW_EX + f"{seasonHighestTrophies}" + Fore.WHITE + ")", Fore.WHITE, f"● Старые 35-е Ранги: " + Fore.MAGENTA + f"{legacy_ranks}" + Fore.LIGHTBLACK_EX + f" [из 84]"),
    (f" ● Всего Престижей: " + Fore.MAGENTA + f"{profile.totalPrestigeLevel}", Fore.WHITE, f"● Очки Мастерства: " + Fore.LIGHTYELLOW_EX + f"{mastery_pts:,}"  + Fore.LIGHTBLACK_EX + f" [92 Бравлера * золото III это 2,297,600]"),
    (f" ● Рекорд побед в испытании BSC: " + Fore.LIGHTMAGENTA_EX + f"{challenge_wins} " + Fore.WHITE + f"(пройдено в этом месяце: {BSC_challange_comp}" + Fore.WHITE + ")", Fore.WHITE, f"● Высший уровень в Роборубке: " + Fore.GREEN + f"{get_pve_level(profile.bestRoboRumbleTime)}" + Fore.LIGHTBLACK_EX + f" [ID: {profile.bestRoboRumbleTime} из 20]"),
    (f" ● Год создания аккаунта: " + Fore.CYAN + f"{creation_year}", Fore.WHITE, ""),
    (f" ● Время в боях:" + Fore.CYAN + f" {played_hours:.1f} ч.", Fore.WHITE, ""),
    (f" ● Рекорды: "  + record_color + f"Ранг {record_rank}" + Fore.WHITE +" | " + record_color + f"{record_pts:,} очков", Fore.WHITE, ""),
    (
        f" ● Куплен ли Brawl Pass: "
        + (Fore.LIGHTRED_EX if int(brawlPassbought) == -1 else Fore.LIGHTGREEN_EX)
        + ("Нет" if int(brawlPassbought) == -1 else "Да")
        + Fore.WHITE + " " + Fore.LIGHTBLACK_EX
        + f"[ID: {brawlPassbought}]",
        Fore.WHITE,
        "",
    ),
    (f" ● Кредитов в Славе:" + fame_color + f" {fame_points:,}" + Fore.WHITE + f" (" + fame_color + f"{fame_tier_name or 'Неизвестно'}" + Fore.WHITE + f")", Fore.WHITE, ""),
    (max_win_streak_text, Fore.WHITE, ""),
    ("", Fore.WHITE, f"● Высший уровень Босс Файта: " + Fore.LIGHTRED_EX + f"{get_pve_level(highest_boss_fight_level)}" + Fore.LIGHTBLACK_EX + f" [ID: {highest_boss_fight_level} из 20]"),
    ("", Fore.WHITE, f"● Высший уровень Разгром Суперсити: " + Fore.LIGHTCYAN_EX + f"{get_pve_level(highest_rampage_level)}" + Fore.LIGHTBLACK_EX + f" [ID: {highest_rampage_level} из 20]"),
    ("", Fore.WHITE, f"● Высшая Одиночная Лига: " + highest_solo_league_color + f"{get_rank_name_legacy(highest_solo_league)}" + Fore.LIGHTBLACK_EX + f" [ID: {highest_solo_league} из 19]"),
    ("", Fore.WHITE, f"● Высшая Командная Лига: " + highest_team_league_color + f"{get_rank_name_legacy(highest_team_league)}" + Fore.LIGHTBLACK_EX + f" [ID: {highest_team_league} из 19]"),
    ("", Fore.WHITE, f"● Высшая Клубная Лига: " + highest_club_league_color + f"{get_rank_name_legacy(highest_club_league)}" + Fore.LIGHTBLACK_EX + f" [ID: {highest_club_league} из 19]"),
    
]

ansi_escape = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
basic_rows = []
legacy_rows = []
for left_text, right_color, right_text in stats_rows:
    if left_text:
        basic_rows.append(left_text if right_text else right_color + left_text)
    if right_text:
        legacy_rows.append(right_color + right_text)

stats_column = max(
    80,
    max(len(ansi_escape.sub("", row)) for row in basic_rows) + 2,
)
for row_index in range(max(len(basic_rows), len(legacy_rows))):
    left_text = basic_rows[row_index] if row_index < len(basic_rows) else ""
    right_text = legacy_rows[row_index] if row_index < len(legacy_rows) else ""
    if left_text and right_text:
        visible_left_width = len(ansi_escape.sub("", left_text))
        print(left_text + " " * (stats_column - visible_left_width) + right_text)
    elif left_text:
        print(left_text)
    elif right_text:
        print(" " * stats_column + right_text)


print(Style.BRIGHT + Fore.BLUE + '\n\n----- ПОБЕДЫ В РЕЖИМАХ -----')

print(Fore.CYAN + f" ● Победы 3 на 3: " + Fore.WHITE + f"{profile.x3vs3_victories}")
print(Fore.LIGHTGREEN_EX + f" ● Одиночные победы: " + Fore.WHITE + f"{profile.solo_victories}")
print(Fore.LIGHTGREEN_EX + f" ● Дуо ШД победы: " + Fore.WHITE + f"{profile.duo_victories}")
print(Fore.LIGHTGREEN_EX + f" ● ШД Победы целиком: " + Fore.WHITE + f"{absolute_total_SD}")
print(Fore.MAGENTA + f" ● Всего побед: " + Fore.WHITE + f"{absolute_total_wins}" + Fore.LIGHTBLACK_EX + f" [ШД + ТРИO]")

print(Style.BRIGHT + Fore.LIGHTCYAN_EX + '\n\n----- РАНГОВЫЙ БОЙ -----')

ranked_data = unofficial_data.get("ranked", {})
if not isinstance(ranked_data, dict):
    ranked_data = {}

current_rank = ranked_data.get("currentRank")
current_rank_color = get_rank_color(current_rank)
season_highest_rank = ranked_data.get("seasonHighestRank")
alltime_rank = ranked_data.get("highestRank")
alltime_rank_color = get_rank_color(alltime_rank)

print(
    f" ● [СЕЗОН: {ranked_data.get('seasonId', 'N/A')}] ТЕКУЩИЙ СЕЗОН: "
    f"Ранг: {current_rank_color}{current_rank_color}"
    f"{ranked_data.get('currentRankName', 'N/A')}{Style.RESET_ALL} - {current_rank_color}"
    f"{ranked_data.get('currentElo', 'N/A')} Эло"
    + Fore.LIGHTBLACK_EX
    + f" [ID: {current_rank if current_rank is not None else 'N/A'}]"
    + Fore.LIGHTWHITE_EX
    + f" [РЕКОРД ЗА СЕЗОН: {current_rank_color}{ranked_data.get('seasonHighestRankName', 'N/A')} Эло"
    + f"{Style.RESET_ALL} - {current_rank_color}{ranked_data.get('seasonHighestElo', 'N/A')}"
    + Fore.LIGHTBLACK_EX
    + f" [ID: {season_highest_rank if season_highest_rank is not None else 'N/A'}]"
    + Fore.LIGHTWHITE_EX
    + Fore.WHITE
    + "]"
)
print(
    f" ● РЕКОРД ЗА ВСЕ ВРЕМЯ: Ранг: {alltime_rank_color}"
    f"{ranked_data.get('highestRankName', 'N/A')}{Style.RESET_ALL} - "
    f"{alltime_rank_color}{ranked_data.get('highestElo', 'N/A')} Эло"
    + Fore.LIGHTBLACK_EX
    + f" [ID: {alltime_rank if alltime_rank is not None else 'N/A'}]"
    + Fore.LIGHTWHITE_EX
)

print(Style.BRIGHT + Fore.CYAN + '\n\n----- ПРЕСТИЖИ -----')

prestige_counts = {1: 0, 2: 0, 3: 0}
for brawler in unofficial_data.get("brawlers", []):
    if not isinstance(brawler, dict):
        continue
    prestige_level = brawler.get("prestigeLevel")
    if isinstance(prestige_level, int) and not isinstance(prestige_level, bool) and prestige_level > 0:
        prestige_counts[prestige_level] = prestige_counts.get(prestige_level, 0) + 1

print(Fore.MAGENTA + f" ● 1-ые Престижи: " + Fore.WHITE + f"{prestige_counts[1]}")
print(Fore.LIGHTRED_EX + f" ● 2-ые Престижи: " + Fore.WHITE + f"{prestige_counts[2]}")
print(Fore.LIGHTYELLOW_EX + f" ● 3-ие Престижи: " + Fore.WHITE + f"{prestige_counts[3]}")
for prestige_level in sorted(level for level in prestige_counts if level >= 4):
    print(Fore.LIGHTYELLOW_EX + f" ● {prestige_level}-ые Престижи: " + Fore.WHITE + f"{prestige_counts[prestige_level]}")


print(Style.BRIGHT + Fore.GREEN + f"\n\n----- АКТИВНОСТЬ -----")

try:
    last_battle_logs = client.get_battle_logs(player_tag_input)
    last_battle_raw  = getattr(last_battle_logs[0], 'battle_time', None)
    if last_battle_raw:
        gmt_offset = int(settings["defaultGTMtime"])
        gmt_timezone = timezone(timedelta(hours=gmt_offset))
        last_battle_dt  = datetime.strptime(last_battle_raw, "%Y%m%dT%H%M%S.%fZ").replace(tzinfo=timezone.utc).astimezone(gmt_timezone)
        now_gmt        = datetime.now(gmt_timezone)
        delta           = now_gmt - last_battle_dt
        total_minutes   = int(delta.total_seconds() // 60)
        if total_minutes < 1:
            ago_str = "меньше минуты назад"
        elif total_minutes < 60:
            ago_str = f"{total_minutes} мин. назад"
        elif total_minutes < 1440:
            hours   = total_minutes // 60
            minutes = total_minutes % 60
            ago_str = f"{hours} ч. {minutes} мин. назад"
        else:
            days    = total_minutes // 1440
            hours   = (total_minutes % 1440) // 60
            ago_str = f"{days} д. {hours} ч. назад"
        print(Fore.LIGHTGREEN_EX + f" ● Последняя катка: " + Fore.WHITE + f"{ago_str}  ({last_battle_dt.strftime('%Y-%m-%d %H:%M')} GMT{gmt_offset:+})")
    else:
        print(" ● Последняя катка: нет данных")
except Exception:
    print(" ● Последняя катка: нет данных")

online_status = online_data.get("online")
print(Fore.LIGHTGREEN_EX + f" ● Онлайн: " + Fore.WHITE + (str(online_status) if isinstance(online_status, bool) else "нет данных"))
if online_status is True:
    print(Fore.LIGHTGREEN_EX + "    - Выбранный режим: " + Fore.WHITE + str(online_data.get("modeName", "Неизвестно")))
    print(Fore.LIGHTGREEN_EX + "    - Карта: " + Fore.WHITE + str(online_data.get("mapName", "Неизвестно")))
elif online_status is False:
    print(Fore.LIGHTGREEN_EX + "    - Выбранный режим: " + Fore.WHITE + "-")
    print(Fore.LIGHTGREEN_EX + "    - Карта: " + Fore.WHITE + "-")
else:
    print(Fore.LIGHTGREEN_EX + "    - Выбранный режим: " + Fore.WHITE + "нет данных")
    print(Fore.LIGHTGREEN_EX + "    - Карта: " + Fore.WHITE + "нет данных")


boss_speedruns = getattr(profile, "best_boss_fight_speedrun_times", []) or []
if boss_speedruns:
    boss_speedrun = boss_speedruns[0]
    boss_event = boss_speedrun.get("event") or {}
    boss_time = boss_speedrun.get("best_time_in_seconds", "N/A")
    boss_difficulty = boss_speedrun.get("difficulty_name", "N/A")
    boss_difficulty_level = boss_speedrun.get("difficulty", "N/A")
    boss_event_id = boss_event.get("id", "N/A")
    boss_mode_id = boss_event.get("mode_id", "N/A")
    boss_time_minutes = boss_time // 60
    boss_time_seconds = boss_time % 60
    print(
        Fore.LIGHTCYAN_EX + f"\n ● СПИДРАНЫ БОССОВ:" + Fore.CYAN + f" {boss_time} секунд / {boss_time_minutes}:{boss_time_seconds} "
        + Fore.WHITE + f"| {boss_difficulty}" + Fore.LIGHTBLACK_EX + f" [ID: {boss_difficulty_level}] \n"
        + Fore.WHITE + f"   Ивент ID: {boss_event_id} & Режим ID: {boss_mode_id}"
    )
else:
    print(Fore.LIGHTCYAN_EX + f"\n ● СПИДРАНЫ БОССОВ:" + Fore.WHITE + f" В данный момент нет активных боссов")

def fetch_skin_counts(tag: str, lang: str = "ru") -> dict:
    known_rarities = (
        "РЕДКИЕ СКИНЫ",
        "СВЕРХРЕДКИЕ СКИНЫ",
        "ЭПИЧЕСКИЕ СКИНЫ",
        "МИФИЧЕСКИЕ СКИНЫ",
        "ЛЕГЕНДАРНЫЕ СКИНЫ",
        "ГИПЕРЗАРЯДНЫЕ СКИНЫ",
    )
    counts = {rarity: 0 for rarity in known_rarities}
    counts.update({
        "СКИНЫ БЕЗ РЕДКОСТИ": 0,
        "УНИКАЛЬНЫЕ СКИНЫ": 0,
        "ДРУГИЕ РЕДКОСТИ": 0,
        "ВСЕГО СКИНОВ В ИГРЕ": 0,
    })
    theme_counts = {
        57000013: "ЗОЛОТЫЕ СКИНЫ",
        57000012: "СЕРЕБРЯНЫЕ СКИНЫ",
        57000110: "PRO PASS СКИНЫ",
    }
    counts.update({category: 0 for category in theme_counts.values()})

    clean = tag.lstrip("#").upper()

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/skins/{clean}?lang={lang}",
            timeout=10
        )
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса скинов: {e}")
        return counts

    if resp.status_code != 200:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для скинов {clean}")
        return counts

    try:
        data = resp.json()

        for brawler in data.get("brawlers", []):
            owned_skins = brawler.get("owned") or []
            not_owned_skins = brawler.get("notOwned") or []
            counts["ВСЕГО СКИНОВ В ИГРЕ"] += len(owned_skins) + len(not_owned_skins)

            for skin in owned_skins:
                rarity = str(skin.get("rarity") or "").strip().upper()

                if not rarity:
                    counts["СКИНЫ БЕЗ РЕДКОСТИ"] += 1
                elif rarity in known_rarities:
                    counts[rarity] += 1
                elif rarity == "УНИКАЛЬНЫЕ СКИНЫ":
                    counts["УНИКАЛЬНЫЕ СКИНЫ"] += 1
                else:
                    counts["ДРУГИЕ РЕДКОСТИ"] += 1

                theme_ids = skin.get("themeId") or []
                if not isinstance(theme_ids, (list, tuple, set)):
                    theme_ids = [theme_ids]
                for theme_id, category in theme_counts.items():
                    if theme_id in theme_ids:
                        counts[category] += 1

    except (ValueError, AttributeError, TypeError):
        print(Fore.LIGHTBLACK_EX + "[BSInfoX API] Некорректный ответ для скинов")

    return counts

skin_counts = fetch_skin_counts(player_tag_input)
absolute_total_skins = skin_counts["ВСЕГО СКИНОВ В ИГРЕ"]
absolute_total_skins_owned = sum(
    skin_counts[category]
    for category in (
        "РЕДКИЕ СКИНЫ",
        "СВЕРХРЕДКИЕ СКИНЫ",
        "ЭПИЧЕСКИЕ СКИНЫ",
        "МИФИЧЕСКИЕ СКИНЫ",
        "ЛЕГЕНДАРНЫЕ СКИНЫ",
        "ГИПЕРЗАРЯДНЫЕ СКИНЫ",
        "СКИНЫ БЕЗ РЕДКОСТИ",
        "УНИКАЛЬНЫЕ СКИНЫ",
        "ДРУГИЕ РЕДКОСТИ",
    )
)

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + "\n\n----- СКИНЫ -----")
print("1. " + Style.BRIGHT + Fore.LIGHTGREEN_EX + f"Редкие Скины: " + Fore.LIGHTWHITE_EX + f"{skin_counts["РЕДКИЕ СКИНЫ"]}" + Style.NORMAL + Fore.LIGHTWHITE_EX + f"                   2. " + Style.BRIGHT + Fore.LIGHTBLUE_EX + f"Cверхредкие Скины:" + Fore.LIGHTWHITE_EX + f" {skin_counts["СВЕРХРЕДКИЕ СКИНЫ"]}")
print("3. " + Style.BRIGHT + Fore.MAGENTA + f"Эпические Скины: " + Fore.LIGHTWHITE_EX + f"{skin_counts["ЭПИЧЕСКИЕ СКИНЫ"]}" + Style.NORMAL + Fore.LIGHTWHITE_EX + f"                4. " + Style.BRIGHT + Fore.RED + f"Мифические Скины: " + Fore.LIGHTWHITE_EX + f"{skin_counts["МИФИЧЕСКИЕ СКИНЫ"]}")
print("5. " + Style.BRIGHT + Fore.YELLOW + f"Легендарные Скины: " + Fore.LIGHTWHITE_EX + f"{skin_counts["ЛЕГЕНДАРНЫЕ СКИНЫ"]}" + Style.NORMAL + Fore.LIGHTWHITE_EX + f"               6. " + Style.BRIGHT + Fore.MAGENTA + f"Гиперзаряд Скины: " + Fore.LIGHTWHITE_EX + f"{skin_counts["ГИПЕРЗАРЯДНЫЕ СКИНЫ"]}")
print("7. " + Style.BRIGHT + Fore.YELLOW + f"Золотые Cкины: " + Fore.LIGHTWHITE_EX + f"{skin_counts["ЗОЛОТЫЕ СКИНЫ"]}" + Style.NORMAL +  Fore.LIGHTWHITE_EX + f"                    8. " + Style.BRIGHT + Fore.CYAN + f"Серебряные скины: " + Fore.LIGHTWHITE_EX + f"{skin_counts["СЕРЕБРЯНЫЕ СКИНЫ"]}")
print("9. " + Style.BRIGHT + Fore.GREEN + f"PRO Pass Cкины: " + Fore.LIGHTWHITE_EX + f"{skin_counts["PRO PASS СКИНЫ"]}")


print(Fore.LIGHTWHITE_EX + f"\n10. " + Style.BRIGHT + Fore.LIGHTWHITE_EX + f"Скины без редкости: " + Style.BRIGHT + Fore.LIGHTWHITE_EX + f"{skin_counts["СКИНЫ БЕЗ РЕДКОСТИ"]}")
print(Fore.LIGHTWHITE_EX + f"11. " + Style.BRIGHT + Fore.LIGHTWHITE_EX + "Уникальные скины (Pro Pass + за монеты): "  + Style.BRIGHT + Fore.LIGHTWHITE_EX + f"{skin_counts["УНИКАЛЬНЫЕ СКИНЫ"]}")
print(Fore.LIGHTWHITE_EX + f"12. " + Style.BRIGHT + Fore.LIGHTWHITE_EX + "Другие редкости: " + Fore.LIGHTWHITE_EX + Style.BRIGHT + f"{skin_counts["ДРУГИЕ РЕДКОСТИ"]}")

print(Fore.CYAN + f"\n ● Всего Скинов: {absolute_total_skins_owned}" + Fore.LIGHTWHITE_EX + " ИЗ " + Fore.CYAN + f"{absolute_total_skins}")


def build_battle_card_display_items(battle_card):
    if not battle_card:
        return []

    display_fields = [
        ("Иконка 1", ("firstIconId", "firstIconID"), translate_player_thumbnail_name),
        ("Иконка 2", ("secondIconId", "secondIconID"), translate_player_thumbnail_name),
        ("Пин", ("emoteId", "emojiID"), translate_bc_pin_id),
        ("Рамка", ("frameId", "frameID"), translate_bc_frame),
        ("Звезды БК (без центральной)", ("frameProgress", "milestone"), None),
    ]

    items = []
    for label, keys, translator in display_fields:
        value = next((battle_card.get(key) for key in keys if battle_card.get(key) is not None), None)
        if value is None:
            continue
        display_name = translator(value) if translator else value
        items.append((label, display_name, value if translator else None))

    id_items = [
        (label, display_name, value)
        for label, display_name, value in items
        if value is not None
    ]
    if not id_items:
        return [(label, display_name) for label, display_name, _ in items]

    id_column = max(
        len(ansi_escape.sub("", f"   - {label}: {display_name}"))
        for label, display_name, _ in id_items
    )
    return [
        (
            label,
            display_name
            if value is None
            else display_name
            + " " * (id_column - len(ansi_escape.sub("", f"   - {label}: {display_name}")) + 1)
            + Fore.LIGHTBLACK_EX
            + f"[ID: {value}]",
        )
        for label, display_name, value in items
    ]


bc = unofficial_data.get("battleCard", {})
if bc:
    print(Fore.LIGHTBLUE_EX + Style.BRIGHT + "\n\n ● Боевая Карта:")
    for label, value in build_battle_card_display_items(bc):
        print(Fore.LIGHTBLUE_EX + f"   - {label}: " + Fore.WHITE + f"{value}")

    title_name, title_gradient = translate_title_id(title_id)
    if title_gradient == "PlayerTitleGold":
        print(Fore.LIGHTBLUE_EX + f"   - Титул: " + Fore.WHITE + f"{title_name} |" + Fore.YELLOW + f" ID: {title_id}" + Fore.WHITE + " | " + Fore.YELLOW + f"Титул за П1" + Fore.LIGHTBLACK_EX + f" [{title_gradient}]")
    elif title_gradient == "Plus":
        print(Fore.LIGHTBLUE_EX + f"   - Титул: " + Fore.WHITE + f"{title_name} |" + Fore.CYAN + f" {title_id} " + Fore.WHITE + " | " + Fore.CYAN + f"Brawl Pass {title_gradient}")
    elif title_gradient == "TitlePrestige":
        print(Fore.LIGHTBLUE_EX + f"   - Титул: " + Fore.WHITE + f"{title_name} |" + Fore.MAGENTA + f" {title_id}" + Fore.WHITE + " | " + Fore.MAGENTA + f"Титул за П3" + Fore.LIGHTBLACK_EX + f" [{title_gradient}]")

    fav_brawler_name, fav_brawler_grad = translate_fav_brawler_id(fav_brawler)
    fav_brawler_skin_name, fav_brawler_skin_id = translate_fav_brawler_skin_id(fav_brawler)
    pin_name = translate_bc_pin_id(bc.get("emojiID"))
    print(Fore.LIGHTBLUE_EX + f"   - Любимый Боец: " + Fore.WHITE + f"{fav_brawler_name} | " + Fore.LIGHTCYAN_EX + f"Скин: {fav_brawler_skin_name}" + Fore.LIGHTBLACK_EX + f" [B.ID: {fav_brawler}, S.ID: {fav_brawler_skin_id}]")
else:
    print(Fore.LIGHTBLACK_EX + " (Не удалось получить данные от BSInfoX API)\n")




print(Style.BRIGHT + Fore.MAGENTA + "\n\n------ КЛУБ ------")
if profile.club:
    club = client.get_club(profile.club.tag)

    club_type = club.type
    if club_type == "unknown":
        club_type = "Неизвестный"
    elif club_type == "open":
        club_type = "Открытый"
    elif club_type == "inviteOnly":
        club_type = "По приглашению"
    elif club_type == "closed":
        club_type = "Закрытый"

    print(f"{club.name} | {club.tag}\n")
    
    print(" ● Тип:" + Fore.MAGENTA + f" {club_type}")
    print(" ● Кубки: " + Fore.LIGHTYELLOW_EX + f"{club.trophies}" + Fore.LIGHTBLACK_EX + f" (Треб. для входа: {club.required_trophies})")
    print(" ● Участники: " + Fore.GREEN + f"{len(club.members)}/30")
    print(f" ● Описание: {club.description}")
    print(" ● ID иконки:" + Fore.BLUE + f" {club.badge_id}")
    print(" ● Семейный клуб: " + Fore.GREEN + f"{club.isFamilyFriendly}")
    unofficial_club = unofficial_data.get("club", {})
    if not isinstance(unofficial_club, dict):
        unofficial_club = {}
    club_id = unofficial_club.get("id", {})
    if not isinstance(club_id, dict):
        club_id = {}
    country_code = unofficial_club.get("countryCode") or getattr(club, "country_code", getattr(club, "countryCode", None))
    mega_pig = unofficial_club.get("megaPig") or getattr(club, "megaPig", getattr(club, "mega_pig", None))
    print(" ● Код страны: " + Fore.LIGHTCYAN_EX + f"{country_code or 'N/A'}")
    if isinstance(mega_pig, dict):
        print(
            Fore.WHITE
            + f" ● Mega Pig: "
            + Fore.LIGHTYELLOW_EX + f"Победы: {mega_pig.get('wins', 0)}" + Fore.WHITE + " | "
            + Fore.LIGHTYELLOW_EX + f"Участники: {mega_pig.get('contributorCount', 0)}"
            + Fore.LIGHTBLACK_EX + f" [Event ID:  {mega_pig.get('eventId', 'N/A')}]"
        )
    elif mega_pig:
        print(
            Fore.WHITE
            + f" ● Mega Pig: Событие {getattr(mega_pig, 'event_id', getattr(mega_pig, 'eventId', 'N/A'))} | "
            + f"Победы: {getattr(mega_pig, 'wins', 0)} | "
            + f"Участники: {getattr(mega_pig, 'contributorCount', getattr(mega_pig, 'contributor_count', 0))}"
        )
    else:
        print(Fore.LIGHTMAGENTA_EX + " ● Mega Pig: N/A")
    print(Fore.LIGHTBLACK_EX + f" ● High: {club_id.get('high')}, Low: {club_id.get('low')}\n")
    def sort_members(member):
        return member.trophies
    
    members_sorted = sorted(club.members, key=sort_members, reverse=True)
    
    role_translation = {"president": "Президент", "vicePresident": "Вице-президент", "senior": "Ветеран", "member": "Участник"}
    
    print("\n--- Все Участники ---")
    print(Fore.LIGHTBLACK_EX + f"(Загружаем ранговые данные для {len(members_sorted)} участников, подождите...)\n")


for i, member in enumerate(members_sorted, 1):
    role = role_translation.get(member.role, member.role)

    ranked_elo          = "N/A"
    all_time_ranked_elo = "N/A"
    try:
        member_profile      = client.get_profile(member.tag)
        ranked_elo          = getattr(member_profile, 'rankedElo',               'N/A')
        all_time_ranked_elo = getattr(member_profile, 'highestAllTimeRankedElo', 'N/A')
    except Exception:
        pass

    current_color = elo_color(ranked_elo)
    alltime_color = elo_color(all_time_ranked_elo)

    print(
        Fore.WHITE            + f"{i:>2}. {member.name} - {member.tag} | "
        + Fore.GREEN          + f"{role}"
        + Fore.WHITE          + f" | "
        + Fore.LIGHTYELLOW_EX + f"{member.trophies} кубков"
        + Fore.WHITE          + f"  |  "
        + Fore.LIGHTBLUE_EX   + f"Ранговое Эло: "
        + current_color       + f"{ranked_elo}"
        + Fore.WHITE   + f"  |  Рекорд Эло" + Fore.LIGHTBLUE_EX + f" (рекорд): "
        + alltime_color       + f"{all_time_ranked_elo}"
    )

brawlers = profile.brawlers
show_progress = settings["always_show_progress_playerStats"].strip().lower() == "y" or confirm_next(
    Fore.LIGHTGREEN_EX + "\nПоказать прогресс прокачки? " + Fore.WHITE + "(" + Fore.GREEN + "Y" + Fore.WHITE + "/" + Fore.RED + "n" + Fore.WHITE + "): " + Style.RESET_ALL
)

def count_buffies(brawler_list):
    counts = {"gadget": 0, "star_power": 0, "hypercharge": 0}
    category_aliases = {
        "gadget": ("gadget", "gadgets"),
        "star_power": ("starpower", "starpowers", "star_power", "star_powers"),
        "hypercharge": ("hypercharge", "hypercharges", "hyper_charge", "hyper_charges"),
    }

    def count_value(value):
        if isinstance(value, bool):
            return int(value)
        if isinstance(value, (list, tuple, set)):
            return sum(count_value(item) for item in value)
        if isinstance(value, dict):
            return sum(count_value(item) for item in value.values())
        if isinstance(value, (int, float)):
            return max(0, int(value))
        return int(value is not None and bool(value))

    for brawler in brawler_list or []:
        buffies = getattr(brawler, "buffies", {})
        if not isinstance(buffies, dict):
            continue
        for key, value in buffies.items():
            normalized_key = "".join(character for character in str(key).lower() if character.isalnum())
            for category, aliases in category_aliases.items():
                if normalized_key in {"".join(character for character in alias if character.isalnum()) for alias in aliases}:
                    counts[category] += count_value(value)
                    break

    counts["total"] = sum(counts.values())
    return counts


buffie_counts = count_buffies(brawlers)


# РАСЧЕТ ПРОГРЕССА ПРОКАЧКИ
COINS_PER_MAX_BRAWLER = 17765  # Стоимость прокачки до 11 уровня + гиперзаряд + 1гад + 1старка + 2 гирса
COINS_PER_MAX_BRAWLER_FULL = 24765  # Полная прокачка: 11 уровень + гиперзаряд + 2 гаджета + 2 старки + 6 гирсов
 
# весь аккаунт 
TOTAL_COINS_FULL_ACCOUNT = absolute_total_brawlers * COINS_PER_MAX_BRAWLER_FULL
TOTAL_POWER_POINTS_FULL_ACCOUNT = 359040 
 
 
maxed_brawlers = 0
total_coins_spent = 0
total_coins_spent_full = 0
total_power_points_spent = 0
 
 
total_gadgets = 0
total_star_powers = 0
total_gears = 0
total_hypercharges = 0
brawlers_with_min_2_gears = 0
brawlers_with_min_6_gears = 0
 
for brawler in brawlers:
    # затраты на базовую прокачку 
    if brawler.power == 1:
        coins_spent_on_brawler = 0
    else:
        coins_spent_on_brawler = min(COINS_PER_MAX_BRAWLER, (brawler.power - 1) * (COINS_PER_MAX_BRAWLER / 10))
    
    total_coins_spent += coins_spent_on_brawler
    coins_spent_full = coins_spent_on_brawler
    
    gadgets_count = len(getattr(brawler, 'gadgets', []))
    coins_spent_full += min(gadgets_count, 2) * 1000  # Максимум 2 гаджета
    total_gadgets += gadgets_count
    
    star_powers_count = len(getattr(brawler, 'star_powers', []))
    coins_spent_full += min(star_powers_count, 2) * 2000  # Максимум 2 старки
    total_star_powers += star_powers_count
    
    hypercharges_count = len(getattr(brawler, 'hyperCharges', []))
    if hypercharges_count > 0:
        total_hypercharges += 1
    
    gears_count = len(getattr(brawler, 'gears', []))
    total_gears += gears_count
    if gears_count >= 2:
        brawlers_with_min_2_gears += 1
    if gears_count >= 6:
        brawlers_with_min_6_gears += 1
    
    total_coins_spent_full += min(coins_spent_full, COINS_PER_MAX_BRAWLER_FULL)  # Не больше фулла
    
    power_points_spent = min(3270, (brawler.power - 1) * 327)  # Максимум 3270
    total_power_points_spent += power_points_spent
    
    if brawler.power == 11:
        maxed_brawlers += 1
 
if show_progress and release_counts:

    # Gadgets 30% Star Powers 30% Hyper 25% Gears 15%
    
    # BASIC PROGRESSION: 1 gadget 1 star power 1 hyperc 2 gears per brawler
    num_brawlers = absolute_total_brawlers
    gadgets_basic_target = min(num_brawlers, release_counts["releaseGadgetCount"])
    star_powers_basic_target = min(num_brawlers, release_counts["releaseStarPowerCount"])
    hypercharges_target = release_counts["releaseHyperChargeCount"]
    gears_basic_target = min(num_brawlers * 2, absolute_total_gears)
    
    gadgets_basic_progress = min(total_gadgets, gadgets_basic_target) / gadgets_basic_target if gadgets_basic_target > 0 else 0
    star_powers_basic_progress = min(total_star_powers, star_powers_basic_target) / star_powers_basic_target if star_powers_basic_target > 0 else 0
    hypercharges_progress = min(total_hypercharges, hypercharges_target) / hypercharges_target if hypercharges_target > 0 else 0
    gears_basic_progress = min(total_gears, gears_basic_target) / gears_basic_target if gears_basic_target > 0 else 0
    
    progress_percentage = (gadgets_basic_progress * 30 + star_powers_basic_progress * 30 + hypercharges_progress * 25 + gears_basic_progress * 15)
    
    # FULL PROGRESSION: 2 gadgets 2 star powers 1 hyper 6 gears per brawler
    gadgets_full_target = release_counts["releaseGadgetCount"]
    star_powers_full_target = release_counts["releaseStarPowerCount"]
    
    gadgets_full_progress = min(total_gadgets, gadgets_full_target) / gadgets_full_target if gadgets_full_target > 0 else 0
    star_powers_full_progress = min(total_star_powers, star_powers_full_target) / star_powers_full_target if star_powers_full_target > 0 else 0
    gears_full_progress = min(total_gears, absolute_total_gears) / absolute_total_gears if absolute_total_gears > 0 else 0
    
    progress_percentage_full = (gadgets_full_progress * 30 + star_powers_full_progress * 30 + hypercharges_progress * 25 + gears_full_progress * 15)
    
    total_coins_needed = num_brawlers * COINS_PER_MAX_BRAWLER
    coins_remaining = max(0, total_coins_needed - total_coins_spent)
    total_coins_needed_full = num_brawlers * COINS_PER_MAX_BRAWLER_FULL
    coins_remaining_full = max(0, total_coins_needed_full - total_coins_spent_full)
    
    power_points_remaining = max(0, TOTAL_POWER_POINTS_FULL_ACCOUNT - total_power_points_spent)
    power_points_progress = min(100, (total_power_points_spent / TOTAL_POWER_POINTS_FULL_ACCOUNT) * 100) if TOTAL_POWER_POINTS_FULL_ACCOUNT > 0 else 0
    basic_gear_progress = min(100, (brawlers_with_min_2_gears / num_brawlers) * 100) if num_brawlers > 0 else 0
    full_gear_progress = min(100, (brawlers_with_min_6_gears / num_brawlers) * 100) if num_brawlers > 0 else 0
elif show_progress:
    print(Fore.LIGHTRED_EX + "Не удалось получить максимальные значения прогресса из BSInfoX game_info.")

def ability_game_state(gadgetCount, starPowerCount, hyperChargeCount, gearCount, buffieCount, lang: str = settings['apiLangGlobal']) -> tuple:
    

    print(Style.BRIGHT + Fore.LIGHTMAGENTA_EX + f"\n\n----- ПРОГРЕСС ПРОКАЧКИ -----")
    print(f"Всего бойцов: {len(brawlers)} ИЗ {absolute_total_brawlers}")
    print(Fore.YELLOW + f" ● Максимально прокачанных бойцов: {maxed_brawlers}/{absolute_total_brawlers}")
    print(Fore.GREEN + f" ● Всего гаджетов: {total_gadgets}/{release_counts['releaseGadgetCount']}")
    print(Fore.LIGHTYELLOW_EX + f" ● Всего звёздных сил: {total_star_powers}/{release_counts['releaseStarPowerCount']}")
    gear_progress = min(100, (total_gears / absolute_total_gears) * 100) if absolute_total_gears > 0 else 0
    print(Fore.CYAN + f" ● Всего снаряжений: {total_gears}/{absolute_total_gears} ({gear_progress:.1f}%)")

    

    print(Style.BRIGHT + Fore.LIGHTRED_EX + f"\n● БАЗОВАЯ ПРОКАЧКА (1 гаджет, 1 зв.сила, 1 гиперзаряд, 2 снаряжения на каждого):")
    print(Fore.GREEN + f" ● Гаджеты: {min(total_gadgets, gadgets_basic_target)}/{gadgets_basic_target} ({gadgets_basic_progress*100:.1f}%) - Вес: 30%")
    print(Fore.YELLOW + f" ● Звёздные силы: {min(total_star_powers, star_powers_basic_target)}/{star_powers_basic_target} ({star_powers_basic_progress*100:.1f}%) - Вес: 30%")
    print(Fore.MAGENTA + f" ● Гиперзаряды: {total_hypercharges}/{hypercharges_target} ({hypercharges_progress*100:.1f}%) - Вес: 25%")
    print(Fore.CYAN + f" ● Снаряжения (мин 2): {min(total_gears, gears_basic_target)}/{gears_basic_target} ({gears_basic_progress*100:.1f}%) - Вес: 15%")
    print(Fore.GREEN + f" ● Итоговый Прогресс: {progress_percentage:.1f}%")
 
    bar_length = 20
    filled_length = int(bar_length * progress_percentage / 100)
    bar = '█' * filled_length + '░' * (bar_length - filled_length)
    print(Fore.GREEN + f"[{bar}] {progress_percentage:.1f}%")
 
    print(Style.BRIGHT + Fore.LIGHTCYAN_EX + f"\n● ПОЛНАЯ ПРОКАЧКА (2 гаджета, 2 зв.силы, 1 гиперзаряд, 6 снаряжений на каждого):")
    print(Fore.GREEN + f" ● Гаджеты: {min(total_gadgets, gadgets_full_target)}/{gadgets_full_target} ({gadgets_full_progress*100:.1f}%) - Вес: 30%")
    print(Fore.YELLOW + f" ● Звёздные силы: {min(total_star_powers, star_powers_full_target)}/{star_powers_full_target} ({star_powers_full_progress*100:.1f}%) - Вес: 30%")
    print(Fore.MAGENTA + f" ● Гиперзаряды: {total_hypercharges}/{hypercharges_target} ({hypercharges_progress*100:.1f}%) - Вес: 25%")
    print(Fore.CYAN + f" ● Снаряжения (мин 6): {total_gears}/{absolute_total_gears} ({gears_full_progress*100:.1f}%) - Вес: 15%")
    print(Fore.GREEN + f" ● Итоговый Прогресс: {progress_percentage_full:.1f}%")
 
    filled_length_full = int(bar_length * progress_percentage_full / 100)
    bar_full = '█' * filled_length_full + '░' * (bar_length - filled_length_full)
    print(Fore.GREEN + f"[{bar_full}] {progress_percentage_full:.1f}%")
 
 
    level_distribution = {}
    for brawler in brawlers:
        level = brawler.power
        level_distribution[level] = level_distribution.get(level, 0) + 1
 
 
    print(Style.BRIGHT + Fore.GREEN + f"\n--- РАСПРЕДЕЛЕНИЕ БОЙЦОВ ПО УРОВНЯМ СИЛЫ ---")
    for level in sorted(level_distribution.keys(), reverse=True):
        count = level_distribution[level]
        percentage = (count / len(brawlers)) * 100
        coins_for_level = min(COINS_PER_MAX_BRAWLER, (level - 1) * (COINS_PER_MAX_BRAWLER / 10))
        print(f"{level} сила: {count} бойцов ({percentage:.1f}%) | ~{int(coins_for_level):,} монет на бойца")

    print(Style.BRIGHT + Fore.YELLOW + f"\n--- БАФФИ ---")
    buffies_per_category = release_counts["releaseBuffieCount"] // 3
    print(Fore.GREEN + f" ● Гаджет баффи: {buffie_counts['gadget']}/{buffies_per_category}")
    print(Fore.YELLOW + f" ● Старр баффи: {buffie_counts['star_power']}/{buffies_per_category}")
    print(Fore.MAGENTA + f" ● Гиперзарядные баффи: {buffie_counts['hypercharge']}/{buffies_per_category}")
    print(Fore.WHITE + f" ● Всего баффи: {buffie_counts['total']}/{release_counts['releaseBuffieCount']}\n")

if show_progress and release_counts:
    ability_game_state(
        release_counts["releaseGadgetCount"],
        release_counts["releaseStarPowerCount"],
        release_counts["releaseHyperChargeCount"],
        release_counts["releaseGearCount"],
        release_counts["releaseBuffieCount"],
    )


def print_brawlers(brawlers_list):
    for i, brawler in enumerate(brawlers_list, 1):
        gear_names = ", ".join(g.get('name', str(g)) for g in brawler.gears) if hasattr(brawler, 'gears') else "Нет"
        hyper_names = ", ".join(h.get('name', str(h)) for h in brawler.hyperCharges) if hasattr(brawler, 'hyperCharges') else "Нет"

        if isinstance(brawler.skin, dict):
            skin_name = brawler.skin.get('name', str(brawler.skin))
        else:
            skin_name = str(brawler.skin)

        buffies_formatted = " | ".join(f"{key}: {value}" for key, value in brawler.buffies.items()) if isinstance(brawler.buffies, dict) else str(brawler.buffies)

        if buffies_formatted == "gadget: False | star_power: False | hyper_charge: False":
            buffies_formatted = "Нет"

        unoff_brawler = unofficial_brawlers_by_id.get(brawler.id, {})
        mastery_pts   = unoff_brawler.get("mastery")
        mastery_str   = f"{mastery_pts:,}" if mastery_pts is not None else "нет данных"

        print(
            f"{i}. {brawler.name}:"
            + Fore.WHITE + f" {brawler.trophies} кубков ({brawler.highestTrophies})"
            + Fore.MAGENTA + f" | " + Fore.MAGENTA + f"Уровень силы {brawler.power}"
            + Fore.WHITE + f" | Сервер ID: {brawler.id}\n"
            + Fore.GREEN + f"  Гаджеты: {len(brawler.gadgets)}/2"
            + Fore.WHITE + f" | " + Fore.YELLOW + f"Звёздные силы: {len(brawler.star_powers)}/2"
            + Fore.WHITE + f" | " + Fore.CYAN + f"Снаряжения: {len(brawler.gears)} | {gear_names}\n"
            + Fore.MAGENTA + Style.BRIGHT + f"  Гиперзаряд: {hyper_names}"
            + Fore.WHITE + f" | " + Fore.CYAN + f"Баффи: {buffies_formatted}\n"
            + Fore.LIGHTRED_EX + f"  Текущий винстрик: {brawler.currentWinStreak}"
            + Fore.WHITE + f" | " + Fore.LIGHTRED_EX + f"Макс. винстрик: {brawler.maxWinStreak}"
            + Fore.WHITE + f" | " + Fore.LIGHTYELLOW_EX + f"Скин: {skin_name}"
            + Fore.WHITE + f" | " + Fore.LIGHTGREEN_EX + f"Мастерство: {mastery_str} очков\n"
        )


def filter_brawlers(brawlers_list, filter_type):
    if filter_type == "T":
        return sorted(brawlers_list, key=lambda x: x.trophies, reverse=True)
    elif filter_type == "HT":
        return sorted(brawlers_list, key=lambda x: x.highestTrophies, reverse=True)
    elif filter_type == "HW":
        return sorted(brawlers_list, key=lambda x: x.maxWinStreak, reverse=True)
    elif filter_type == "W":
        return sorted(brawlers_list, key=lambda x: x.currentWinStreak, reverse=True)
    elif filter_type == "L":
        return sorted(brawlers_list, key=lambda x: x.power, reverse=True)
    elif filter_type == "P":
        return sorted(brawlers_list, key=lambda x: x.rank, reverse=True)
    elif filter_type == "N":
        return sorted(brawlers_list, key=lambda x: x.name)
    else:
        return sorted(brawlers_list, key=lambda x: x.trophies, reverse=True)


input_brawlers_1 = "y" if settings["always_show_brawlers_playerStats"].strip().lower() == "y" else (
    "y" if confirm_next(
        Fore.LIGHTGREEN_EX + "\nПоказать статистику бойцов? " + Fore.WHITE + "(" + Fore.GREEN + "Y" + Fore.WHITE + "/" + Fore.RED + "n" + Fore.WHITE + "): " + Style.RESET_ALL
    ) else "n"
)
if input_brawlers_1 == "y":
    print(Fore.CYAN + "\n ● Фильтры: \n" + Fore.WHITE + " T: Кубки (T) \n HT: Макс. кубки (HT) \n HW: Макс. винстрик (HW) \n W: Текущий винстрик (W) \n L: Прокачка (L) \n P: Престиж (P) \n N: По Имени (N)")
    input_brawlers_2 = input(
        Fore.LIGHTYELLOW_EX + "\nВыбранный фильтр в настройках: " + settings["defaultBrawlerFilter"]
        + Fore.LIGHTBLACK_EX + "\n[Enter] - показать следующий раздел / выберите фильтр: "
    ).strip().upper()
    if input_brawlers_2 == "":
        input_brawlers_2 = settings["defaultBrawlerFilter"].strip().upper()

    filter_names = {
        "T": "Кубки (T)",
        "HT": "Макс. кубки (HT)",
        "HW": "Макс. винстрик (HW)",
        "W": "Текущий винстрик (W)",
        "L": "Прокачка (L)",
        "P": "Престиж (P)",
        "N": "По Имени (N)"
    }
    filter_name_display = filter_names.get(input_brawlers_2, "Кубки (T)")
    brawlers_sorted = filter_brawlers(brawlers, input_brawlers_2)

    print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f"\nФИЛЬТРОВАННЫЕ БОЙЦЫ (Сорт: {filter_name_display})\n")
    print_brawlers(brawlers_sorted)


def convert_to_gmt2(time_str):
    dt = datetime.strptime(time_str, "%Y%m%dT%H%M%S.%fZ")
    dt = dt.replace(tzinfo=timezone.utc)
    gmt_offset = int(settings["defaultGTMtime"])
    dt_gmt = dt.astimezone(timezone(timedelta(hours=gmt_offset)))
    return dt_gmt.strftime(f"%Y-%m-%d %H:%M:%S GMT{gmt_offset:+}")


confirm_battle_log = settings["always_show_battleLog_playerStats"].strip().lower() == "y" or confirm_next(
    Fore.LIGHTGREEN_EX + "\nПоказать логи боёв? " + Fore.WHITE + "(" + Fore.GREEN + "Y" + Fore.WHITE + "/" + Fore.RED + "n" + Fore.WHITE + "): " + Style.RESET_ALL
)
if confirm_battle_log:
    print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + "\n----- ЛОГИ БОЁВ -----\n")
    battles = client.get_battle_logs(player_tag_input)

    absolute_total_victoriesBTLOG = 0
    absolute_total_lossesBTLOG = 0
    absolute_total_drawsBTLOG = 0

    def ranked_teams_signature(battle):
        battle_type = str(getattr(battle, "type", "")).lower()
        teams = getattr(battle, "teams", None)
        if not battle_type in ("teamRanked", "soloRanked") or not teams or len(teams) < 2:
            return None

        team_signatures = []
        for team in teams:
            tags = [str(getattr(player, "tag", "")).upper() for player in team]
            if not tags or any(not tag for tag in tags):
                return None
            team_signatures.append(tuple(sorted(tags)))
        return tuple(sorted(team_signatures))

    def print_battle_player(player, is_ranked, show_stats):
        p_tag = getattr(player, "tag", "N/A")
        p_name = getattr(player, "name", "N/A")
        p_brawler = getattr(player, "brawler", None)
        print(Fore.WHITE + f"│    • {p_name} ({p_tag})", end="")
        if p_brawler:
            pb_name = getattr(p_brawler, "name", "N/A")
            pb_power = getattr(p_brawler, "power", "N/A")
            pb_trophies = getattr(p_brawler, "trophies", "N/A")
            if is_ranked:
                pb_trophy_color = get_rank_color(pb_trophies)
                pb_trophy_text = f"Ранг: {get_rank_name(pb_trophies)}"
            else:
                pb_trophy_color = Fore.LIGHTYELLOW_EX
                pb_trophy_text = f"🏆{pb_trophies}"
            print(Fore.CYAN + f"  →  {pb_name}"
                  + Fore.YELLOW + f"  Ур.{pb_power}"
                  + pb_trophy_color + f"  {pb_trophy_text}")
        else:
            print()

        if show_stats:
            stats = getattr(player, "stats", None)
            stat_labels = {
                "kills": "Киллы",
                "deaths": "Смерти",
                "damage_dealt": "Урон",
                "healing": "Хил",
                "damage_taken": "Получено урона",
            }
            stat_parts = []
            if stats:
                for stat_name, stat_value in stats.items():
                    if stat_name == "mode_stat":
                        mode_stat_type = getattr(stat_value, "type", "modeStat")
                        mode_stat_value = getattr(stat_value, "value", "N/A")
                        stat_parts.append(f"{mode_stat_type}: {mode_stat_value}")
                    else:
                        stat_parts.append(f"{stat_labels.get(stat_name, stat_name)}: {stat_value}")
            print(Fore.LIGHTBLACK_EX + "│      Статистика: "
                  + (" | ".join(stat_parts) if stat_parts else "нет данных"))

        if is_ranked:
            banned_brawler = getattr(player, "banned_brawler", None)
            banned_name = getattr(banned_brawler, "name", None) if banned_brawler else None
            print(Fore.LIGHTRED_EX + f"│      Бан: {banned_name or 'нет данных'}")

    battle_groups = []
    for battle_number, entry in enumerate(battles, 1):
        signature = ranked_teams_signature(entry.battle)
        if (
            signature
            and battle_groups
            and battle_groups[-1]["signature"] == signature
            and len(battle_groups[-1]["entries"]) < 3
        ):
            battle_groups[-1]["entries"].append((battle_number, entry))
        else:
            battle_groups.append({
                "signature": signature,
                "entries": [(battle_number, entry)],
            })

    for group in battle_groups:
        group_entries = group["entries"]
        is_series = len(group_entries) > 1
        if is_series:
            first_number = group_entries[0][0]
            last_number = group_entries[-1][0]
            print(Style.BRIGHT + Fore.LIGHTYELLOW_EX
                  + f"┌─── РАНКЕД #{first_number}–#{last_number} ({len(group_entries)} игр) "
                  + "─" * 25)

        for i, entry in group_entries:
            battle = entry.battle
            event = entry.event
            if not is_series:
                print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f"┌─── БОЙ #{i} " + "─" * 50)
            else:
                print(Fore.LIGHTYELLOW_EX + f"│  ├─ ИГРА #{i}")

            battle_time = getattr(entry, "battle_time", "N/A")
            battle_time = convert_to_gmt2(battle_time)
            print(Fore.WHITE + f"│ 🕒 Время:          {battle_time}")

            print(Fore.CYAN + Style.BRIGHT + "│  [ИВЕНТ]")
            event_id = getattr(event, "id", "N/A")
            event_mode = getattr(event, "mode", "N/A")
            event_map = getattr(event, "map", "N/A")
            print(Fore.CYAN + f"│  ID:       {event_id}")
            print(Fore.CYAN + f"│  Режим:    {event_mode}")
            print(Fore.CYAN + f"│  Карта:    {event_map}")

            b_mode = getattr(battle, "mode", "N/A")
            b_type = getattr(battle, "type", "N/A")
            b_result = getattr(battle, "result", "N/A")
            b_rank = getattr(battle, "rank", None)
            b_duration = getattr(battle, "duration", "N/A")
            b_trophy_change = getattr(battle, "trophy_change", None)
            has_trophy_change = isinstance(b_trophy_change, (int, float))
            b_type_key = str(b_type).casefold()
            if has_trophy_change:
                b_type_text = "Режим на кубки"
            elif b_type_key == "soloranked":
                b_type_text = "Ранговый Бой [Соло]"
            elif b_type_key == "teamranked":
                b_type_text = "Ранговый Бой [Команда]"
            else:
                b_type_text = b_type

            if b_rank is not None:
                result_text = f"{b_rank} Место"
                if 1 <= b_rank <= 4:
                    absolute_total_victoriesBTLOG += 1
                    result_color = Fore.GREEN
                elif 5 <= b_rank <= 10:
                    absolute_total_lossesBTLOG += 1
                    result_color = Fore.RED
                else:
                    absolute_total_drawsBTLOG += 1
                    result_color = Fore.WHITE
            else:
                result_text = b_result
                if b_result == "victory":
                    absolute_total_victoriesBTLOG += 1
                    result_color = Fore.GREEN
                elif b_result == "defeat":
                    absolute_total_lossesBTLOG += 1
                    result_color = Fore.RED
                else:
                    absolute_total_drawsBTLOG += 1
                    result_color = Fore.WHITE

            print(Fore.LIGHTBLUE_EX + Style.BRIGHT + "│  [БОЙ]")
            print(Fore.LIGHTBLUE_EX + f"│  Режим:          {b_mode}")
            if b_type not in (None, "N/A") or has_trophy_change:
                print(Fore.LIGHTBLUE_EX + f"│  Тип:            {b_type_text}")
            print(f"│  Результат:      {result_color}{result_text}{Style.RESET_ALL}")

            if b_duration != "N/A":
                print(Fore.LIGHTBLUE_EX + f"│  Длительность:   {b_duration} сек.")
            if has_trophy_change:
                tc_color = Fore.GREEN if b_trophy_change >= 0 else Fore.RED
                print(f"│  Изм. кубков:    {tc_color}{b_trophy_change:+}{Style.RESET_ALL}")

            star_player = getattr(battle, "star_player", None)
            if star_player:
                sp_tag = getattr(star_player, "tag", "N/A")
                sp_name = getattr(star_player, "name", "N/A")
                sp_brawler = getattr(star_player, "brawler", None)
                print(Fore.YELLOW + Style.BRIGHT + f"│  ★ ЗВЁЗДНЫЙ ИГРОК: {sp_name} ({sp_tag})")
                if sp_brawler:
                    spb_name = getattr(sp_brawler, "name", "N/A")
                    spb_power = getattr(sp_brawler, "power", "N/A")
                    spb_trophies = getattr(sp_brawler, "trophies", "N/A")
                    print(Fore.YELLOW + f"│     Боец: {spb_name} | Уровень: {spb_power} | Кубки: {spb_trophies}")

            is_ranked = str(b_type).casefold() in {"teamranked", "soloranked"}
            teams = getattr(battle, "teams", None)
            if teams:
                print(Fore.LIGHTMAGENTA_EX + Style.BRIGHT + "│  [КОМАНДЫ]")
                for t_idx, team in enumerate(teams, 1):
                    print(Fore.LIGHTMAGENTA_EX + f"│  Команда {t_idx}:")
                    for player in team:
                        print_battle_player(player, is_ranked, b_rank is None)
            else:
                players = getattr(battle, "players", None)
                if players:
                    print(Fore.LIGHTMAGENTA_EX + Style.BRIGHT + "│  [ИГРОКИ]")
                    for player in players:
                        print_battle_player(player, is_ranked, b_rank is None)

            if not is_series:
                print(Fore.LIGHTYELLOW_EX + "└" + "─" * 57 + "\n")

        if is_series:
            print(Fore.LIGHTYELLOW_EX + "└" + "─" * 57 + "\n")


print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f"\n--- СУММАРНАЯ СТАТИСТИКА ИЗ ЛОГОВ БОЁВ ---")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + f"Победы: {absolute_total_victoriesBTLOG}" + Fore.WHITE + f" | " + Fore.LIGHTRED_EX + f"Поражения: {absolute_total_lossesBTLOG}" + Fore.WHITE + f" | " + Fore.CYAN + f"Ничьи: {absolute_total_drawsBTLOG}")

print(Fore.LIGHTBLUE_EX +f"Винрейт:" + Fore.LIGHTGREEN_EX + f"{absolute_total_victoriesBTLOG} W / " + Fore.LIGHTRED_EX + f"{absolute_total_lossesBTLOG} L / " + Fore.WHITE + f"{absolute_total_drawsBTLOG} D" + Fore.CYAN + f"  →  {absolute_total_victoriesBTLOG / (absolute_total_victoriesBTLOG + absolute_total_lossesBTLOG + absolute_total_drawsBTLOG) * 100:.2f}%")


print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n\n===============================')
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f'Made By t.me/Qlexx998bs | github.com/qlexx998 | {brawltoolboxPY_version} [BSInfoX API + Official Brawl Stars API]')
menuInput = input("\nНажмите [Enter] для выхода в меню: ")
if menuInput.lower() == 'enter' or menuInput == '':
    import menu
