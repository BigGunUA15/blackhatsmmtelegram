import asyncio
import logging
import os
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from database import Database
from handlers import router

# Загружаем переменные окружения
load_dotenv()

# Конфигурация
BOT_TOKEN = os.getenv('BOT_TOKEN')
DATABASE_URL = os.getenv('DATABASE_URL')

if not BOT_TOKEN or not DATABASE_URL:
    raise ValueError("Не указаны BOT_TOKEN или DATABASE_URL в .env файле")

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

async def main():
    """Основная функция запуска бота"""

    # Инициализация базы данных
    db = Database(DATABASE_URL)
    await db.connect()
    await db.add_telegram_id_columns()

    # Инициализация бота и диспетчера
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # Сохраняем экземпляр БД в боте для доступа из хэндлеров
    bot['db'] = db

    # Регистрируем роутеры
    dp.include_router(router)

    try:
        logging.info("🚀 Запуск BlackHatSMM Telegram Bot...")
        logging.info(f"🤖 Bot username: @{(await bot.get_me()).username}")

        # Запускаем поллинг
        await dp.start_polling(bot)

    except Exception as e:
        logging.error(f"❌ Ошибка при запуске бота: {e}")
    finally:
        # Закрываем соединения
        await db.close()
        await bot.session.close()
        logging.info("🛑 Бот остановлен")

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("🛑 Получен сигнал остановки")
    except Exception as e:
        logging.error(f"❌ Критическая ошибка: {e}")
