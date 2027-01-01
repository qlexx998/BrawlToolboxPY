import re
from concurrent.futures import ThreadPoolExecutor
import brawlstats
import requests
from colorama import Fore, Back, init, Style
init(autoreset=True)
from datetime import datetime, timezone, timedelta
from settings import brawltoolboxPY_version, settings
import random
from tags_manager import display_control_panel

client = brawlstats.Client(settings["api_token"])

profile = client.get_profile("#90PGJRQCQ")

current_ranked_season = profile.rankedSeasonId

UNOFFICIAL_BASE = "https://api.BSInfoX.com"

def find_brawler_id(brawler_name):
    try:
        response = requests.get(
            f"{UNOFFICIAL_BASE}/brawlers",
            params={"lang": settings["apiLangGlobal"], "level": 11},
            timeout=10,
        )
        if response.status_code != 200:
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {response.status_code} для brawlers")
            return None

        response_data = response.json()
        if not isinstance(response_data, dict):
            print(Fore.LIGHTBLACK_EX + "[BSInfoX API] Некорректный формат brawlers")
            return None
        brawlers = response_data.get("brawlers", [])
        if isinstance(brawlers, list):
            requested_name = brawler_name.strip().casefold()
            for brawler in brawlers:
                if (
                    isinstance(brawler, dict)
                    and isinstance(brawler.get("name"), str)
                    and brawler["name"].strip().casefold() == requested_name
                ):
                    return brawler.get("id")
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Боец «{brawler_name}» не найден")
    except requests.RequestException as error:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса brawlers: {error}")
    except ValueError as error:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON brawlers: {error}")
    return None


def fetch_leaderboard(endpoint, region):
    try:
        response = requests.get(
            f"{UNOFFICIAL_BASE}/leaderboard/{endpoint}",
            params={"region": region, "lang": settings["apiLangGlobal"]},
            timeout=10,
        )
        if response.status_code != 200:
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {response.status_code} для лидерборда")
            return None

        response_data = response.json()
        if not isinstance(response_data, dict):
            print(Fore.LIGHTBLACK_EX + "[BSInfoX API] Некорректный формат лидерборда")
            return None
        data = response_data.get("data", {})
        entries = data.get("entries", []) if isinstance(data, dict) else []
        if not isinstance(entries, list) or not all(isinstance(entry, dict) for entry in entries):
            print(Fore.LIGHTBLACK_EX + "[BSInfoX API] Некорректный формат лидерборда")
            return None
        return entries
    except requests.RequestException as error:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса лидерборда: {error}")
    except ValueError as error:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON лидерборда: {error}")
    return None


def display_leaderboard(entries, limit, show_prestige=True):
    for player in entries[:limit]:
        line = (
            Fore.MAGENTA + f"\nТОП {player.get('rank', '?')} | "
            + Fore.WHITE + f"{player.get('name', 'Неизвестно')} - {player.get('tag', 'Неизвестно')} |"
            + Fore.LIGHTYELLOW_EX + f" {player.get('score', 0)} кубков"
        )
        if show_prestige:
            line += Fore.WHITE + f" | " + Fore.CYAN + f"Престижи: {player.get('totalPrestigeLevel', 0)}"
        print(line)


def elo_color(elo):
    if not isinstance(elo, (int, float)):
        return Fore.WHITE
    ranges = [
        (1499, Fore.WHITE),
        (2999, Fore.LIGHTYELLOW_EX),
        (4499, Fore.LIGHTCYAN_EX),
        (5999, Fore.MAGENTA),
        (8249, Fore.RED),
        (11249, Fore.GREEN),
        (11250, Fore.BLACK),
        (50000, Fore.BLACK),
    ]
    for threshold, color in ranges:
        if elo <= threshold:
            return color
    return Fore.WHITE


