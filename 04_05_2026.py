import brawlstats
from colorama import Fore, Back, init, Style
init(autoreset=True)

client = brawlstats.Client("eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiIsImtpZCI6IjI4YTMxOGY3LTAwMDAtYTFlYi03ZmExLTJjNzQzM2M2Y2NhNSJ9.eyJpc3MiOiJzdXBlcmNlbGwiLCJhdWQiOiJzdXBlcmNlbGw6Z2FtZWFwaSIsImp0aSI6IjZhYTdkOWM1LTUwY2UtNGM3Yi04ZDQwLTRlM2JkZTVmY2I2NCIsImlhdCI6MTc3NzkwMTM5Nywic3ViIjoiZGV2ZWxvcGVyL2UzOTU5YzY3LWJlN2YtYWFiMS1mNDRlLTg1ODRhOTg0YWU5MiIsInNjb3BlcyI6WyJicmF3bHN0YXJzIl0sImxpbWl0cyI6W3sidGllciI6ImRldmVsb3Blci9zaWx2ZXIiLCJ0eXBlIjoidGhyb3R0bGluZyJ9LHsiY2lkcnMiOlsiMC4wLjAuMCIsIjkuOS45LjkiLCI4LjguOC44IiwiMTI4LjEyNy4xMTcuMTY4Il0sInR5cGUiOiJjbGllbnQifV19.a_vmPY2kjw5qksg1hB-1rhj4gpW_0dqF3OyClV0rS8sacO10uqyca7FiL5exBmPGe9HavR5zdHQZGkI_klSKvQ") # type: ignore

input1 = input(Fore.LIGHTGREEN_EX + "Тег: ")

profile = client.get_profile(input1) # #90PGJRQCQ      # ByteMe6 #VPJVQ08      

absolute_total_wins = profile.x3vs3_victories + profile.solo_victories + profile.duo_victories
absolute_total_brawlers = 102

print(Fore.LIGHTYELLOW_EX + '------ ОСНОВНАЯ ИНФОРМАЦИЯ ------')
print(f"{profile.name} | {profile.tag}\n") 
print(f"Цвет ника: {profile.name_color}")
print(f"Сервер ID Иконки: {profile.icon.id}")
print(f"Кубки: {profile.trophies} (Рекорд: {profile.highest_trophies})")
print(f"Уровень: {profile.exp_level} (Опыт: {profile.exp_points})")
print(f"Всего Праймов: {profile.totalPrestigeLevel}")
print(f"15 Побед в испытании: {profile.isQualifiedFromChampionshipChallenge}")
print(f"Макс. винстрик: {profile.maxWinstreak}")

def get_rank_color(rankedRank):
    if rankedRank is None:
        return Fore.WHITE
    
    rank_mapping = {
        1: Fore.WHITE,       # Bronze I
        2: Fore.WHITE,       # Bronze II
        3: Fore.WHITE,       # Bronze III
        4: Fore.BLUE,        # Silver I
        5: Fore.BLUE,        # Silver II
        6: Fore.BLUE,        # Silver III
        7: Fore.LIGHTYELLOW_EX,  # Gold I
        8: Fore.LIGHTYELLOW_EX,  # Gold II
        9: Fore.LIGHTYELLOW_EX,  # Gold III
        10: Fore.LIGHTCYAN_EX,   # Diamond I
        11: Fore.LIGHTCYAN_EX,   # Diamond II
        12: Fore.LIGHTCYAN_EX,   # Diamond III
        13: Fore.MAGENTA,         # Mythic I 
        14: Fore.MAGENTA,         # Mythic II
        15: Fore.MAGENTA,         # Mythic III
        16: Fore.RED,             # Legendary I
        17: Fore.RED,             # Legendary II
        18: Fore.RED,             # Legendary III
        19: Fore.YELLOW,          # Master I
        20: Fore.YELLOW,          # Master II
        21: Fore.YELLOW,          # Masters III
        22: Fore.GREEN,           # Pro
    }
    return rank_mapping.get(rankedRank, Fore.WHITE)


