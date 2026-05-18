<img width="372" height="86" alt="ascii-art-text" src="https://github.com/user-attachments/assets/27ae2cc9-a09c-412a-ac78-a81798f9b586" />


# > BrawlStatsPY
BrawlStatsPY - это простой и бесплатный инструмент, который позволяет получать информацию и статистику любого профиля Brawl Stars, используя официальный API.

# > Требования:
- IDE
- Собственный API-ключ, привязанный к вашему IP-адресу (получить можно на сайте https://developer.brawlstars.com в секции "My Account")
- IQ выше 67

# > Как запустить:
- Скачайте последнюю версию из Releases
- Откройте Python-файл в IDE
- В консоли (терминале) пропишите `pip install brawlstats`
- В консоли (терминале) пропишите `pip install colorama`
- Вставьте ваш API-ключ в строку `client = brawlstats.Client("АПИ-КЛЮЧ")`
- Запустите программу!

# > Связь с автором:
   - Telegram: @take_me_back_to_august
   - X (Twitter): @qlexx998
   - Discord (username): alex998bs

# > Changelog:
## **V 11.1.1**
- Добавлена цветовая подсветка Ranked через colorama
- Добавлены фильтры для бойцов
- Улучшены Clubs

## **V 11.1.2**
- Добавлен `brawler.currentWinStreak` в фильтры
- Добавлен `brawler.currentThrophies` в фильтры
- [WIP] Добавлен debug Battle Log

# > Todo:
- Добавить максимальный winstreak в статистику профиля
- Исправить двойную фильтрацию бойцов

