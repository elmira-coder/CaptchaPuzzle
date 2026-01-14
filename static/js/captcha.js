/*
captcha.js

Файл отвечает за работу фронтенда капчи и форм регистрации/логина.

Основные функции:
1. Загружает пазл-капчу с сервера
2. Двигает пазл по горизонтали с помощью ползунка
3. Проверяет правильность размещения пазла через сервер
4. Управляет кнопкой регистрации и входа
*/

// Находим элементы на странице
const bg = document.getElementById("bg");         // изображение фона капчи
const piece = document.getElementById("piece");   // изображение пазла
const slider = document.getElementById("slider"); // ползунок
const submit = document.getElementById("submit"); // кнопка отправки формы

// Переменные для правильной позиции пазла и максимального движения
let answerX = 0;  // правильная координата X пазла
let answerY = 0;  // правильная координата Y пазла
let maxMove = 0;  // максимальное смещение пазла по горизонтали

// Загружаем капчу с сервера
fetch("/captcha")
    .then(r => r.json())
    .then(data => {
        // Устанавливаем изображения фона и пазла
        bg.src = data.bg;
        piece.src = data.piece;

        // Сохраняем правильные координаты для проверки
        answerX = data.answer.x;
        answerY = data.answer.y;

        // Максимальное смещение пазла: ширина фона - ширина пазла
        maxMove = data.size.width - data.size.piece;

        // Фиксируем точное вертикальное положение пазла
        piece.style.top = answerY + "px";

        // Начальная горизонтальная позиция — 0
        piece.style.left = "0px";
    });

// Обработчик движения ползунка
slider.addEventListener("input", () => {
    // Получаем процент сдвига от 0 до 100
    const percent = slider.value / 100;

    // Вычисляем фактическое смещение пазла по X
    const x = percent * maxMove;

    // Перемещаем пазл по горизонтали
    piece.style.left = x + "px";
});

// Обработчик отпускания ползунка (проверка капчи)
slider.addEventListener("change", () => {
    // Вычисляем горизонтальное отклонение от правильной позиции
    const dx = Math.abs(piece.offsetLeft - answerX);

    // Отправляем координаты на сервер для проверки
    fetch("/verify_captcha", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            x: piece.offsetLeft,        // текущая X координата
            y: answerY,                 // Y фиксируем
            answer: {x: answerX, y: answerY} // правильные координаты
        })
    })
    .then(r => r.json())
    .then(res => {
        if (res.ok) {
            // Если капча пройдена:
            submit.disabled = false;        // разблокируем кнопку отправки
            slider.disabled = true;         // блокируем ползунок
            piece.style.border = "2px solid #4CAF50"; // визуальный индикатор успеха
        } else {
            // Если капча не пройдена — сбрасываем
            slider.value = 0;
            piece.style.left = "0px";
        }
    });
});

/*
Работа с формой регистрации
*/

// Находим форму регистрации
const form = document.getElementById("register-form");

if (form) {
    // Перехватываем событие отправки формы
    form.addEventListener("submit", e => {
        e.preventDefault(); // предотвращаем стандартное поведение браузера

        // Отправляем данные формы на сервер через fetch
        fetch("/register_user", {
            method: "POST",
            body: new FormData(form) // создаём объект FormData из формы
        })
        .then(r => r.json())
        .then(res => {
            if (res.ok) {
                // Если регистрация успешна — уведомляем и переходим на страницу логина
                alert("Регистрация прошла успешно!");
                window.location.href = "/login";
            }
        });
    });
}

/*
Работа с формой логина
*/

// Находим форму логина
const loginForm = document.getElementById("login-form");

if (loginForm) {
    // Перехватываем событие отправки формы
    loginForm.addEventListener("submit", e => {
        e.preventDefault(); // предотвращаем стандартное поведение

        // Отправляем данные формы на сервер
        fetch("/login_user", {
            method: "POST",
            body: new FormData(loginForm)
        })
        .then(r => r.json())
        .then(res => {
            if (res.ok) {
                // Успешный вход
                alert("Вход выполнен успешно");
            } else {
                // Неверный логин или пароль
                alert("Неверный логин или пароль");
            }
        });
    });
}
