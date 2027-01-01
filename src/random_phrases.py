import sys
import time

random_phrases_text = [
    "son",
    "До слободы доеду?",
    "Ты как-то связан с даркнетом?",
    "Фын фюхи",
    "Черешня > Клубника",
    "Эго17.",
    "Интересный факт: Первая весрия этого проекта вышла 22 Сентября 2025 года!!",
    "Gopnik521488",
    "Hi, my name is Tom Pearl",
    "Это Рофлс",
    "Tiki Tiki or Yara Yara?",
    "Мастер в силовой лиге сложнее Про ранга",
    "Folk",
    "The fog is coming.",
    "бу.",
    'А ну ка иди сюда я тебе колитку разьебу - Миша литвин 2024',
    "стоп а где колбаска стоп",
    
]

def typewriter_effect(text, delay=0.088):
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
