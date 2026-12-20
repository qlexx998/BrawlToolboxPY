settings_v1_3_0 = {
   "api_token": "", # -> developer.brawlstars.com                         \ type: ignore
   "mainSavedTAG": "", # Ваш главный сохраненный тег игрока
   "mainSavedClubTAG": "", # Ваш главный сохраненный тег клуба
   "apiLangGlobal": "ru", # Язык API (Рекомендуется ru)
   "always_show_progress_playerStats": "n", # Всегда показывать прогресс в статистике игрока без подтверждения (y/n)
   "always_show_battleLog_playerStats": "n", # Всегда показывать лог боев без подтверждения (y/n)
   "always_show_brawlers_playerStats": "n", # Всегда показывать статистику бравлеров без подтверждения (y/n)
   "defaultBrawlerFilter": "T", # Фильтр бравлеров по умолчанию (T/HT/HW/W/L/P/N)
   "defaultGTMtime": "2" # Часовой пояс GTM по умолчанию 
}









# // View settings from menu
def show_settings():
    from colorama import Fore, init, Style

    init(autoreset=True)
    print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '============================================================================================================================================')
    print(Style.BRIGHT + Fore.LIGHTGREEN_EX + '                                                                   -  ТЕКУЩИЕ НАСТРОЙКИ  - \n')

    if settings_v1_3_0["api_token"] == "":
        print(Style.BRIGHT + Fore.LIGHTRED_EX + '● API_TOKEN не установлен!')
    else:
        print(Style.BRIGHT + Fore.CYAN + '● API_TOKEN: ' + Fore.WHITE + "Присутствует")
    print(Style.BRIGHT + Fore.CYAN + '● Главный сохранённый тег игрока: ' + Fore.WHITE + settings_v1_3_0["mainSavedTAG"])
    print(Style.BRIGHT + Fore.CYAN + '● Главный сохранённый тег клуба: ' + Fore.WHITE + settings_v1_3_0["mainSavedClubTAG"])
    print(Style.BRIGHT + Fore.CYAN + '● Язык API: '+ Fore.WHITE + settings_v1_3_0["apiLangGlobal"])
    print(Style.BRIGHT + Fore.CYAN + '● Всегда показывать прогресс в статистике игрока без подтверждения: ' + Fore.WHITE + settings_v1_3_0["always_show_progress_playerStats"])
    print(Style.BRIGHT + Fore.CYAN + '● Всегда показывать лог боев без подтверждения: ' + Fore.WHITE + settings_v1_3_0["always_show_battleLog_playerStats"])
    print(Style.BRIGHT + Fore.CYAN + '● Всегда показывать статистику бравлеров без подтверждения: ' + Fore.WHITE + settings_v1_3_0["always_show_brawlers_playerStats"])
    print(Style.BRIGHT + Fore.CYAN + '● Фильтр бравлеров по умолчанию: ' + Fore.WHITE + settings_v1_3_0["defaultBrawlerFilter"])
    print(Style.BRIGHT + Fore.CYAN + '● Часовой пояс GTM по умолчанию: ' + Fore.WHITE + settings_v1_3_0["defaultGTMtime"])
    print(Style.BRIGHT + Fore.WHITE + '\n\nЧтобы изменить настройки, откройте файл "' + Fore.CYAN + 'settings.py' + Fore.WHITE + '" и внесите изменения. После этого сохраните файл.')

    print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n\n===============================')
    print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + 'Made By @Qlexx998bs | v1.3.0  [BSInfoX API + Official Brawl Stars API]')
    menuInput = input("\nНажмите [Enter] для выхода в меню: ")
    if menuInput.lower() == 'enter' or menuInput == '':
        import menu