from aiogram import Router, F, types
from deep_translator import GoogleTranslator
from utils.keyboards import translation_inline
# handlers/translator.py (дополнение)
from database.engine import add_to_personal_dict



# Предполагаем наличие функции db.add_to_dict

router = Router()


@router.message(F.text == "🌐 Переводчик")
async def ask_translation(message: types.Message):
    await message.answer("Пришли мне слово или фразу на английском или русском.")


@router.message()
async def translate_text(message: types.Message):
    # Если это не команда, переводим
    translated = GoogleTranslator(source='auto', target='ru').translate(message.text)
    if translated == message.text:  # Если ввели на русском, переводим на англ
        translated = GoogleTranslator(source='ru', target='en').translate(message.text)

    await message.answer(f"Перевод: {translated}",
                         reply_markup=translation_inline(message.text, translated))

@router.callback_query(F.data.startswith("add_"))
async def add_word_callback(callback: types.CallbackQuery):
    # Данные приходят в формате "add_word_translation"
    # Для надежности лучше использовать CallbackData factory, но пока так:
    data = callback.data.split("_")
    word = data[1]
    translation = data[2]

    await add_to_personal_dict(callback.from_user.id, word, translation)
    await callback.answer(f"✅ Слово '{word}' добавлено!")
    await callback.message.edit_reply_markup(reply_markup=None)  # Убираем кнопку