from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from deep_translator import GoogleTranslator
from utils.keyboards import translation_inline
from database.engine import add_to_personal_dict

router = Router()


# Определяем состояния для переводчика [cite: 21, 41]
class TranslatorStates(StatesGroup):
    waiting_for_text = State()


@router.message(F.text == "🌐 Переводчик")
async def ask_translation(message: types.Message, state: FSMContext):
    """Сценарий: Перевод и сохранение слова [cite: 41]"""
    await message.answer("Пришли мне слово или фразу на английском или русском. [cite: 44, 45]")
    # Устанавливаем состояние ожидания текста
    await state.set_state(TranslatorStates.waiting_for_text)


@router.message(TranslatorStates.waiting_for_text)
async def translate_text(message: types.Message, state: FSMContext):
    """Логика перевода через deep_translator [cite: 7, 21, 47]"""

    # Если пользователь нажал на другую кнопку меню, выходим из режима перевода
    if message.text in ["📝 Тесты", "📖 Мой словарь", "📊 Мой прогресс", "💡 Идиома дня"]:
        await state.clear()
        return  # aiogram пропустит сообщение дальше к нужному хендлеру

    # Определяем направление перевода (автоматически) [cite: 47]
    translated = GoogleTranslator(source='auto', target='ru').translate(message.text)

    # Если результат совпадает с оригиналом, пробуем перевести на английский [cite: 47]
    if translated.lower() == message.text.lower():
        translated = GoogleTranslator(source='ru', target='en').translate(message.text)

    # Отправляем перевод с кнопкой добавления в словарь [cite: 48, 49]
    await message.answer(
        f"Перевод: {translated}",
        reply_markup=translation_inline(message.text, translated)
    )
    # Состояние не сбрасываем (await state.clear()), чтобы пользователь мог
    # переводить несколько слов подряд.


@router.callback_query(F.data.startswith("add_"))
async def add_word_callback(callback: types.CallbackQuery):
    """Добавление слова в таблицу Personal Dictionary [cite: 50]"""
    data = callback.data.split("_")
    word = data[1]
    translation = data[2]

    await add_to_personal_dict(callback.from_user.id, word, translation)
    await callback.answer(f"✅ Слово '{word}' добавлено! [cite: 22]")
    await callback.message.edit_reply_markup(reply_markup=None)