print(Style.BRIGHT + Fore.LIGHTCYAN_EX + '\n--- РАНГОВЫЙ БОЙ ---')

current_rank_color = get_rank_color(profile.rankedRank)
alltime_rank_color = get_rank_color(profile.highestAllTimeRankedRank)

print(f"[{profile.rankedSeasonId}] ТЕКУЩИЙ СЕЗОН: Ранг: {current_rank_color}{profile.rankedRank}{Style.RESET_ALL} - {profile.rankedRankName} - {profile.rankedElo} Эло")
print(f"РЕКОРД ЗА ВСЕ ВРЕМЯ: Ранг: {alltime_rank_color}{profile.highestAllTimeRankedRank}{Style.RESET_ALL} - {profile.highestAllTimeRankedRankName} - {profile.highestAllTimeRankedElo} Эло")

print(Style.BRIGHT + Fore.BLUE + '\n------ РЕЖИМЫ ------')

print(f"Победы 3 на 3: {profile.x3vs3_victories}")
print(f"Одиночные победы: {profile.solo_victories}")
print(f"Парные победы: {profile.duo_victories}")
print(f"Всего побед: {absolute_total_wins} [ШД + ТРИО]")


print(Style.BRIGHT + Fore.MAGENTA + "\n------ КЛУБ ------")
if profile.club:
    club = client.get_club(profile.club.tag)
    
    club_type = club.type
    if club_type == "open":
        club_type = "Открытый"
    elif club_type == "inviteOnly":
        club_type = "По приглашению"
    elif club_type == "closed":
        club_type = "Закрытый"
    
    print(Fore.LIGHTYELLOW_EX + f"{club.name} | {club.tag}\n")
    print(Fore.MAGENTA + f"Тип: {club_type}")
    print(Fore.LIGHTYELLOW_EX + f"Кубки: {club.trophies} (Треб. для входа: {club.required_trophies})")
    print(Fore.GREEN + f"Участники: {len(club.members)}/30")
    print(Fore.WHITE + f"Описание: {club.description}")
    print(Fore.BLUE + f"ID иконки: {club.badge_id}")
    print(Fore.CYAN + f"Рейтинг клуба: {club.rank}")
    print(Fore.LIGHTMAGENTA_EX + f"Регион: {club.countryCode}")
    print(Fore.GREEN + f"Фемели Френдли клуб: {club.isFamilyFriendly}")
    

    def sort_members(member):
        role_priority = {"president": 4, "vicePresident": 3, "senior": 2, "member": 1}
        return (role_priority.get(member.role, 0), -member.trophies)
    
    members_sorted = sorted(club.members, key=sort_members, reverse=True)

    print("--- Участники (Топ-5 по кубкам) ---")
    role_translation = {"president": "Президент", "vicePresident": "Вице-президент", "senior": "Ветеран", "member": "Участник"}
    
    for member in members_sorted[:5]:
        role = role_translation.get(member.role, member.role)
        print(f"{member.name} - {member.tag} - {role} - {member.trophies} кубков - Цвет ника: {member.name_color} ")

    #print("\n--- Все Участники ---")
    #for member in members_sorted:
    #    role = role_translation.get(member.role, member.role)
    #    print(f"{member.name} - {member.tag} - {role} - {member.trophies} кубков - Цвет ника: {member.name_color} ")

brawlers = profile.brawlers

brawlers_sorted = sorted(brawlers, key=lambda x: x.trophies, reverse=True)

print(f"Всего бойцов: {len(brawlers)} ИЗ {absolute_total_brawlers}\n")


# РАСЧЕТ ПРОГРЕССА ПРОКАЧКИ
COINS_PER_MAX_BRAWLER = 17765  # Стоимость прокачки до 11 уровня + гиперзаряд + 1гад + 1старка + 3+ 2 гирса
COINS_PER_MAX_BRAWLER_FULL = 23765  # Полная прокачка: 11 уровень + гиперзаряд + 2 гаджета + 2 звёздные силы + 5 гирсов

