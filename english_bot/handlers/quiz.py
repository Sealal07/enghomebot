import random
from aiogram import Router, F, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import select
from database.engine import SessionLocal
from database.models import TestQuestion, User
from utils.keyboards import quiz_levels

router = Router()


@router.message(F.text == "📝 Тесты")
async def start_quiz(message: types.Message):
    # Используем твою функцию из keyboards.py
    await message.answer("Выбери уровень сложности для теста:", reply_markup=quiz_levels())


@router.callback_query(F.data.startswith("quiz_"))
async def send_quiz_poll(callback: types.CallbackQuery):
    # Получаем уровень (например, A1 или B1) из callback_data (quiz_A1)
    level = callback.data.split("_")[1]

    async with SessionLocal() as session:
        # 1. Получаем случайный вопрос из БД по выбранному уровню
        result = await session.execute(
            select(TestQuestion).where(TestQuestion.level == level)
        )
        questions = result.scalars().all()

        if not questions:
            await callback.answer("Для этого уровня еще не добавлено вопросов в БД.", show_alert=True)
            return

        q = random.choice(questions)
        # Предполагаем, что варианты в БД хранятся строкой через запятую
        options = q.options.split(",")

        # 2. Отправляем сам опрос
        await callback.message.answer_poll(
            question=q.question_text,
            options=options,
            type="quiz",
            correct_option_id=q.correct_option,
            is_anonymous=False
        )

    # 3. Отправляем кнопки управления тестом
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="➡️ Следующий вопрос", callback_data=f"quiz_{level}"))
    builder.row(types.InlineKeyboardButton(text="🛑 Завершить тест", callback_data="quiz_stop"))

    await callback.message.answer("Выбери ответ выше и нажми «Следующий», чтобы продолжить.",
                                  reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data == "quiz_stop")
async def stop_quiz(callback: types.CallbackQuery):
    await callback.message.edit_text("Тестирование завершено. Возвращайся скорее!")