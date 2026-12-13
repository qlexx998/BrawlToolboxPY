import brawlstats
from colorama import Fore, Back, init, Style
init(autoreset=True)
from settings import settings_v1_2_0
from clubs_manager import display_control_panel

client = brawlstats.Client(settings_v1_2_0["api_token"])
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '============================================================================================================================================')
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                                ___ _   _   _ ___         ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                               / __| | | | | | _ )___     ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                              | (__| |_| |_| | _ (_-<     ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                               \___|____\___/|___/__/     ")


print(Style.BRIGHT + Fore.LIGHTGREEN_EX + '                                                                   -  КОММАНДЫ  - \n')
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + "                    1. /stag" + Fore.WHITE + " - Использовать главный сохраненный тег" + Style.BRIGHT + Fore.LIGHTCYAN_EX + "                 2. /rtag" + Fore.WHITE + " - Сгенерировать случайный тег" + Fore.LIGHTBLACK_EX + " (Может не работать)\n")

stag = settings_v1_2_0["mainSavedClubTAG"]

print(Fore.LIGHTGREEN_EX + "┌")
input2 = input(Fore.LIGHTGREEN_EX + "└> Введите Тег или используйте Команду: ")

if input2.strip() == '/stag':
    if stag:
        input2 = stag
        print(Fore.LIGHTGREEN_EX + f"Использован сохраненный тег: {input2}")
    else:
        print(Fore.LIGHTRED_EX + "Сохраненный тег не установлен!")
        input2 = input(Fore.LIGHTGREEN_EX + "Введите тег клуба: ")
elif input2.strip() == '/ltag':
    selected_tag = display_control_panel()
    if selected_tag:
        input2 = selected_tag
        print(Fore.LIGHTGREEN_EX + f"Выбран клуб: {input2}")
    else:
        print(Fore.LIGHTYELLOW_EX + "Панель закрыта без выбора")
        input2 = input(Fore.LIGHTGREEN_EX + "Введите тег клуба: ")

club = client.get_club(input2)
    
club_type = club.type
if club_type == "open":
        club_type = "Открытый"
elif club_type == "inviteOnly":
        club_type = "По приглашению"
elif club_type == "closed":
        club_type = "Закрытый"
    
print(f"{club.name} | {club.tag}\n")
print(Fore.MAGENTA + f"Тип: {club_type}")
print(Fore.LIGHTYELLOW_EX + f"Кубки: {club.trophies} (Треб. для входа: {club.required_trophies})")
print(Fore.GREEN + f"Участники: {len(club.members)}/30")
print(Fore.WHITE + f"Описание: {club.description}")
print(Fore.BLUE + f"ID иконки: {club.badge_id}")
print(Fore.GREEN + f"Фемели Френдли клуб: {club.isFamilyFriendly}")
    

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
        (11249,  Fore.YELLOW),
        (11250, Fore.GREEN),
        (50000, Fore.GREEN)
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
        + Fore.WHITE          + f"  |   Цвет ника: {member.name_color} | "
        + Fore.LIGHTBLUE_EX   + f"Ранговое Эло: "
        + current_color       + f"{ranked_elo}"
        + Fore.WHITE   + f"  |  Рекорд Эло" + Fore.LIGHTBLUE_EX + f" (все время): "
        + alltime_color       + f"{all_time_ranked_elo}"
    )

menuInput = input("\n\nНажмите [Enter] для выхода в меню: ")
if menuInput == '':
    import menu