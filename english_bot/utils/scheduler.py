import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from sqlalchemy import select, func
from database.engine import SessionLocal
from database.models import User, Word  # Предполагается наличие общей таблицы слов


async def send_daily_word(bot: Bot):
    """
    Сценарий: Ежедневное «Слово дня» (Автоматика) [cite: 51]
    """
    async with SessionLocal() as session:
        # 1. Берем случайное слово из заранее подготовленной базы данных
        result = await session.execute(select(Word).order_by(func.random()).limit(1))
        word_data = result.scalar_one_or_none()

        if not word_data:
            logging.warning("Таблица слов (Words) пуста. Рассылка невозможна.")
            return

        # 2. Получаем список всех зарегистрированных пользователей [cite: 27, 56]
        user_result = await session.execute(select(User.id))
        user_ids = user_result.scalars().all()

        # 3. Формируем сообщение согласно ТЗ
        # Сообщение включает: Слово, Перевод и Пример
        text = (
            f"🌟 **Слово дня: {word_data.word}**\n"
            f"Перевод: {word_data.translation}\n"
            f"Пример: _{word_data.example}_"
        )

        # 4. Рассылаем всем активным пользователям [cite: 56]
        for user_id in user_ids:
            try:
                await bot.send_message(user_id, text, parse_mode="Markdown")
            except Exception as e:
                logging.error(f"Ошибка при отправке пользователю {user_id}: {e}")


def setup_scheduler(bot: Bot):
    """
    Настройка планировщика APScheduler [cite: 10]
    """
    scheduler = AsyncIOScheduler()

    # Срабатывает раз в сутки в 10:00 [cite: 17, 52]
    scheduler.add_job(
        send_daily_word,
        "cron",
        hour=10,
        minute=0,
        args=[bot],
        timezone="Europe/Moscow"  # Укажите ваш часовой пояс
    )

    return scheduler