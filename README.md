# BlackHatSMM Telegram Bot

Telegram-бот для управления VA (Virtual Assistants) и мониторинга Reddit аккаунтов.

## Возможности

- 🔐 Авторизация через email и пароль (как на сайте)
- 📱 Просмотр всех Reddit аккаунтов
- 👥 Управление VA ассистентами
- 📊 Детальная информация по каждому VA
- 💎 Поддержка планов подписок (SILVER, GOLD, PLATINUM)

## Установка

1. Клонируйте проект:
```bash
git clone <repository-url>
cd blackhatsmm_bot
```
СТАС
2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Настройте .env файл:
```env
BOT_TOKEN=your_telegram_bot_token
DATABASE_URL=postgresql://user:pass@host:port/dbname
```

4. Запустите бота:
```bash
python main.py
```

## Создание Telegram бота

1. Найдите @BotFather в Telegram
2. Отправьте `/newbot`
3. Укажите имя: `BlackHatSMM Bot`
4. Укажите username: `blackhatsmm_bot`
5. Скопируйте токен в .env файл

## Структура проекта

- `main.py` - основной файл запуска
- `database.py` - работа с PostgreSQL
- `handlers.py` - обработчики команд
- `states.py` - FSM состояния
- `.env` - конфигурация (создать самостоятельно)

## Использование

1. Найдите бота в Telegram
2. Отправьте `/start`
3. Введите email и пароль от сайта
4. Пользуйтесь меню для просмотра аккаунтов и VA

## Безопасность

- Пароли проверяются через bcrypt
- Сообщения с паролями автоматически удаляются
- Конфигурация в .env файле
- Проверка активности аккаунтов

## База данных

Бот работает с существующей схемой BlackHatSMM и добавляет только:
- `users.telegram_id` - для привязки Telegram аккаунтов
- `va.telegram_id` - для VA с Telegram (опционально)

Никаких других изменений в структуру БД не вносится.
