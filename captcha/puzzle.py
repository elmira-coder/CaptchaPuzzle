"""
captcha/puzzle.py

Файл отвечает за генерацию пазл-капчи.

Основная задача:
- выбрать случайное изображение
- вырезать из него "пазл-квадрат"
- затемнить фон в месте выреза
- сохранить фон и кусочек на сервер
- вернуть фронтенду данные для отображения и проверки

Используется библиотека PIL для работы с изображениями.
"""

import random
import uuid  # для генерации уникальных имён файлов
from PIL import Image, ImageDraw  # работа с изображениями
import os

# Папка с исходными картинками для капчи
SOURCE_DIR = "images/source"

# Папка, куда будут сохраняться сгенерированные изображения капчи
GENERATED_DIR = "static/generated"

# Ширина и высота капчи (фона)
CAPTCHA_WIDTH = 300
CAPTCHA_HEIGHT = 180

# Размер пазла (квадратного кусочка)
PUZZLE_SIZE = 50

# Отступ от края фона, чтобы пазл не выходил за границы
MARGIN = 10


def generate_puzzle():
    """
    Генерация новой пазл-капчи.

    Возвращает словарь с:
    - bg     : путь к изображению фона
    - piece  : путь к изображению пазла
    - answer : координаты X и Y правильного положения пазла
    - size   : размеры фона и пазла
    """
    # Создаём папку для сгенерированных файлов, если её нет
    os.makedirs(GENERATED_DIR, exist_ok=True)

    # Выбираем случайное изображение из папки SOURCE_DIR
    src = random.choice(os.listdir(SOURCE_DIR))
    img = Image.open(os.path.join(SOURCE_DIR, src)).convert("RGBA")

    # Приводим изображение к фиксированному размеру
    img = img.resize((CAPTCHA_WIDTH, CAPTCHA_HEIGHT))

    # Случайная позиция пазла внутри изображения с учётом отступов
    x = random.randint(MARGIN, CAPTCHA_WIDTH - PUZZLE_SIZE - MARGIN)
    y = random.randint(MARGIN, CAPTCHA_HEIGHT - PUZZLE_SIZE - MARGIN)

    # Вырезаем квадратный кусок (пазл) из изображения
    piece = img.crop((x, y, x + PUZZLE_SIZE, y + PUZZLE_SIZE))

    # Создаём прозрачный слой для затемнения фона
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Рисуем полупрозрачный прямоугольник на месте пазла
    # Это создаёт "отверстие" для пазла
    draw.rectangle(
        [x, y, x + PUZZLE_SIZE, y + PUZZLE_SIZE],
        fill=(0, 0, 0, 120),
    )

    # Объединяем исходное изображение с затемнённым слоем
    background = Image.alpha_composite(img, overlay)

    # Генерируем уникальный идентификатор для имени файлов
    uid = str(uuid.uuid4())
    bg_path = f"{GENERATED_DIR}/{uid}_bg.png"
    piece_path = f"{GENERATED_DIR}/{uid}_piece.png"

    # Сохраняем фон и вырезанный пазл
    background.save(bg_path)
    piece.save(piece_path)

    # Возвращаем данные для фронтенда
    return {
        "bg": f"/static/generated/{uid}_bg.png",   # путь к фону
        "piece": f"/static/generated/{uid}_piece.png",  # путь к пазлу
        "answer": {"x": x, "y": y},  # правильные координаты для проверки
        "size": {
            "width": CAPTCHA_WIDTH,  # ширина фона
            "height": CAPTCHA_HEIGHT, # высота фона
            "piece": PUZZLE_SIZE      # размер пазла
        }
    }