# Общие затраты на весь аккаунт (для 96 персов)
TOTAL_COINS_FULL_ACCOUNT = absolute_total_brawlers * COINS_PER_MAX_BRAWLER_FULL
TOTAL_POWER_POINTS_FULL_ACCOUNT = 359040 

#  статистика
maxed_brawlers = 0
total_coins_spent = 0
total_coins_spent_full = 0
total_power_points_spent = 0

# Считаем общее количество гаджетов и старок
total_gadgets = 0
total_star_powers = 0

for brawler in brawlers:
    # затраты на базовую прокачку (1-11)
    # для уровня 1 тратим 0 монет, для уровня 11 - полную стоимость
    if brawler.power == 1:
        coins_spent_on_brawler = 0
    else:
        coins_spent_on_brawler = min(COINS_PER_MAX_BRAWLER, (brawler.power - 1) * (COINS_PER_MAX_BRAWLER / 10))
    
    total_coins_spent += coins_spent_on_brawler
    
    # Расчет затрат на фулл акк (уровни + гаджеты + звёздные силы)
    coins_spent_full = coins_spent_on_brawler
    
    # Учитываем уже полученные гаджеты (1к монет)
    gadgets_count = len(brawler.gadgets)
    coins_spent_full += min(gadgets_count, 2) * 1000  # Максимум 2 гаджета
    total_gadgets += gadgets_count
    
    # Учитываем уже полученные старки(2к монет)
    star_powers_count = len(brawler.star_powers)
    coins_spent_full += min(star_powers_count, 2) * 2000  # Максимум 2 старки
    total_star_powers += star_powers_count
    
    total_coins_spent_full += min(coins_spent_full, COINS_PER_MAX_BRAWLER_FULL)  # Не больше фулла
    
    # Расчет очков силы (3270 на перса)
    power_points_spent = min(3270, (brawler.power - 1) * 327)  # Максимум 3270
    total_power_points_spent += power_points_spent
    
    if brawler.power == 11:
        maxed_brawlers += 1

# Расчет прогресса для базовой прокачки
total_coins_needed = len(brawlers) * COINS_PER_MAX_BRAWLER
coins_remaining = max(0, total_coins_needed - total_coins_spent)
progress_percentage = min(100, (total_coins_spent / total_coins_needed) * 100) if total_coins_needed > 0 else 0

# Расчет прогресса для фулл акка
total_coins_needed_full = len(brawlers) * COINS_PER_MAX_BRAWLER_FULL
coins_remaining_full = max(0, total_coins_needed_full - total_coins_spent_full)
progress_percentage_full = min(100, (total_coins_spent_full / total_coins_needed_full) * 100) if total_coins_needed_full > 0 else 0


# Расчет прогресса очков силы
#power_points_remaining = max(0, TOTAL_POWER_POINTS_FULL_ACCOUNT - total_power_points_spent)
#power_points_progress = min(100, (total_power_points_spent / TOTAL_POWER_POINTS_FULL_ACCOUNT) * 100) if TOTAL_POWER_POINTS_FULL_ACCOUNT > 0 else 0

#print(Style.BRIGHT + Fore.LIGHTMAGENTA_EX + f"\n--- ПРОГРЕСС ПРОКАЧКИ ---")
#print(Fore.YELLOW + f"Максимально прокачанных бойцов: {maxed_brawlers}/{len(brawlers)}")
#print(Fore.GREEN + f"Всего гаджетов: {total_gadgets}/{len(brawlers) * 2}")
#print(Fore.LIGHTYELLOW_EX + f"Всего звёздных сил: {total_star_powers}/{len(brawlers) * 2}")

#print(Style.BRIGHT + Fore.LIGHTRED_EX + f"\n● БАЗОВАЯ ПРОКАЧКА (до 11 уровня + гиперзаряд):")
#print(f"Потрачено монет: ~{int(total_coins_spent):,} из {int(total_coins_needed):,}")
#print(f"Осталось монет: ~{int(coins_remaining):,}")
#print(Fore.GREEN + f"Прогресс: {progress_percentage:.1f}%")

