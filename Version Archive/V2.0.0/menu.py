import brawlstats
from random import randint
from colorama import Fore, Back, init, Style
from settings import brawltoolboxPY_version, settings
import random_phrases
init(autoreset=True)
client = brawlstats.Client(settings["api_token"]) 
from settings import settings
from random_phrases import random_phrases_text, typewriter_effect

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '=============================================================================~===================================')
                                                                                             
                                                                                                                                          
print(" ███████████                                      ████  ███████████                   ████  █████                         ")
print("▒▒███▒▒▒▒▒███                                    ▒▒███ ▒█▒▒▒███▒▒▒█                  ▒▒███ ▒▒███                          ")
print(" ▒███    ▒███ ████████   ██████   █████ ███ █████ ▒███ ▒   ▒███  ▒   ██████   ██████  ▒███  ▒███████   ██████  █████ █████")
print(" ▒██████████ ▒▒███▒▒███ ▒▒▒▒▒███ ▒▒███ ▒███▒▒███  ▒███     ▒███     ███▒▒███ ███▒▒███ ▒███  ▒███▒▒███ ███▒▒███▒▒███ ▒▒███ ")
print(" ▒███▒▒▒▒▒███ ▒███ ▒▒▒   ███████  ▒███ ▒███ ▒███  ▒███     ▒███    ▒███ ▒███▒███ ▒███ ▒███  ▒███ ▒███▒███ ▒███ ▒▒▒█████▒  ")
print(" ▒███    ▒███ ▒███      ███▒▒███  ▒▒███████████   ▒███     ▒███    ▒███ ▒███▒███ ▒███ ▒███  ▒███ ▒███▒███ ▒███  ███▒▒▒███ ")
print(" ███████████  █████    ▒▒████████  ▒▒████▒████    █████    █████   ▒▒██████ ▒▒██████  █████ ████████ ▒▒██████  █████ █████")
print("▒▒▒▒▒▒▒▒▒▒▒  ▒▒▒▒▒      ▒▒▒▒▒▒▒▒    ▒▒▒▒ ▒▒▒▒    ▒▒▒▒▒    ▒▒▒▒▒     ▒▒▒▒▒▒   ▒▒▒▒▒▒  ▒▒▒▒▒ ▒▒▒▒▒▒▒▒   ▒▒▒▒▒▒  ▒▒▒▒▒ ▒▒▒▒▒ ")
                                                                                                                    
                                                                         
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f'                            Ｍａｄｅ Ｂｙ Ｑｌｅｘｘ９９８ [{brawltoolboxPY_version}]')
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '================================================================================================================')

print(Style.BRIGHT + Fore.LIGHTGREEN_EX + '\n                                                                        -  𝐌 𝐄 𝐍 𝐔  - ')
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + "1." + Fore.WHITE + " Получить информацию о игроке (Трофеи, Ранкед, Данные Боя, Бравлеры и т.д.)" + Style.BRIGHT + Fore.LIGHTCYAN_EX + "                     2." + Fore.WHITE + " Получить информацию о любом клубе")
print("\n")
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + "3." + Fore.WHITE + " Получить информацию о ротации режимов и карт" + Style.BRIGHT + Fore.LIGHTCYAN_EX + "                                                   4." + Fore.WHITE + " Просмотреть Лидерборды (Все возможные) ")
print("\n")
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + '5.' + Fore.WHITE + " Просмотреть Настройки  " + Style.BRIGHT + Fore.LIGHTCYAN_EX + "                                                                        6." + Fore.WHITE + " Доп. Информация о BrawlToolboxPY")
print("\n")
print(Style.BRIGHT + Fore.LIGHTCYAN_EX + '7.' + Fore.WHITE + " Открыть ID Translator  ")
print("\n")
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + "💫 РАНДОМ СООБЩЕНИЕ:")

typewriter_effect(random_phrases_text[randint(0, len(random_phrases_text) - 1)])
print("\n")

MENUinput = input(Style.BRIGHT + Fore.LIGHTGREEN_EX + 'Выберите пункт меню (1-7): ')
if MENUinput == '1':
    import playerStats
elif MENUinput == '2':
    import club
elif MENUinput == '3':
    import events
elif MENUinput == '4':
    import leaderboard
elif MENUinput == '5':
    import settings
    settings.show_settings()
elif MENUinput == '6':
    import BTPY_info
elif MENUinput == '7':
    import idTranslator
else:
    print(Style.BRIGHT + Fore.LIGHTRED_EX + 'Неверный ввод. Пожалуйста, выберите пункт меню от 1 до 7.')
