from aiogram import Router, F, types
from database.engine import SessionLocal
from database.models import User

router = Router()


@router.message(F.text == "💡 Идиома дня")
async def get_idiom(message: types.Message):
    # Имитация получения из БД [cite: 77]
    text = (
        "💡 **Идиома:** To break the ice\n"
        "✅ **Перевод:** Растопить лед\n"
        "📝 **Пример:** A joke is a good way to break the ice."
    )
    await message.answer(text, parse_mode="Markdown")


@router.message(F.text == "📊 Мой прогресс")
async def show_progress(message: types.Message):
    async with SessionLocal() as session:
        user = await session.get(User, message.from_user.id)
        # Формула: Accuracy = Correct/Total * 100% [cite: 71]
        accuracy = (user.correct_answers / user.total_questions * 100) if user.total_questions > 0 else 0

        await message.answer(
            f"📈 **Твоя статистика:**\n"
            f"Верных ответов: {user.correct_answers}/{user.total_questions}\n"
            f"Точность: {accuracy:.1f}%"
        )