#bar_length = 20
#filled_length = int(bar_length * progress_percentage / 100)
#bar = '█' * filled_length + '░' * (bar_length - filled_length)
#print(Fore.GREEN + f"[{bar}] {progress_percentage:.1f}%")

#print(Style.BRIGHT + Fore.LIGHTCYAN_EX + f"\n● ПОЛНАЯ ПРОКАЧКА (11 ур. + гипер + 2 гаджета + 2 зв.силы):")
#print(f"Потрачено монет: ~{int(total_coins_spent_full):,} из {int(total_coins_needed_full):,}")
#print(f"Осталось монет: ~{int(coins_remaining_full):,}")
#print(Fore.GREEN + f"Прогресс: {progress_percentage_full:.1f}%")

#filled_length_full = int(bar_length * progress_percentage_full / 100)
#bar_full = '█' * filled_length_full + '░' * (bar_length - filled_length_full)
#print(Fore.GREEN + f"[{bar_full}] {progress_percentage_full:.1f}%")

#print(Style.BRIGHT + Fore.LIGHTMAGENTA_EX + f"\n● ОЧКИ СИЛЫ:")
#print(f"Потрачено очков силы: ~{int(total_power_points_spent):,} из {TOTAL_POWER_POINTS_FULL_ACCOUNT:,}")
#print(f"Осталось очков силы: ~{int(power_points_remaining):,}")
#print(f"Прогресс: {power_points_progress:.1f}%")

# Визуализация прогресса очков силы
#filled_length_pp = int(bar_length * power_points_progress / 100)
#bar_pp = '█' * filled_length_pp + '░' * (bar_length - filled_length_pp)
#print(Fore.MAGENTA + f"[{bar_pp}] {power_points_progress:.1f}%")

print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f"💡 ДЛЯ СПРАВКИ:")
print(f"Полная прокачка всего аккаунта ({len(brawlers)}/{absolute_total_brawlers} бойцов):")
print(f"- Требуется монет: {TOTAL_COINS_FULL_ACCOUNT:,}")
print(f"- Требуется очков силы: {TOTAL_POWER_POINTS_FULL_ACCOUNT:,}")
print(f"- Стоимость одного бойца: {COINS_PER_MAX_BRAWLER_FULL:,} монет")

level_distribution = {}
for brawler in brawlers:
    level = brawler.power
    level_distribution[level] = level_distribution.get(level, 0) + 1


print(Style.BRIGHT + Fore.GREEN + f"\n--- РАСПРЕДЕЛЕНИЕ БОЙЦОВ ПО УРОВНЯМ ---")
for level in sorted(level_distribution.keys(), reverse=True):
    count = level_distribution[level]
    percentage = (count / len(brawlers)) * 100
    coins_for_level = min(COINS_PER_MAX_BRAWLER, (level - 1) * (COINS_PER_MAX_BRAWLER / 10))
    print(f"Уровень {level}: {count} бойцов ({percentage:.1f}%) | ~{int(coins_for_level):,} монет на бойца")




print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + "\nВСЕ БОЙЦЫ (Сорт: кубки) \n")
for i, brawler in enumerate(brawlers_sorted, 1):
    gear_names = ", ".join(g.get('name', str(g)) for g in brawler.gears) if hasattr(brawler, 'gears') else "Нету"
    hyper_names = ", ".join(h.get('name', str(h)) for h in brawler.hyperCharges) if hasattr(brawler, 'hyperCharges') else "Нету"

    if isinstance(brawler.skin, dict):
        skin_name = brawler.skin.get('name', str(brawler.skin))
    else:
        skin_name = str(brawler.skin)

    print(f"{i}. {brawler.name}:" + Fore.YELLOW + f" {brawler.trophies} кубков ({brawler.highestTrophies})" + "|" + Fore.MAGENTA + f" Уровень силы {brawler.power} " + "| " + Fore.WHITE + f"[Сервер ID: {brawler.id}]\n",
          Fore.MAGENTA + f"   - Прайм: {brawler.prestigeLevel}\n ",
          Fore.GREEN + f"  - Гаджеты: {len(brawler.gadgets)}/2" + " |" + Fore.YELLOW + f" Старки: {len(brawler.star_powers)}/2" + Fore.CYAN + f" | Гирсы: {len(brawler.gears)} | {gear_names}\n",
          Fore.MAGENTA + Style.BRIGHT + f"   - Гиперзаряд: {hyper_names} \n",
          Fore.CYAN + f"   - Баффи: {brawler.buffies} \n",
          Fore.LIGHTRED_EX + f"   - Текущий Винстрик: {brawler.currentWinStreak} | Макс. Винстрик: {brawler.maxWinStreak}\n",
          Fore.LIGHTYELLOW_EX + f"   - Скин: {skin_name} \n"
          )
