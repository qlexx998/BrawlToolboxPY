import importlib
import json
import sys
from pathlib import Path
from colorama import Fore, Style

TAGS_FILE = Path(__file__).resolve().parent / "tags.json"

def restart_parent_module(module_name):
    if module_name not in {"club", "playerStats"}:
        raise ValueError(f"Unsupported parent module: {module_name}")

    print(Fore.LIGHTGREEN_EX + f"Перезапуск {module_name}.py...")
    module = sys.modules.get(module_name)
    if module is None:
        importlib.import_module(module_name)
    else:
        importlib.reload(module)
    raise SystemExit(0)


def load_tags():
    try:
        with open(TAGS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"saved_tags": []}
    except Exception as e:
        print(Fore.LIGHTRED_EX + f"Error loading tags: {e}")
    return {"saved_tags": []}

def save_tags(data):
    try:
        with open(TAGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(Fore.LIGHTRED_EX + f"Error saving tags: {e}")
        return False

def add_saved_tag(tag, name=""):
    data = load_tags()
    tag = tag.upper()
    
    if any(t['tag'] == tag for t in data['saved_tags']):
        return False, "Тег уже сохранён"
    
    data['saved_tags'].append({
        'tag': tag,
        'name': name if name else f"Tag {len(data['saved_tags']) + 1}"
    })
    
    if save_tags(data):
        return True, f"✓ Тег {tag} добавлен"
    return False, "Ошибка при сохранении"

def delete_saved_tag(index):
    data = load_tags()
    
    if 0 <= index < len(data['saved_tags']):
        deleted_tag = data['saved_tags'].pop(index)
        if save_tags(data):
            return True, f"✓ Тег {deleted_tag['tag']} удалён"
    return False, "Неверный индекс"



def get_saved_tags():
    data = load_tags()
    return data['saved_tags']

def display_control_panel(parent_module):
    while True:
        print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '\n' + '='*50)
        print(Style.BRIGHT + Fore.LIGHTCYAN_EX + '         --- ПАНЕЛЬ УПРАВЛЕНИЯ ТЕГАМИ ---')
        
        saved_tags = get_saved_tags()
        
        if saved_tags:
            print(Style.BRIGHT + Fore.LIGHTGREEN_EX + '\n ● СОХРАНЁННЫЕ ТЕГИ:')
            for i, tag_obj in enumerate(saved_tags, 1):
                print(Fore.LIGHTGREEN_EX + f"   {i}. {tag_obj['tag']}" + Fore.WHITE + f" ({tag_obj['name']})")
        else:
            print(Style.BRIGHT + Fore.LIGHTBLACK_EX + '\n ● СОХРАНЁННЫЕ ТЕГИ: нету')
    
        
        print(Style.BRIGHT + Fore.LIGHTCYAN_EX + '\n' + '-'*50)
        print(Style.BRIGHT + Fore.LIGHTYELLOW_EX + '        --- КОМАНДЫ ---')
        print(Fore.LIGHTGREEN_EX + '  /add #тег' + Fore.WHITE + '  - Добавить новый тег')
        print(Fore.LIGHTGREEN_EX + '  /del №' + Fore.WHITE + '     - Удалить тег')
        print(Fore.LIGHTYELLOW_EX + '  /use №' + Fore.WHITE + '     - Использовать тег')
        print(Fore.LIGHTCYAN_EX + '  /exit' + Fore.WHITE + '      - Выйти из панели')
        print(Fore.LIGHTGREEN_EX + "┌")
        command_input = input(Fore.LIGHTGREEN_EX + "└> Введите команду: ").strip()
        command_parts = command_input.split(maxsplit=1)
        command = command_parts[0].lower() if command_parts else ""
        command_args = command_parts[1] if len(command_parts) > 1 else ""
        
        if command == '/add':
            tag_input = command_args.strip().upper()
            if not tag_input:
                tag_input = input(Fore.LIGHTCYAN_EX + "Введите тег: ").strip().upper()
            if tag_input:
                name_input = input(Fore.LIGHTCYAN_EX + "Введите название (опционально): ").strip()
                success, message = add_saved_tag(tag_input, name_input)
                color = Fore.LIGHTGREEN_EX if success else Fore.LIGHTRED_EX
                print(color + message)
            else:
                print(Fore.LIGHTRED_EX + "Тег не может быть пустым")
        
        elif command == '/del':
            saved_tags = get_saved_tags()
            if saved_tags:
                try:
                    delete_input = command_args.strip()
                    if not delete_input:
                        delete_input = input(Fore.LIGHTCYAN_EX + "Введите номер тега для удаления: ").strip()
                    index = int(delete_input) - 1
                    success, message = delete_saved_tag(index)
                    color = Fore.LIGHTGREEN_EX if success else Fore.LIGHTRED_EX
                    print(color + message)
                except ValueError:
                    print(Fore.LIGHTRED_EX + "Неверный номер")
            else:
                print(Fore.LIGHTRED_EX + "Нет сохранённых тегов")
        
        elif command == '/use':
            try:
                use_input = command_args.strip()
                if not use_input:
                    use_input = input(Fore.LIGHTCYAN_EX + "Введите номер тега: ").strip()
            
                saved_tags = get_saved_tags()
                tag_index = int(use_input) - 1
                if 0 <= tag_index < len(saved_tags):
                    return saved_tags[tag_index]['tag']
                else:
                        print(Fore.LIGHTRED_EX + "Неверный номер тега")
            except ValueError:
                print(Fore.LIGHTRED_EX + "Неверный ввод")
        
        
        elif command == '/exit':
            restart_parent_module(parent_module)
        
        else:
            print(Fore.LIGHTRED_EX + "Неизвестная команда")
