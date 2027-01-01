settings = {
   "api_token": "", # -> developer.brawlstars.com                         \ type: ignore
   "main_Saved_playerTAG": "#", # Ваш главный сохраненный тег игрока
   "main_Saved_ClubTAG": "#", # Ваш главный сохраненный тег клуба
   "apiLangGlobal": "ru", # Язык API (Рекомендуется ru)
   "always_show_progress_playerStats": "n", # Всегда показывать прогресс в статистике игрока без подтверждения (y/n)
   "always_show_battleLog_playerStats": "n", # Всегда показывать лог боев без подтверждения (y/n)
   "always_show_brawlers_playerStats": "n", # Всегда показывать статистику бравлеров без подтверждения (y/n)
   "defaultBrawlerFilter": "T", # Фильтр бравлеров по умолчанию (T/HT/HW/W/L/P/N)
   "defaultGTMtime": "2" # Часовой пояс GTM по умолчанию 
}

brawltoolboxPY_version = "v2.1.0"







# menu.py
def show_settings():
    from colorama import Fore, init, Style

    init(autoreset=True)
    print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '============================================================================================================================================')
    print(Style.BRIGHT + Fore.LIGHTGREEN_EX + '                                                                   -  ТЕКУЩИЕ НАСТРОЙКИ  - \n')

    if settings["api_token"] == "":
        print(Style.BRIGHT + Fore.LIGHTRED_EX + '● API_TOKEN не установлен!')
    else:
        print(Style.BRIGHT + Fore.CYAN + '● API_TOKEN: ' + Fore.WHITE + "Присутствует")
    print(Style.BRIGHT + Fore.CYAN + '● Главный сохранённый тег игрока: ' + Fore.WHITE + settings["main_Saved_playerTAG"])
    print(Style.BRIGHT + Fore.CYAN + '● Главный сохранённый тег клуба: ' + Fore.WHITE + settings["main_Saved_ClubTAG"])
    print(Style.BRIGHT + Fore.CYAN + '● Язык API: '+ Fore.WHITE + settings["apiLangGlobal"])
    print(Style.BRIGHT + Fore.CYAN + '● Всегда показывать прогресс в статистике игрока без подтверждения: ' + Fore.WHITE + settings["always_show_progress_playerStats"])
    print(Style.BRIGHT + Fore.CYAN + '● Всегда показывать лог боев без подтверждения: ' + Fore.WHITE + settings["always_show_battleLog_playerStats"])
    print(Style.BRIGHT + Fore.CYAN + '● Всегда показывать статистику бравлеров без подтверждения: ' + Fore.WHITE + settings["always_show_brawlers_playerStats"])
    print(Style.BRIGHT + Fore.CYAN + '● Фильтр бравлеров по умолчанию: ' + Fore.WHITE + settings["defaultBrawlerFilter"])
    print(Style.BRIGHT + Fore.CYAN + '● Часовой пояс GTM по умолчанию: ' + Fore.WHITE + settings["defaultGTMtime"])
    print(Style.BRIGHT + Fore.WHITE + '\n\nЧтобы изменить настройки, откройте файл "' + Fore.CYAN + 'settings.py' + Fore.WHITE + '" и внесите изменения. После этого сохраните файл.')

    print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n\n===============================')
    print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f'Made By t.me/Qlexx998bs | github.com/qlexx998 | {brawltoolboxPY_version} [BSInfoX API + Official Brawl Stars API]')
    menuInput = input("\nНажмите [Enter] для выхода в меню: ")
    if menuInput.lower() == 'enter' or menuInput == '':
        import menu
