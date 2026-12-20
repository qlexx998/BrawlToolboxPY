from asyncio import wait
import re
import brawlstats
from colorama import Fore, init, Style
from datetime import datetime, timezone, timedelta
from settings import settings, brawltoolboxPY_version
init(autoreset=True)
client = brawlstats.Client(settings["api_token"])

def convert_to_gmt2(time_str):
    dt = datetime.strptime(time_str, "%Y%m%dT%H%M%S.%fZ")
    dt = dt.replace(tzinfo=timezone.utc)
    gmt_offset = int(settings["defaultGTMtime"])
    dt_gmt = dt.astimezone(timezone(timedelta(hours=gmt_offset)))
    return dt_gmt.strftime(f"%Y-%m-%d %H:%M:%S GMT{gmt_offset:+}")

def strip_ansi(text):
    return re.sub(r'\x1b\[[0-9;]*m', '', text)

def pad_to(text, width):
    padding = max(0, width - len(strip_ansi(text)))
    return text + ' ' * padding

ROT_WIDTH = 32
REZ_WIDTH = 28
COL_GAP   = "   "

def build_event_block(event_item):
    start = convert_to_gmt2(event_item.start_time)
    end   = convert_to_gmt2(event_item.end_time)

    rot_lines = [
        Style.BRIGHT + Fore.LIGHTYELLOW_EX + "--- Ротация ---",
        Fore.LIGHTYELLOW_EX + f"СТАРТ: {start}",
        Fore.LIGHTYELLOW_EX + f"КОНЕЦ: {end}",
        Fore.LIGHTYELLOW_EX + f"Слот ID: {event_item.slot_id}",
    ]
    rez_lines = [
        Style.BRIGHT + Fore.CYAN + "--- Режим ---",
        Fore.CYAN + "Event ID: " + Fore.WHITE + str(event_item.event.id),
        Fore.CYAN + "Режим:    " + Fore.WHITE + str(event_item.event.mode),
        Fore.CYAN + "Карта:    " + Fore.WHITE + str(event_item.event.map),
    ]

    lines = []
    for r, m in zip(rot_lines, rez_lines):
        lines.append(pad_to(r, ROT_WIDTH) + "  " + m)
    return lines

BLOCK_WIDTH = ROT_WIDTH + 2 + REZ_WIDTH

client = brawlstats.Client(settings["api_token"])

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '============================================================================================================================================')
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                            _____   _____ _  _ _____           ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                            | __\\ \\ / / __| \\| |_   _|__     ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                            | _|  \\ V /| _|| .` | | |(_-<      ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                            |___|  \\_/ |___|_|\\_| |_|/__/     ")


events = list(client.get_event_rotation())

for i in range(0, len(events), 2):
    left_block  = build_event_block(events[i])
    right_block = build_event_block(events[i + 1]) if i + 1 < len(events) else [""] * 4

    print()
    for left_line, right_line in zip(left_block, right_block):
        print(pad_to(left_line, BLOCK_WIDTH) + COL_GAP + right_line)

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n\n===============================')
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f'Made By t.me/Qlexx998bs | github.com/qlexx998 | {brawltoolboxPY_version}  [BSInfoX API + Official Brawl Stars API]')
menuInput = input("\nНажмите [Enter] для выхода в меню: ")
if menuInput.lower() == 'enter' or menuInput == '':
    import menu