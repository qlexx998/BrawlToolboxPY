import json
import os
from colorama import Fore, Style

CLUBS_FILE = "clubs.json"

def load_clubs():
    try:
        if os.path.exists(CLUBS_FILE):
            with open(CLUBS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(Fore.LIGHTRED_EX + f"Error loading clubs: {e}")
    return {"saved_clubs": []}

def save_clubs(data):
    try:
        with open(CLUBS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(Fore.LIGHTRED_EX + f"Error saving clubs: {e}")
        return False

def add_saved_club(tag, name=""):
    data = load_clubs()
    tag = tag.upper()
    
    if any(t['tag'] == tag for t in data['saved_clubs']):
        return False, "Клуб уже сохранён"
    
    data['saved_clubs'].append({
        'tag': tag,
        'name': name if name else f"Club {len(data['saved_clubs']) + 1}"
    })
    
    if save_clubs(data):
        return True, f"✓ Клуб {tag} добавлен"
    return False, "Ошибка при сохранении"

def delete_saved_club(index):
    data = load_clubs()
    
    if 0 <= index < len(data['saved_clubs']):
        deleted_club = data['saved_clubs'].pop(index)
        if save_clubs(data):
            return True, f"✓ Клуб {deleted_club['tag']} удалён"
    return False, "Неверный индекс"

def get_saved_clubs():
    data = load_clubs()
    return data['saved_clubs']

def display_control_panel():
    while True:
        print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n' + '='*40)
        print(Style.BRIGHT + Fore.LIGHTCYAN_EX + '         ПАНЕЛЬ УПРАВЛЕНИЯ КЛУБАМИ')
        print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '='*40)
        
        saved_clubs = get_saved_clubs()
        
        if saved_clubs:
            print(Style.BRIGHT + Fore.LIGHTGREEN_EX + '\n📌 СОХРАНЁННЫЕ КЛУБЫ:')
            for i, club_obj in enumerate(saved_clubs, 1):
                print(Fore.LIGHTGREEN_EX + f"   {i}. {club_obj['tag']}" + Fore.WHITE + f" ({club_obj['name']})")
        else:
            print(Style.BRIGHT + Fore.LIGHTBLACK_EX + '\n📌 СОХРАНЁННЫЕ КЛУБЫ: нет')
    
        
        print(Style.BRIGHT + Fore.LIGHTCYAN_EX + '\n' + '-'*40)
        print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + 'КОМАНДЫ:')
        print(Fore.LIGHTGREEN_EX + '  /add' + Fore.WHITE + '    - Добавить новый клуб')
        print(Fore.LIGHTGREEN_EX + '  /del' + Fore.WHITE + '    - Удалить клуб')
        print(Fore.LIGHTYELLOW_EX + '  /use' + Fore.WHITE + '    - Использовать клуб (введите номер)')
        print(Fore.LIGHTCYAN_EX + '  /exit' + Fore.WHITE + '   - Выйти из панели')
        print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '-'*40)
        
        command = input(Fore.LIGHTGREEN_EX + "\nВведите команду: ").strip().lower()
        
        if command == '/add':
            tag_input = input(Fore.LIGHTCYAN_EX + "Введите тег клуба: ").strip().upper()
            if tag_input:
                name_input = input(Fore.LIGHTCYAN_EX + "Введите название (опционально): ").strip()
                success, message = add_saved_club(tag_input, name_input)
                color = Fore.LIGHTGREEN_EX if success else Fore.LIGHTRED_EX
                print(color + message)
            else:
                print(Fore.LIGHTRED_EX + "Тег не может быть пустым")
        
        elif command == '/del':
            saved_clubs = get_saved_clubs()
            if saved_clubs:
                try:
                    index = int(input(Fore.LIGHTCYAN_EX + "Введите номер клуба для удаления: ")) - 1
                    success, message = delete_saved_club(index)
                    color = Fore.LIGHTGREEN_EX if success else Fore.LIGHTRED_EX
                    print(color + message)
                except ValueError:
                    print(Fore.LIGHTRED_EX + "Неверный номер")
            else:
                print(Fore.LIGHTRED_EX + "Нет сохранённых клубов")
        
        elif command == '/use':
            try:
                use_input = input(Fore.LIGHTCYAN_EX + "Введите номер клуба : ").strip().upper()
            
                saved_clubs = get_saved_clubs()
                club_index = int(use_input) - 1
                if 0 <= club_index < len(saved_clubs):
                    return saved_clubs[club_index]['tag']
                else:
                        print(Fore.LIGHTRED_EX + "Неверный номер клуба")
            except ValueError:
                print(Fore.LIGHTRED_EX + "Неверный ввод")
        
        
        elif command == '/exit':
            print(Fore.LIGHTGREEN_EX + "Возврат к вводу тега...")
            return None
        
        else:
            print(Fore.LIGHTRED_EX + "Неизвестная команда")
