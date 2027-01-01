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

def translate_brawler_id(brawler_id: int, lang: str = settings['apiLangGlobal']) -> str:
    if brawler_id is None:
        return "Неизвестно"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/brawlers",
            params={"lang": lang, "level": 11},
            timeout=10,
        )
        if resp.status_code == 200:
            brawlers = resp.json().get("brawlers", [])
            if isinstance(brawlers, list):
                for brawler in brawlers:
                    if isinstance(brawler, dict) and brawler.get("id") == brawler_id:
                        return brawler.get("name", "Неизвестно")
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Боец {brawler_id} не найден")
        else:
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для brawlers")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса brawlers: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON brawlers: {e}")
    return "Неизвестно"

def translate_name_color_id(color_id: int) -> tuple:
    if color_id is None:
        return "Неизвестно", "Неизвестно", "Неизвестно"

    try:
        resp = requests.get(f"{UNOFFICIAL_BASE}/name_color", timeout=10)
        if resp.status_code == 200:
            name_colors = resp.json().get("nameColor", [])
            if isinstance(name_colors, list):
                for name_color in name_colors:
                    if isinstance(name_color, dict) and name_color.get("id") == color_id:
                        return (
                            name_color.get("gradient", "Неизвестно"),
                            name_color.get("rgb", "Неизвестно"),
                            name_color.get("gradientId", "Неизвестно"),
                        )
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Цвет имени {color_id} не найден")
        else:
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для name_color")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса name_color: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON name_color: {e}")
    return "Неизвестно", "Неизвестно", "Неизвестно"

def translate_name_color_argb(color_argb: str) -> tuple:
    if color_argb is None:
        return "Неизвестно", "Неизвестно", "Неизвестно"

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
                        return (
                            name_color.get("gradient", "Неизвестно"),
                            name_color.get("rgb", "Неизвестно"),
                            name_color.get("gradientId", "Неизвестно"),
                        )
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Цвет имени ARGB {color_argb} не найден")
        else:
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для name_color")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса name_color: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON name_color: {e}")
    return "Неизвестно", "Неизвестно", "Неизвестно"

def translate_gadget_id(gadget_id: int, lang: str = settings['apiLangGlobal']) -> tuple:
    if gadget_id is None:
        return "Неизвестно", "Неизвестно"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/brawlers",
            params={"lang": lang, "level": 1},
            timeout=10,
        )
        if resp.status_code == 200:
            brawlers = resp.json().get("brawlers", [])
            for brawler in brawlers:
                if not isinstance(brawler, dict):
                    continue
                for item_group in ("gadgets", "starPowers", "hyperCharges"):
                    items = brawler.get(item_group, [])
                    if not isinstance(items, list):
                        continue
                    for item in items:
                        if not isinstance(item, dict):
                            continue
                        if item.get("id") == gadget_id:
                            name = item.get("name", "Неизвестно")
                            description = item.get("desc", "Неизвестно")
                            return name, description
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Способность {gadget_id} не найдена")
        else:
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для brawlers")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса brawlers: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON brawlers: {e}")
    return "Неизвестно", "Неизвестно"

def translate_gear_id(gear_id: int, lang: str = settings['apiLangGlobal']) -> tuple:
    if gear_id is None:
        return "Неизвестно", "Неизвестно"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/brawlers",
            params={"lang": lang, "level": 1},
            timeout=10,
        )
        if resp.status_code == 200:
            brawlers = resp.json().get("brawlers", [])
            for brawler in brawlers:
                if not isinstance(brawler, dict):
                    continue
                gears = brawler.get("gears", [])
                if not isinstance(gears, list):
                    continue
                for gear in gears:
                    if not isinstance(gear, dict):
                        continue
                    if gear.get("id") == gear_id:
                        name = gear.get("name", "Неизвестно")
                        description = gear.get("desc", "Неизвестно")
                        return name, description
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Gear {gear_id} не найден")
        else:
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для brawlers")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса brawlers: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON brawlers: {e}")
    return "Неизвестно", "Неизвестно"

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

