import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from handlers import common, translator, quiz, daily, dictionary
from database.engine import init_db
from utils.scheduler import setup_scheduler

async def main():
    # Настройка логов
    logging.basicConfig(level=logging.INFO)

    # Инициализация БД (создание таблиц) [cite: 8, 26, 27]
    await init_db()

    # Инициализация бота и диспетчера с хранилищем состояний
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # Подключаем роутеры. 
    # Важно: translator.router должен быть в списке, 
    # но благодаря FSM он не будет перехватывать чужие команды.
    dp.include_routers(
        common.router,
        daily.router,
        quiz.router,
        dictionary.router,
        translator.router  # Содержит хендлер TranslatorStates.waiting_for_text
    )

    # Настройка планировщика APScheduler для "Слова дня" [cite: 10, 52]
    scheduler = setup_scheduler(bot)
    scheduler.start()

    # Запуск бота
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Бот остановлен")