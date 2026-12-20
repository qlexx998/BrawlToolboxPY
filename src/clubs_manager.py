import json
from pathlib import Path
from colorama import Fore, Style
from tags_manager import restart_parent_module

CLUBS_FILE = Path(__file__).resolve().parent / "clubs.json"

def load_clubs():
    try:
        with open(CLUBS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"saved_clubs": []}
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

def display_control_panel(parent_module):
    while True:
        print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n' + '='*50)
        print(Style.BRIGHT + Fore.LIGHTCYAN_EX + '         --- ПАНЕЛЬ УПРАВЛЕНИЯ КЛУБАМИ ---')

        
        saved_clubs = get_saved_clubs()
        
        if saved_clubs:
            print(Style.BRIGHT + Fore.LIGHTGREEN_EX + '\n ● СОХРАНЁННЫЕ ТЕГИ КЛУБОВ:')
            for i, club_obj in enumerate(saved_clubs, 1):
                print(Fore.LIGHTGREEN_EX + f"   {i}. {club_obj['tag']}" + Fore.WHITE + f" ({club_obj['name']})")
        else:
            print(Style.BRIGHT + Fore.LIGHTBLACK_EX + '\n ● СОХРАНЁННЫЕ ТЕГИ КЛУБОВ: нету')
    
        
        print(Style.BRIGHT + Fore.LIGHTCYAN_EX + '\n' + '-'*50)
        print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '        --- КОМАНДЫ ---')
        print(Fore.LIGHTGREEN_EX + '  /add #тег' + Fore.WHITE + '  - Добавить новый тег клуба')
        print(Fore.LIGHTGREEN_EX + '  /del №' + Fore.WHITE + '     - Удалить тег клуба')
        print(Fore.LIGHTYELLOW_EX + '  /use №' + Fore.WHITE + '     - Использовать тег клуба')
        print(Fore.LIGHTCYAN_EX + '  /exit' + Fore.WHITE + '      - Выйти из панели')

        print(Fore.LIGHTGREEN_EX + "┌")
        command_input = input(Fore.LIGHTGREEN_EX + "└> Введите команду: ").strip()
        command_parts = command_input.split(maxsplit=1)
        command = command_parts[0].lower() if command_parts else ""
        command_args = command_parts[1] if len(command_parts) > 1 else ""
        
        if command == '/add':
            tag_input = command_args.strip().upper()
            if not tag_input:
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
                    delete_input = command_args.strip()
                    if not delete_input:
                        delete_input = input(Fore.LIGHTCYAN_EX + "Введите номер клуба для удаления: ").strip()
                    index = int(delete_input) - 1
                    success, message = delete_saved_club(index)
                    color = Fore.LIGHTGREEN_EX if success else Fore.LIGHTRED_EX
                    print(color + message)
                except ValueError:
                    print(Fore.LIGHTRED_EX + "Неверный номер")
            else:
                print(Fore.LIGHTRED_EX + "Нет сохранённых клубов")
        
        elif command == '/use':
            try:
                use_input = command_args.strip()
                if not use_input:
                    use_input = input(Fore.LIGHTCYAN_EX + "Введите номер клуба : ").strip()
            
                saved_clubs = get_saved_clubs()
                club_index = int(use_input) - 1
                if 0 <= club_index < len(saved_clubs):
                    return saved_clubs[club_index]['tag']
                else:
                        print(Fore.LIGHTRED_EX + "Неверный номер клуба")
            except ValueError:
                print(Fore.LIGHTRED_EX + "Неверный ввод")
        
        
        elif command == '/exit':
            restart_parent_module(parent_module)
        
        else:
            print(Fore.LIGHTRED_EX + "Неизвестная команда")