def translate_skin_campaign(skin_campaign_id: int, lang: str = settings['apiLangGlobal']) -> tuple:
    if skin_campaign_id is None:
        return "Неизвестно"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/skin_campaign/{skin_campaign_id}",
            params={"lang": lang},
            timeout=10,
        )
        if resp.status_code == 200:
            skin_campaign_data = resp.json().get("skinCampaign", {})
            return (
                skin_campaign_data.get("name", "Неизвестно")
            )
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для колекции {skin_campaign_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса колекции: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON колекции: {e}")
    return "Неизвестно"

def translate_record_level(record_lvl_id: int, lang: str = settings['apiLangGlobal']) -> tuple:
    if record_lvl_id is None:
        return "Неизвестно", "Неизвестно", "Неизвестно"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/record/{record_lvl_id}",
            params={"lang": lang},
            timeout=10,
        )
        if resp.status_code == 200:
            record_data = resp.json().get("record", {})
            return (
                record_data.get("name", "Неизвестно"),
                record_data.get("minPoints", "Неизвестно"),
                record_data.get("maxPoints", "Неизвестно")
            )
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для уровня {record_lvl_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса уровня: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON уровень: {e}")
    return "Неизвестно", "Неизвестно", "Неизвестно"     

def translate_spray_id(spray_id: int, lang: str = settings['apiLangGlobal']) -> tuple:
    if spray_id is None:
        return "Неизвестно", "Неизвестно", "Неизвестно"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/spray/{spray_id}",
            params={"lang": lang},
            timeout=10,
        )
        if resp.status_code == 200:
            spray_data = resp.json().get("spray", {})
            return(
                spray_data.get("name", "Неизвестно"),
                spray_data.get("character", "Неизвестно"),
                spray_data.get("skin", "Неизвестно"),
                spray_data.get("rarity", "Неизвестно")
            )
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для уровня {spray_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса уровня: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON: {e}")
    return "Неизвестно", "Неизвестно", "Неизвестно"     

def translate_brawler_class_id(class_id: int, lang: str = settings['apiLangGlobal']) -> tuple:
    if class_id is None:
        return "Неизвестно", "Неизвестно", "Неизвестно"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/class/{class_id}",
            params={"lang": lang},
            timeout=10,
        )
        if resp.status_code == 200:
            spray_data = resp.json().get("class", {})
            return(
                spray_data.get("name", "Неизвестно"),
                spray_data.get("brawlers", "Неизвестно"),
            )
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для класса {class_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса уровня: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON: {e}")
    return "Неизвестно", "Неизвестно", "Неизвестно"     

def translate_skin_rarity(skin_rarity_id: int, lang: str = settings['apiLangGlobal']) -> str:
    if skin_rarity_id is None:
        return "Неизвестно", "Неизвестно", "Неизвестно"


def translate_skin_rarity(skin_rarity_id: int, lang: str = settings['apiLangGlobal']) -> str:
    if skin_rarity_id is None:
        return "Неизвестно", "Неизвестно", "Неизвестно"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/skin_rarity/{skin_rarity_id}",
            params={"lang": lang},
            timeout=10,
        )
        if resp.status_code == 200:
            skin_rarity_data = resp.json().get("skinRarity", {})
            return (
                skin_rarity_data.get("name", "Неизвестно"),
                skin_rarity_data.get("price", "Неизвестно"),
                skin_rarity_data.get("chromaPrice", "Неизвестно")
            )
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для {skin_rarity_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON: {e}")
    return "Неизвестно", "Неизвестно", "Неизвестно"

def translate_gamemode_id(gamemode_id: int, lang: str = settings['apiLangGlobal']) -> str:
    if gamemode_id is None:
        return "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/gamemode/{gamemode_id}",
            params={"lang": lang},
            timeout=10,
        )
        if resp.status_code == 200:
            gamemode_data = resp.json().get("gamemode", {})
            return (
                gamemode_data.get("name", "Неизвестно"),
                gamemode_data.get("desc", "Неизвестно"),
                gamemode_data.get("format", "Неизвестно"),
                gamemode_data.get("overtime", "Неизвестно"),
                gamemode_data.get("overtimeText", "Неизвестно"),
                gamemode_data.get("battleTime", "Неизвестно"),
                gamemode_data.get("respawnTime", "Неизвестно"),
                gamemode_data.get("TeamSize", "Неизвестно"),
                gamemode_data.get("TeamCount", "Неизвестно"),
                gamemode_data.get("IsBlockedFromFriendlyRoom", "Неизвестно"),
                gamemode_data.get("isTrophyMode", "Неизвестно"),
            )
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для {gamemode_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON: {e}")
    return "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно"

def translate_map_id(map_id: int, lang: str = settings['apiLangGlobal']) -> str:
    if map_id is None:
            return "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "SUPERCELL"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/maps/{map_id}",
            params={"lang": lang},
            timeout=10,
        )
        if resp.status_code == 200:
            map_data = resp.json().get("map", {})
            return (
                map_data.get("name", "Неизвестно"),
                map_data.get("codename", "Неизвестно"),
                map_data.get("gameMode", "Неизвестно"),
                map_data.get("theme", "Неизвестно"),
                map_data.get("disabled", "Неизвестно"),
                map_data.get("communityCredit", "SUPERCELL")
            )
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для {map_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON: {e}")
    return "Неизвестно", "Неизвестно", "Неизвестно", "SUPERCELL"

def translate_map_theme_id(map_theme_id: int, lang: str = settings['apiLangGlobal']) -> str:
    if map_theme_id is None:
            return "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно", "SUPERCELL"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/location_themes/{map_theme_id}",
            params={"lang": lang},
            timeout=10,
        )
        if resp.status_code == 200:
            map_data = resp.json().get("locationTheme", {})
            return (
                map_data.get("name", "Неизвестно"),
                map_data.get("MapWidth", "Неизвестно"),
                map_data.get("MapHeight", "Неизвестно"),
                map_data.get("disabled", "Неизвестно"),
            )
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для {map_theme_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON: {e}")
    return "Неизвестно", "Неизвестно", "Неизвестно", "Неизвестно"

def translate_map_environment_id(map_environment_id: int, lang: str = settings['apiLangGlobal']) -> str:
    if map_environment_id is None:
            return "Неизвестно", "Неизвестно", "Неизвестно"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/map_environments/{map_environment_id}",
            params={"lang": lang},
            timeout=10,
        )
        if resp.status_code == 200:
            map_data = resp.json().get("mapEnvironment", {})
            themes = map_data.get("themes", map_data.get("theme", "Неизвестно"))
            return (
                map_data.get("name", "Неизвестно"),
                map_data.get("mode", "Неизвестно"),
                themes,
            )
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для {map_environment_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON: {e}")
    return "Неизвестно", "Неизвестно", "Неизвестно"

def translate_modifier_id(modifier_id: int, lang: str = settings['apiLangGlobal']) -> str:
    if modifier_id is None:
            return "Неизвестно", "Неизвестно"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/modifiers/{modifier_id}",
            params={"lang": lang},
            timeout=10,
        )
        if resp.status_code == 200:
            modifier_data = resp.json().get("modifier", {})
            return (
                modifier_data.get("name", "Неизвестно"),
                modifier_data.get("desc", "Неизвестно"),
            )
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для {modifier_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON: {e}")
    return "Неизвестно", "Неизвестно"

def translate_frame_id(frame_id: int, lang: str = settings['apiLangGlobal']) -> str:
    if frame_id is None:
            return "Неизвестно", "Неизвестно"

    try:
        resp = requests.get(
            f"{UNOFFICIAL_BASE}/frame/{frame_id}",
            params={"lang": lang},
            timeout=10,
        )
        if resp.status_code == 200:
            frame_data = resp.json().get("frame", {})
            return (
                frame_data.get("name", "Неизвестно"),
                frame_data.get("type", "Неизвестно"),
            )
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {resp.status_code} для {frame_id}")
    except requests.RequestException as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса: {e}")
    except ValueError as e:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON: {e}")
    return "Неизвестно", "Неизвестно"


# ID TRANSATION END

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '============================================================================================================================================')
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                        _____ _____    _______                  _       _                   ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                       │_   _│  __ ╲  │__   __│                │ │     │ │                  ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                         │ │ │ │  │ │    │ │_ __ __ _ _ __  ___│ │ __ _│ │_ ___  _ __       ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                         │ │ │ │  │ │    │ │ '__╱ _` │ '_ ╲╱ __│ │╱ _` │ __╱ _ ╲│ '__│      ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                        _│ │_│ │__│ │    │ │ │ │ (_│ │ │ │ ╲__ ╲ │ (_│ │ ││ (_) │ │         ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                       │_____│_____╱     │_│_│  ╲__,_│_│ │_│___╱_│╲__,_│╲__╲___╱│_│         ")

print(Fore.LIGHTGREEN_EX + "┌")
id_input = input(Fore.LIGHTGREEN_EX + "└> Введите любое ID из API и узнайте к чему оно относится: ")
print("\n")

if id_input.lower().startswith("0xf"):
    print(Fore.CYAN + "ТИП: NAME COLOUR ARGB")
    color_name, color_rgb, color_gradient_id = translate_name_color_argb(id_input)
    print(Fore.CYAN + "Градиент имени: " + Fore.WHITE + f"{color_name}")
    print(Fore.CYAN + "RGB цвет имени: " + Fore.WHITE + f"{color_rgb}")
    print(Fore.CYAN + "ID градиента: " + Fore.WHITE + f"{color_gradient_id}")

elif id_input.startswith("160"):
    print(Fore.CYAN + "ТИП: BRAWLER ID")
    brawler_name = translate_brawler_id(int(id_input))
    print(Fore.CYAN + "API Name: " + Fore.WHITE + f"{brawler_name}")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://github.com/lot-xq/BSInfo-CDN/blob/main/brawlers/portrait/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("520"):
    print(Fore.CYAN + "ТИП: PIN ID")
    pin_name = translate_bc_pin_id(int(id_input))
    print(Fore.CYAN + f"API название пина: " + Fore.WHITE + f"{pin_name}")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/emote/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("760"):
    print(Fore.CYAN + "ТИП: TITLE ID")
    title_name, title_gradient = translate_title_id(int(id_input))
    print(Fore.CYAN + f"API название титула: " + Fore.WHITE + f"{title_name}")
    print(Fore.CYAN + f"API градиент титула: " + Fore.WHITE + f"{title_gradient}")

elif id_input.startswith("850"):
    battle_card_name, battle_card_type = translate_frame_id(int(id_input))
    print(Fore.CYAN + "ТИП: BATTLE CARD ID")
    print(Fore.CYAN + f"API название БК: " + Fore.WHITE + f"{battle_card_name}")
    print(Fore.CYAN + f"Тип БК: " + Fore.WHITE + f"{battle_card_type}")

elif id_input.startswith("570"):
    print(Fore.CYAN + "ТИП: SKIN CAMPAIGN ID")
    skin_campaign_name = translate_skin_campaign(int(id_input))
    print(Fore.CYAN + "API Name: " + Fore.WHITE + f"{skin_campaign_name}")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/skin_part_of/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("860"):
    print(Fore.CYAN + "ТИП: SKIN RARITY ID")
    skin_rarity_name, skin_rarity_price, skin_rarity_chrome_price = translate_skin_rarity(int(id_input))
    print(Fore.CYAN + "API Name: " + Fore.WHITE + f"{skin_rarity_name}")
    print(Fore.CYAN + "Цена: " + Fore.WHITE + f"{skin_rarity_price} гемов")
    print(Fore.CYAN + "Цена за расскраску: " + Fore.WHITE + f"{skin_rarity_chrome_price} гемов")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/skin_rarity/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("800"):
    print(Fore.CYAN + "ТИП: CLUB BADGE ID")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/club_badges/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("480"):
    print(Fore.CYAN + "ТИП: GAMEMODE ID")
    gamemode_name, gamemode_description, gamemode_format, gamemode_overtime, gamemode_overtime_text, gamemode_battle_time, gamemode_respawn_time, gamemode_team_size, gamemode_team_count, gamemode_is_blocked_from_friendly_room, gamemode_is_trophy_mode = translate_gamemode_id(int(id_input))
    print(Fore.CYAN + "API Name: " + Fore.WHITE + f"{gamemode_name}")
    print(Fore.CYAN + "Описание: " + Fore.WHITE + f"{gamemode_description}")
    print(Fore.CYAN + "Формат: " + Fore.WHITE + f"{gamemode_format}")
    print(Fore.CYAN + "Овертайм: " + Fore.WHITE + f"{gamemode_overtime}, {gamemode_overtime_text}")
    print(Fore.CYAN + "Длительность боя: " + Fore.WHITE + f"{gamemode_battle_time} секунд")
    print(Fore.CYAN + "Респавн: " + Fore.WHITE + f"{gamemode_respawn_time} секунд")
    print(Fore.CYAN + "Игроков в команде: " + Fore.WHITE + f"{gamemode_team_size}")
    print(Fore.CYAN + "Количество команд: " + Fore.WHITE + f"{gamemode_team_count}")
    print(Fore.CYAN + "Скрыт в дружественных боях: " + Fore.WHITE + f"{gamemode_is_blocked_from_friendly_room}")
    print(Fore.CYAN + "Даёт кубки: " + Fore.WHITE + f"{gamemode_is_trophy_mode}")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/gamemode/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("230"):
    print(Fore.CYAN + "ТИП: GADGET / STAR POWER / HYPERCHARGE ID")
    gadget_name, gadget_description = translate_gadget_id(int(id_input))
    print(Fore.CYAN + f"API название способности: " + Fore.WHITE + f"{gadget_name}")
    print(Fore.CYAN + f"Описание способности: " + Fore.WHITE + f"{gadget_description}")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/gadget/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("680"):
    print(Fore.CYAN + "ТИП: SPRAY ID")
    spray_name, spray_brawler, spray_skin, spray_rarity = translate_spray_id(int(id_input))
    print(Fore.CYAN + f"API название: " + Fore.WHITE + f"{spray_name}")
    print(Fore.CYAN + f"Пренадлежит Бравлеру (codename): " + Fore.WHITE + f"{spray_brawler}")
    print(Fore.CYAN + f"Пренадлежит Скину (codename): " + Fore.WHITE + f"{spray_skin}")
    print(Fore.CYAN + f"Редкость Спрея: " + Fore.WHITE + f"{spray_rarity}")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/spray/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("900"):
    print(Fore.CYAN + "ТИП: BRAWLER CLASS ID")
    class_name, class_brawlers = translate_brawler_class_id(int(id_input))
    print(Fore.CYAN + f"API название: " + Fore.WHITE + f"{class_name}")
    if isinstance(class_brawlers, list):
        class_brawlers = "\n".join(
            f"{brawler.get('name', 'Неизвестно')}" + Fore.LIGHTBLUE_EX + " / " + Fore.CYAN + f"{brawler.get('cdn', 'Неизвестно')}" + Fore.LIGHTBLACK_EX + f" [{brawler.get('id', 'Неизвестно')}]" + Fore.WHITE
            for brawler in class_brawlers
            if isinstance(brawler, dict)
        )
    print(Fore.CYAN + "Бравлеры в классе: \n\n" + Fore.WHITE + f"{class_brawlers}\n")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/class/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("620"):
    print(Fore.CYAN + "ТИП: GEAR ID")
    gear_name, gear_description = translate_gear_id(int(id_input))
    print(Fore.CYAN + f"API название снаряжения: " + Fore.WHITE + f"{gear_name}")
    print(Fore.CYAN + f"Описание снаряжения: " + Fore.WHITE + f"{gear_description}")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/gears/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("430"):
    print(Fore.CYAN + "ТИП: NAME COLOUR ID")
    color_name, color_rgb, color_gradient_id = translate_name_color_id(int(id_input))
    print(Fore.CYAN + "Градиент имени: " + Fore.WHITE + f"{color_name}")
    print(Fore.CYAN + "RGB цвет имени: " + Fore.WHITE + f"{color_rgb}")
    print(Fore.CYAN + "ID градиента: " + Fore.WHITE + f"{color_gradient_id}")

elif id_input.startswith("150"):
    map_name, map_codename, map_gamemode, map_theme, map_disabled, map_author = translate_map_id(int(id_input))
    print(Fore.CYAN + "ТИП: MAP ID")
    print(Fore.CYAN + "API Name: " + Fore.WHITE + f"{map_name}")
    print(Fore.CYAN + "API Codename: " + Fore.WHITE + f"{map_codename}")
    print(Fore.CYAN + "Режим: " + Fore.WHITE + f"{map_gamemode} | {translate_gamemode_id(int(map_gamemode))[0]}")
    print(Fore.CYAN + "Тема: " + Fore.WHITE + f"{map_theme} | {translate_map_theme_id(int(map_theme))[0]}")
    print(Fore.CYAN + "Карта недоступна: " + Fore.WHITE + f"{map_disabled}")
    print(Fore.CYAN + "Автор карты: " + Fore.WHITE + f"{map_author}")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/locations/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("470"):
    map_theme_name, map_theme_width, map_theme_height, map_theme_disabled = translate_map_theme_id(int(id_input))
    print(Fore.CYAN + "ТИП: MAP THEME ID")
    print(Fore.CYAN + "API Name: " + Fore.WHITE + f"{map_theme_name}")
    print(Fore.CYAN + "Ширина карты: " + Fore.WHITE + f"{map_theme_width}")
    print(Fore.CYAN + "Высота карты: " + Fore.WHITE + f"{map_theme_height}")
    print(Fore.CYAN + "Тема недоступна: " + Fore.WHITE + f"{map_theme_disabled}")

elif id_input.startswith("540"):
    map_environment_name, map_environment_mode, map_environment_theme = translate_map_environment_id(int(id_input))
    print(Fore.CYAN + "ТИП: MAP ENVIRONMENT ID")
    print(Fore.CYAN + "API Name: " + Fore.WHITE + f"{map_environment_name}")
    modes = map_environment_mode if isinstance(map_environment_mode, list) else [map_environment_mode]
    themes = map_environment_theme if isinstance(map_environment_theme, list) else [map_environment_theme]
    mode_details = ", ".join(
        f"{mode} | {translate_gamemode_id(int(mode))[0]}"
        for mode in modes
        if str(mode).isdigit()
    ) or "Неизвестно"
    theme_details = ", ".join(
        f"{theme} | {translate_map_theme_id(int(theme))[0]}"
        for theme in themes
        if str(theme).isdigit()
    ) or "Неизвестно"
    print(Fore.CYAN + "Режим: " + Fore.WHITE + mode_details)
    print(Fore.CYAN + "Тема: " + Fore.WHITE + theme_details)
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/map_environments/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("1110"):
    modifier_name, modifier_description = translate_modifier_id(int(id_input))
    print(Fore.CYAN + "ТИП: MODIFIER ID")
    print(Fore.CYAN + "API Name: " + Fore.WHITE + f"{modifier_name}")
    print(Fore.CYAN + "Описание: " + Fore.WHITE + f"{modifier_description}")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/modifiers/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("340"):
    print(Fore.CYAN + "ТИП: RECORD LEVEL ID")
    record_name, min_points, max_points = translate_record_level(int(id_input))
    print(Fore.CYAN + "API Name: " + Fore.WHITE + f"{record_name}")
    print(Fore.CYAN + "Минимальные очки рекордов: " + Fore.WHITE + f"{min_points}")
    print(Fore.CYAN + "Максимальные очки рекордов: " + Fore.WHITE + f"{max_points}")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/records/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

elif id_input.startswith("280"):
    print(Fore.CYAN + "ТИП: ICON ID")
    icon_name = translate_player_thumbnail_name(int(id_input))
    print(Fore.CYAN + f"API название иконки: " + Fore.WHITE + f"{icon_name}")
    print(Fore.CYAN + "CDN: " + Fore.WHITE + f"https://cdn.bsinfox.com/player_icon/{id_input}.png" + Fore.CYAN + " (КЛИКАБЕЛЬНАЯ ССЫЛКА)")

else: 
    print(Fore.LIGHTRED_EX + "Неизвестный ID. Пожалуйста, убедитесь, что вы ввели правильный ID из APIs. Пока что не все ID поддерживаются.")


print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n\n===============================')
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f'Made By t.me/Qlexx998bs | github.com/qlexx998 | {brawltoolboxPY_version} [BSInfoX API + Official Brawl Stars API]')
menuInput = input("\nНажмите [Enter] для выхода в меню: ")
if menuInput.lower() == 'enter' or menuInput == '':
    import menu
