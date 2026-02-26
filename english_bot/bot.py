import asyncio
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from handlers import common, translator, quiz
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime
import logging
from sqlalchemy import select, func
from database.models import User, PersonalWord # Допустим, слова берем из общей базы слов
# bot.py (обновленный фрагмент)
from database.engine import init_db, SessionLocal  # Не забудь импорт!


async def daily_word_job(bot: Bot):
    async with SessionLocal() as session:
        # 1. Получаем случайное слово из таблицы (здесь должна быть таблица с общими словами)
        # Для примера берем из таблицы слов, если она у тебя создана
        result = await session.execute(select(PersonalWord).order_by(func.random()).limit(1))
        word_data = result.scalar_one_or_none()

        if not word_data:
            logging.warning("Таблица слов пуста. Рассылка отменена.")
            return

        # 2. Получаем список всех ID пользователей [cite: 26, 27, 56]
        user_result = await session.execute(select(User.id))
        user_ids = user_result.scalars().all()

        # 3. Формируем текст сообщения [cite: 56, 57, 58]
        text = (
            f"🌟 **Слово дня: {word_data.word}**\n"
            f"Перевод: {word_data.translation}\n"
            f"Пример: _{word_data.example if hasattr(word_data, 'example') else 'No example available'}_"
        )

        # 4. Рассылка
        for user_id in user_ids:
            try:
                await bot.send_message(user_id, text, parse_mode="Markdown")
            except Exception as e:
                logging.error(f"Не удалось отправить сообщение пользователю {user_id}: {e}")





async def main():
    # Создаем таблицы, если их нет
    await init_db()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # Подключаем ВСЕ роутеры из твоей структуры
    from handlers import daily, dictionary
    dp.include_routers(
        common.router,
        translator.router,
        quiz.router,
        daily.router,
        dictionary.router
    )

    # Инициализация планировщика через твой utils/scheduler.py
    from utils.scheduler import setup_scheduler
    scheduler = setup_scheduler(bot)
    scheduler.start()

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
#!/usr/bin/env python3
# Точка входа в бота

