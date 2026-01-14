"""
app.py

Главный файл Flask-приложения.

Отвечает за:
- запуск веб-сервера
- маршруты страниц (главная, регистрация, вход)
- работу с базой данных SQLite
- генерацию и проверку CAPTCHA
- регистрацию и авторизацию пользователей

Это учебная реализация без сессий и хеширования паролей.
"""

from flask import Flask, render_template, request, jsonify
import sqlite3
from captcha.puzzle import generate_puzzle
import math


# Создаём экземпляр Flask-приложения
app = Flask(__name__)

# Путь к файлу базы данных SQLite
DB = "data/users.db"

# Допустимая погрешность для CAPTCHA (в пикселях)
# Если пользователь поставил пазл ближе этого значения — капча считается пройденной
CAPTCHA_TOLERANCE = 12


def init_db():
    """
    Инициализация базы данных.

    Функция:
    - подключается к SQLite
    - создаёт таблицу users, если она ещё не существует

    Таблица users хранит:
    - id      — уникальный идентификатор пользователя
    - login   — логин
    - password — пароль (в учебных целях хранится в открытом виде)
    """
    with sqlite3.connect(DB) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                login TEXT,
                password TEXT
            )
            """
        )


@app.route("/")
def index():
    """
    Главная страница сайта.

    URL: /
    Метод: GET

    Просто отдаёт HTML-шаблон главной страницы,
    где есть описание проекта и кнопки входа / регистрации.
    """
    return render_template("index.html")


@app.route("/register")
def register():
    """
    Страница регистрации.

    URL: /register
    Метод: GET

    Возвращает HTML-страницу с формой регистрации и CAPTCHA.
    """
    return render_template("register.html")


@app.route("/login")
def login():
    """
    Страница входа.

    URL: /login
    Метод: GET

    Возвращает HTML-страницу с формой входа и CAPTCHA.
    """
    return render_template("login.html")


@app.route("/captcha")
def captcha():
    """
    Генерация CAPTCHA.

    URL: /captcha
    Метод: GET

    Вызывается с фронтенда через fetch().
    Делает следующее:
    - генерирует новую пазл-капчу
    - возвращает JSON с:
        - изображением фона
        - изображением пазла
        - правильными координатами
        - размерами капчи
    """
    data = generate_puzzle()
    return jsonify(data)


@app.route("/verify_captcha", methods=["POST"])
def verify_captcha():
    """
    Проверка CAPTCHA.

    URL: /verify_captcha
    Метод: POST

    Получает от фронтенда:
    - координаты, куда пользователь поставил пазл
    - правильные координаты отверстия

    Вычисляет расстояние между ними.
    Если расстояние меньше допустимой погрешности —
    CAPTCHA считается пройденной.
    """
    data = request.json

    # Разница по X и Y
    dx = data["x"] - data["answer"]["x"]
    dy = data["y"] - data["answer"]["y"]

    # Евклидово расстояние между точками
    dist = math.sqrt(dx * dx + dy * dy)

    # Возвращаем результат проверки
    return jsonify({"ok": dist <= CAPTCHA_TOLERANCE})


@app.route("/register_user", methods=["POST"])
def register_user():
    """
    Регистрация пользователя.

    URL: /register_user
    Метод: POST

    Получает данные формы:
    - login
    - password

    Сохраняет пользователя в базу данных.
    """
    login = request.form["login"]
    password = request.form["password"]

    with sqlite3.connect(DB) as conn:
        conn.execute(
            "INSERT INTO users (login, password) VALUES (?, ?)",
            (login, password),
        )

    # Возвращаем JSON, чтобы фронтенд понял, что всё прошло успешно
    return jsonify({"ok": True})


@app.route("/login_user", methods=["POST"])
def login_user():
    """
    Авторизация пользователя.

    URL: /login_user
    Метод: POST

    Получает логин и пароль из формы.
    Проверяет, существует ли такой пользователь в базе данных.

    Если пользователь найден — возвращает ok: true
    Иначе — ok: false
    """
    login = request.form["login"]
    password = request.form["password"]

    with sqlite3.connect(DB) as conn:
        cur = conn.execute(
            "SELECT * FROM users WHERE login=? AND password=?",
            (login, password)
        )
        user = cur.fetchone()

    return jsonify({"ok": bool(user)})


if __name__ == "__main__":
    """
    Точка входа в приложение.

    Выполняется только если файл запущен напрямую:
    python app.py

    Здесь:
    - создаётся база данных (если её ещё нет)
    - запускается Flask-сервер в режиме отладки
    """
    init_db()
    app.run(debug=True)
