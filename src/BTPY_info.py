import brawlstats
from colorama import Fore, Back, init, Style
init(autoreset=True)
from settings import brawltoolboxPY_version, settings



print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '===============================')
print("  ___ _  _ ___ ___  ")
print(" |_ _| \| | __/ _ \ ")
print("  | || .` | _| (_) |")
print(" |___|_|\_|_| \___/ \n\n")


print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '● Github: ' + Fore.CYAN + "https://github.com/qlexx998/BrawlToolboxPY")
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n● Послельняя версия программы: ' + Fore.WHITE + f'{brawltoolboxPY_version} RELEASE [ОБНОВЛЕНИЕ 2027-01-01]')
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + "● Допустимые символы для тега игрока/клуба:" + Fore.WHITE + " (Программа может читать тег даже без #) 0, 2, 8, 9, P, Y, L, Q, G, R, J, C, U, V. Также, тег должен быть  3 или более символов и не должен содержать пробелов.")
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + "● " + Fore.WHITE + "Если у вас возникнули  проблемы с выходом в меню через кнопку 'Enter', перезапустите menu.py")
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + "● " + Fore.WHITE + "Инпуты которые работают с тегами игроков/клубов принимают САМУ КОММАНДУ (включая слэш), а не её номер.")
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + "● " + Fore.WHITE + "Не забывайте что вы можете использывать программу и файлы не запуская их через menu.py.")
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + "● " + Fore.WHITE + "Если вы обновили settings.py, обезательно нажмите Ctrl+S чтобы сохранить изменения.")
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + "● " + Fore.WHITE + "Сайт, где заменять API_TOKEN:" + Fore.CYAN + " https://developer.brawlstars.com/#/login")
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + "● " + Fore.WHITE + "Данная программа не собирает никакие данные о вас; все хранится у вас на девайсе")
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + "● " + Fore.WHITE + "This material is unofficial and is not endorsed by Supercell. For more information see Supercell's Fan Content Policy:" + Fore.CYAN + " https://www.supercell.com/fan-content-policy.")
print("\n")

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n\n===============================')
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f'Made By t.me/Qlexx998bs | github.com/qlexx998 | {brawltoolboxPY_version} [BSInfoX API + Official Brawl Stars API]')
menuInput = input("\nНажмите [Enter] для выхода в меню: ")
if menuInput.lower() == 'enter' or menuInput == '':
    import menu