def display_ranked_leaderboard(entries, limit):
    for player in entries[:limit]:
        ranked = player.get("ranked", {})
        if not isinstance(ranked, dict):
            ranked = {}
        elo = ranked.get("elo")
        rank_name = ranked.get("rankName", "Неизвестно")
        elo_display = elo if isinstance(elo, (int, float)) else "?"
        color = elo_color(elo)
        print(
            Fore.MAGENTA + f"\nТОП {player.get('rank', '?')} | "
            + Fore.WHITE + f"{player.get('name', 'Неизвестно')} - {player.get('tag', 'Неизвестно')} | "
            + color + f"{rank_name} | ЭЛО: {elo_display}"
        )

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '============================================================================================================================================')
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                        _    ___   _   ___  ___ ___ ___  ___   _   ___ ___         ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                        | |  | __| /_\ |   \| __| _ \ _ )/ _ \ /_\ | _ \   \ ___    ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                        | |__| _| / _ \| |) | _||   / _ \ (_) / _ \|   / |) (_-<    ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                        |____|___/_/ \_\___/|___|_|_\___/\___/_/ \_\_|_\___//__/    ")



print(Style.BRIGHT + Fore.LIGHTGREEN_EX + '\n                                                                        -  Типы Лидербордов  - ')
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + "                    1." + Fore.LIGHTYELLOW_EX + " Общие кубки" + Fore.WHITE + " ● "+ Fore.CYAN + "Глобал/Регион" + Style.BRIGHT + Fore.LIGHTCYAN_EX + "                                                   2." + Fore.LIGHTYELLOW_EX + " Кубки на бравлере" + Fore.WHITE + " ● "+ Fore.CYAN + "Глобал/Регион")
print("\n")
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + "                    3." + Fore.LIGHTYELLOW_EX + " Кубки" + Fore.WHITE + " ● "+ Fore.CYAN + "Глобал/Регион" + Style.BRIGHT + Fore.LIGHTCYAN_EX + "                                                         4." + Fore.MAGENTA + " Ранкед" + Fore.WHITE + " ● " + Fore.LIGHTGREEN_EX + "Текущий сезон" + Fore.WHITE + " ● "+ Fore.CYAN + "Глобал/Регион")
print("\n")
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + "                    5." + Fore.MAGENTA + " Ранкед" + Fore.WHITE + " ● " + Fore.LIGHTGREEN_EX + "Выбрать сезон" + Fore.WHITE + " ● "+ Fore.CYAN + "Глобал/Регион" + Style.BRIGHT + Fore.LIGHTCYAN_EX + "                                        6." + Fore.WHITE + " [Архив] " + Fore.LIGHTYELLOW_EX + "Общие кубки" + Fore.WHITE + " ● "+ Fore.CYAN + "Глобал/Регион")
print("\n")
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + "                    7." + Fore.WHITE + " [Архив] " + Fore.LIGHTYELLOW_EX + "Кубки на бравлере" + Fore.WHITE + " ● "+ Fore.CYAN + "Глобал/Регион")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + '┌')
leaderboardType = input(
    Style.BRIGHT + Fore.LIGHTGREEN_EX
    + "└> Выберите тип лидерборда: "
)

