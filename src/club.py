import brawlstats
import requests
from colorama import Fore, Back, init, Style
from settings import settings
init(autoreset=True)
from settings import settings, brawltoolboxPY_version
from clubs_manager import display_control_panel

client = brawlstats.Client(settings["api_token"])
UNOFFICIAL_BASE = "https://api.BSInfoX.com"


def fetch_unofficial_club(member_tag: str, expected_club_tag: str) -> dict:
    clean_tag = member_tag.lstrip("#").upper()
    try:
        response = requests.get(
            f"{UNOFFICIAL_BASE}/player/{clean_tag}",
            params={"lang": settings["apiLangGlobal"]},
            timeout=10,
        )
        if response.status_code != 200:
            print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Статус {response.status_code} для тега {clean_tag}")
            return {}

        response_data = response.json()
        data = response_data.get("data", {}) if isinstance(response_data, dict) else {}
        unofficial_club = data.get("club", {}) if isinstance(data, dict) else {}
        if not isinstance(unofficial_club, dict):
            return {}
        
        returned_tag = unofficial_club.get("tag")
        if returned_tag and returned_tag.lstrip("#").upper() != expected_club_tag.lstrip("#").upper():
            return {}
        return unofficial_club
    except requests.RequestException as error:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Ошибка запроса клуба: {error}")
    except ValueError as error:
        print(Fore.LIGHTBLACK_EX + f"[BSInfoX API] Некорректный JSON клуба: {error}")
    return {}

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '============================================================================================================================================')
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                                ___ _   _   _ ___         ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                               / __| | | | | | _ )___     ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                              | (__| |_| |_| | _ (_-<     ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                               \___|____\___/|___/__/     ")

print(Style.BRIGHT + Fore.LIGHTGREEN_EX + '                                                                   -  КОММАНДЫ  - \n')
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + "                    1. /stag" + Fore.WHITE + " - Использовать главный сохраненный тег" + Style.BRIGHT + Fore.LIGHTCYAN_EX + "                 2. /rtag" + Fore.WHITE + " - Сгенерировать случайный тег" + Fore.LIGHTBLACK_EX + " (Может не работать)\n")
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + "                    3. /ltag" + Fore.WHITE + " - Открыть панель управления тегами" + Style.BRIGHT + Fore.LIGHTCYAN_EX + "                     4. /find" + Fore.WHITE + " - Найти клубы по имени\n")

stag = settings["main_Saved_ClubTAG"]

print(Fore.LIGHTGREEN_EX + "┌")
club_tag_input = input(Fore.LIGHTGREEN_EX + "└> Введите Тег или используйте Команду: ")

if club_tag_input.lower() == '/stag':
    if stag:
        club_tag_input = stag
        print(Fore.LIGHTGREEN_EX + f"Использован сохраненный тег: {club_tag_input}")
    else:
        print(Fore.LIGHTRED_EX + "Сохраненный тег не установлен!")
        club_tag_input = input(Fore.LIGHTGREEN_EX + "\nВведите тег клуба: ")
elif club_tag_input.lower() == '/ltag':
    selected_tag = display_control_panel("club")
    if selected_tag:
        club_tag_input = selected_tag
        print(Fore.LIGHTGREEN_EX + f"Выбран клуб: {club_tag_input}")
    else:
        print(Fore.LIGHTYELLOW_EX + "Панель закрыта без выбора")
        club_tag_input = input(Fore.LIGHTGREEN_EX + "\nВведите тег клуба: ")
elif club_tag_input.lower() == '/find':
    search_name = input(Fore.LIGHTGREEN_EX + "\nВведите имя клуба для поиска: ")
    print(Fore.LIGHTBLACK_EX + f"\nПоиск клубов с именем '{search_name}'...")
    try:
        search_response = requests.get(
            f"{UNOFFICIAL_BASE}/club/search",
            params={"query": search_name, "lang": settings["apiLangGlobal"]},
            timeout=10,
        )
        search_response.raise_for_status()
        search_data = search_response.json()
        if (
            not isinstance(search_data, dict)
            or not isinstance(search_data.get("data"), dict)
            or not isinstance(search_data["data"].get("clubs"), list)
            or any(not isinstance(club_data, dict) for club_data in search_data["data"]["clubs"])
        ):
            raise ValueError("Некорректный ответ поиска клубов")

        search_results = search_data["data"]["clubs"]
        if search_results:
            result_count = len(search_results)
            if result_count % 10 == 1 and result_count % 100 != 11:
                result_verb, club_form = "Найден", "клуб"
            elif result_count % 10 in (2, 3, 4) and result_count % 100 not in (12, 13, 14):
                result_verb, club_form = "Найдено", "клуба"
            else:
                result_verb, club_form = "Найдено", "клубов"
            print(Fore.LIGHTGREEN_EX + f"{result_verb} {result_count} {club_form}:")
            for club_data in search_results:
                print(
                    Fore.WHITE
                    + f" - {club_data.get('name', 'Неизвестно')}"
                    + f" | Тег: {club_data.get('tag', 'Неизвестно')}"
                    + f" | Тип: {club_data.get('type', 'Неизвестно')}"
                    + f" | " + Fore.LIGHTYELLOW_EX + f"Кубки: {club_data.get('trophies', 'Неизвестно')}" + Fore.WHITE
                    + f" | " + Fore.GREEN + f"Участники: {club_data.get('memberCount', 'Неизвестно')}" + Fore.WHITE
                    + f" | Код страны: {club_data.get('countryCode') or 'N/A'}"
                )
        else:
            print(Fore.LIGHTYELLOW_EX + "Клубы не найдены.")
    except (requests.RequestException, ValueError) as error:
        print(Fore.LIGHTRED_EX + f"Ошибка при поиске клубов: {error}")
    club_tag_input = input(Fore.LIGHTGREEN_EX + "\nВведите тег клуба: ")

club = client.get_club(club_tag_input)
    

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
print(" ● Фемели Френдли клуб: " + Fore.GREEN + f"{club.isFamilyFriendly}")
unofficial_club = fetch_unofficial_club(club.members[0].tag, club.tag) if club.members else {}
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
        (50000, Fore.BLACK),
    ]
    for threshold, color in ranges:
        if elo <= threshold:
            return color
    return Fore.WHITE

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

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n\n===============================')
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f'Made By t.me/Qlexx998bs | github.com/qlexx998 | {brawltoolboxPY_version} [BSInfoX API + Official Brawl Stars API]')
menuInput = input("\nНажмите [Enter] для выхода в меню: ")
if menuInput.lower() == 'enter' or menuInput == '':
    import menu
