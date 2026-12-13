import brawlstats
from colorama import Fore, Back, init, Style
init(autoreset=True)
from settings import settings_v1_2_0

client = brawlstats.Client(settings_v1_2_0["api_token"])

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '============================================================================================================================================')
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                        _    ___   _   ___  ___ ___ ___  ___   _   ___ ___         ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                        | |  | __| /_\ |   \| __| _ \ _ )/ _ \ /_\ | _ \   \ ___    ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                        | |__| _| / _ \| |) | _||   / _ \ (_) / _ \|   / |) (_-<    ")
print(Style.BRIGHT + Fore.LIGHTGREEN_EX + "                                                        |____|___/_/ \_\___/|___|_|_\___/\___/_/ \_\_|_\___//__/    ")



rankingGlobalorRegion = input(Fore.LIGHTGREEN_EX + "                                                                   -   Выберите тип лидерборда  -\n" + Fore.CYAN + "                    1" + Fore.WHITE + " - Глобальный\n" + Fore.CYAN + "                    2" + Fore.WHITE + " - Региональный:\n" + Fore.LIGHTGREEN_EX + "┌\n" + Fore.LIGHTGREEN_EX + "└> Введите 1 или 2: ")

if rankingGlobalorRegion == "1":
    limitInput = int(input(Fore.LIGHTGREEN_EX + "\nВведите лимит количества игроков для отображения в лидерборде (макс. 200): "))
    rnkTypeInput = input(Fore.LIGHTGREEN_EX + "Выберите тип лидерборда:\n" + Fore.CYAN + "1" + Fore.WHITE + " - Общие кубки\n" + Fore.CYAN + "2" + Fore.WHITE + " - Лидерборд по бравлеру\n" + Fore.CYAN + "3" + Fore.WHITE + " - Клубы: ")

    if rnkTypeInput == "2":
        brawlerInput = input(Fore.LIGHTGREEN_EX + "Введите имя бравлера (На Английском): \n" + Fore.LIGHTGREEN_EX + "┌\n" + Fore.LIGHTGREEN_EX + "└> Введите имя бравлера: ")
        print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: Глобальный лидерборд бравлера {brawlerInput} (лимит {limitInput})")
        ranking = client.get_rankings(
            ranking='brawlers',
            limit=limitInput,
            brawler=brawlerInput
        )

    elif rnkTypeInput == "1":
        print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: Глобальный общий лидерборд (лимит {limitInput})")
        ranking = client.get_rankings(
            ranking='players',
            limit=limitInput,
        )

    elif rnkTypeInput == "3":
        print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: Глобальный лидерборд клубов (лимит {limitInput})")
        ranking = client.get_rankings(
            ranking='clubs',
            limit=limitInput,
        )
        for club in ranking:
            print(Fore.MAGENTA + f"\nТОП {club.rank} | " + Fore.WHITE + f"{club.name} - {club.tag} |" + Fore.LIGHTYELLOW_EX + f" {club.trophies} кубков | Участников: {club.memberCount}")
        ranking = None

    else:
        print(Fore.RED + "Неверный выбор типа лидерборда. Запустите программу снова.")
        raise SystemExit(1)

    if ranking is not None:
        for player in ranking:
            print(Fore.MAGENTA + f"\nТОП {player.rank} | " + Fore.WHITE + f"{player.name} - {player.tag} |" + Fore.LIGHTYELLOW_EX + f" {player.trophies} кубков")

elif rankingGlobalorRegion == "2":
    regionInput = input(Fore.LIGHTGREEN_EX + "\nВыберите регион: (Пример: 'US' для США, 'RU' для России): ")
    limitInput = int(input(Fore.LIGHTGREEN_EX + "Введите лимит количества игроков для отображения в лидерборде (макс. 200): "))
    rnkTypeInput = input(Fore.LIGHTGREEN_EX + "Выберите тип лидерборда:\n" + Fore.CYAN + "1" + Fore.WHITE + " - Общие кубки\n" + Fore.CYAN + "2" + Fore.WHITE + " - Лидерборд по бравлеру\n" + Fore.CYAN + "3" + Fore.WHITE + " - Клубы: ")
    brawlerInput = ""
    
    if rnkTypeInput == "2":
        brawlerInput = input(Fore.LIGHTGREEN_EX + "Введите имя бравлера (На Английском): ")

    if rnkTypeInput == "2":
        if brawlerInput:
            print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: Региональный лидерборд бравлера {brawlerInput} для региона {regionInput} (лимит {limitInput})")
            ranking = client.get_rankings(
                ranking='brawlers',
                region=regionInput,
                limit=limitInput,
                brawler=brawlerInput
            )
    elif rnkTypeInput == "1":
        print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: Региональный общий лидерборд для региона {regionInput} (лимит {limitInput})")
        ranking = client.get_rankings(
            ranking='players',
            region=regionInput,
            limit=limitInput,
        )
    elif rnkTypeInput == "3":
        print(Fore.LIGHTYELLOW_EX + f"\nПросматриваете: Региональный лидерборд клубов для региона {regionInput} (лимит {limitInput})")
        ranking = client.get_rankings(
            ranking='clubs',
            region=regionInput,
            limit=limitInput,
        )
        for club in ranking:
            print(Fore.MAGENTA + f"\nТОП {club.rank} | " + Fore.WHITE + f"{club.name} - {club.tag} |" + Fore.LIGHTYELLOW_EX + f" {club.trophies} кубков | Участников: {club.memberCount}")
        ranking = None
    else:
        print(Fore.RED + "Неверный выбор типа лидерборда. Запустите программу снова.")
        raise SystemExit(1)

    if ranking is not None:
        for player in ranking:
            print(Fore.MAGENTA + f"\nТОП {player.rank} | " + Fore.WHITE + f"{player.name} - {player.tag} |" + Fore.LIGHTYELLOW_EX + f" {player.trophies} кубков")

else:
    print(Fore.RED + "Неверный выбор. Пожалуйста, запустите программу снова и выберите 1 или 2.")

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n\n===============================')
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + 'Made By @Qlexx998bs | v1.2.0  [+BSInfoX API + Official Brawl Stars API]')
menuInput = input("\nНажмите [Enter] для выхода в меню: ")
if menuInput.lower() == 'enter' or menuInput == '':
    import menu