input_brawlers_1 = input(Fore.LIGHTGREEN_EX + "\nПоказать статистику бойцов? (" + Fore.GREEN +  "y" + Fore.WHITE + "/" + Fore.RED + "n" + Fore.WHITE + "): " + Style.RESET_ALL).strip().lower()
if input_brawlers_1 == "y": 
    input_brawlers_2 = input(Fore.LIGHTWHITE_EX + "Фильтровка:\n" + Fore.LIGHTYELLOW_EX + "Кубки (T)\n" + Fore.LIGHTYELLOW_EX + "Макс. кубки (HT)\n" + Fore.YELLOW + "Макс. винстрик (W)\n" + Fore.LIGHTMAGENTA_EX + "Прокачка (L)\n" + Fore.WHITE + "Престиж (Прайм) (P)\n" + Fore.CYAN + "По Алфавиту (A)\n" + Fore.GREEN + "Выберите фильтр (T/HT/W/L/P/A): " + Style.RESET_ALL).strip()
if input_brawlers_2 == "T":
         brawlers_sorted = sorted(brawlers, key=lambda x: x.trophies, reverse=True)
elif input_brawlers_2 == "HT":
    brawlers_sorted = sorted(brawlers, key=lambda x: x.highestTrophies, reverse=True)
elif input_brawlers_2 == "W":
    brawlers_sorted = sorted(brawlers, key=lambda x: x.maxWinStreak, reverse=True)
elif input_brawlers_2 == "L":
    brawlers_sorted = sorted(brawlers, key=lambda x: x.power, reverse=True)
elif input_brawlers_2 == "P":
    brawlers_sorted = sorted(brawlers, key=lambda x: x.rank, reverse=True)
elif input_brawlers_2 == "A":
    brawlers_sorted = sorted(brawlers, key=lambda x: x.name)

if brawlers:
    best_brawler = brawlers_sorted[0]
    print(Style.BRIGHT + Fore.LIGHTCYAN_EX + f"\n--- Статистика - {best_brawler.name} ---")
    print(f"Кубки (макс.): {best_brawler.trophies} ({best_brawler.highest_trophies})")
    print(f"Уровень силы: {best_brawler.power}")
    print(f"Ранг: {best_brawler.rank}")
    print(f"Звёздные силы: {len(best_brawler.star_powers)}/2")
    print(f"Гаджеты: {len(best_brawler.gadgets)}/2")
    
    # Прогресс прокачки этого бойца
    if best_brawler.power == 1:
        coins_spent = 0
    else:
        coins_spent = min(COINS_PER_MAX_BRAWLER, (best_brawler.power - 1) * (COINS_PER_MAX_BRAWLER / 10))
    
    coins_spent_full = coins_spent + (min(len(best_brawler.gadgets), 2) * 1000) + (min(len(best_brawler.star_powers), 2) * 2000)
    coins_spent_full = min(coins_spent_full, COINS_PER_MAX_BRAWLER_FULL)
    
    brawler_progress = min(100, (coins_spent / COINS_PER_MAX_BRAWLER) * 100)
    brawler_progress_full = min(100, (coins_spent_full / COINS_PER_MAX_BRAWLER_FULL) * 100)


print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n\n===============================')
print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + 'Made By @Qlexx998bs | v11.1.2\n')
#print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + f"{service.version.major} . {service.version.minor} . {service.version.content}")
