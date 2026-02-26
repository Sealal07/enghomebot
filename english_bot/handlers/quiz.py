from aiogram import Router, F, types
from aiogram.types import Poll
from utils.keyboards import quiz_levels

router = Router()

@router.message(F.text == "📝 Тесты")
async def start_quiz(message: types.Message):
    await message.answer("Выбери уровень сложности:", reply_markup=quiz_levels())

@router.callback_query(F.data.startswith("quiz_"))
async def send_quiz_poll(callback: types.CallbackQuery):
    # В реальности здесь будет запрос к таблице Questions
    await callback.message.answer_poll(
        question="Choose the correct form: 'She ___ to the gym every day.'",
        options=["go", "goes", "going", "gone"],
        type="quiz",
        correct_option_id=1,
        is_anonymous=False
    )
    await callback.answer()