if leaderboardType in ("1", "2", "3", "4", "5", "6", "7"):
    regionType = input(
        Fore.CYAN + 
        "\n1" + Fore.WHITE + " - Глобальный\n"
        + Fore.CYAN + "2" + Fore.WHITE + " - Региональный (например, US или RU)\n"
        + Fore.LIGHTGREEN_EX + "┌\n"
        + Fore.LIGHTGREEN_EX + "└> Выберите тип региона: "

    )
    if regionType == "1":
        region = "global"
        regionDescription = "Глобальный"
        regionInput = None

    elif regionType == "2":
        regionInput = input(Fore.LIGHTGREEN_EX + "Введите регион (например, US или RU): ")
        region = regionInput.strip().lower()
        regionDescription = f"Региональный ({regionInput})"
    else:
        print(Fore.RED + "Неверный выбор региона. Запустите программу снова.")
        region = None

    if region is not None:
        limitInput = int(input(Fore.LIGHTGREEN_EX + "Введите лимит количества игроков для отображения (макс. 200): "))
        ranking = None

        if leaderboardType == "1":
            print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: {regionDescription} общий лидерборд (лимит {limitInput})")
            ranking = fetch_leaderboard("trophy", region)
        elif leaderboardType == "2":
            brawlerInput = input(Fore.LIGHTGREEN_EX + f"Введите имя бравлера на языке API ({settings['apiLangGlobal']}): ")
            brawler_id = find_brawler_id(brawlerInput)
            if brawler_id is not None:
                print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: {regionDescription} лидерборд бравлера {brawlerInput} (ID {brawler_id}, лимит {limitInput})")
                ranking = fetch_leaderboard(f"brawlers/{brawler_id}", region)
        elif leaderboardType == "3":
            print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: {regionDescription} лидерборд клубов (лимит {limitInput})")
            if regionInput is None:
                ranking = client.get_rankings(ranking='clubs', limit=limitInput)
            else:
                ranking = client.get_rankings(ranking='clubs', region=regionInput, limit=limitInput)
            for club in ranking:
                print(Fore.MAGENTA + f"\nТОП {club.rank} | " + Fore.WHITE + f"{club.name} - {club.tag} |" + Fore.LIGHTYELLOW_EX + f" {club.trophies} кубков " + Fore.WHITE + "| " + Fore.LIGHTGREEN_EX + f"Участников: {club.memberCount}")
            ranking = None
        elif leaderboardType == "4":
            print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: {regionDescription} ранкед-лидерборд текущего сезона {current_ranked_season} (лимит {limitInput})")
            ranking = fetch_leaderboard(f"ranked/{current_ranked_season}", region)
            if ranking is not None:
                display_ranked_leaderboard(ranking, limitInput)
                ranking = None
        elif leaderboardType == "5":
            seasonInput = input(Fore.LIGHTGREEN_EX + f"Введите ID сезона ранкед-лидерборда " + Fore.LIGHTBLACK_EX + f"[Текущий: {current_ranked_season}]: " + Fore.LIGHTGREEN_EX).strip()
            if seasonInput.isdigit() and int(seasonInput) > 0:
                season = int(seasonInput)
                print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: {regionDescription} ранкед-лидерборд сезона {season} (лимит {limitInput})")
                ranking = fetch_leaderboard(f"ranked/{season}", region)
                if ranking is not None:
                    display_ranked_leaderboard(ranking, limitInput)
                    ranking = None
            else:
                print(Fore.RED + "ID сезона должен быть положительным числом.")
        elif leaderboardType == "6":
            print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: {regionDescription} архивный общий лидерборд (лимит {limitInput})")
            ranking = fetch_leaderboard("all-time/trophy", region)
        elif leaderboardType == "7":
            brawlerInput = input(Fore.LIGHTGREEN_EX + f"Введите имя бравлера на языке API ({settings['apiLangGlobal']}): ")
            brawler_id = find_brawler_id(brawlerInput)
            if brawler_id is not None:
                print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: {regionDescription} архивный лидерборд бравлера {brawlerInput} (ID {brawler_id}, лимит {limitInput})")
                ranking = fetch_leaderboard(f"all-time/brawlers/{brawler_id}", region)

        if ranking is not None:
            display_leaderboard(ranking, limitInput, show_prestige=leaderboardType not in ("6", "7"))
else:
    print(Fore.RED + "Неверный выбор. Пожалуйста, выберите тип лидерборда от 1 до 7.")

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n\n===============================')
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f'Made By t.me/Qlexx998bs | github.com/qlexx998 | {brawltoolboxPY_version} [BSInfoX API + Official Brawl Stars API]')
menuInput = input("\nНажмите [Enter] для выхода в меню: ")
if menuInput.lower() == 'enter' or menuInput == '':
    import menu