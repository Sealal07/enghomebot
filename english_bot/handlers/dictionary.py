from aiogram import Router, F, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database.engine import update_word_progress


router = Router()

@router.message(F.text == "📖 Мой словарь")
async def dictionary_menu(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="📜 Список слов", callback_data="dict_list"))
    builder.row(types.InlineKeyboardButton(text="🎴 Карточки", callback_data="dict_cards"))
    await message.answer("Выбери режим работы со словарем:", reply_markup=builder.as_markup())

@router.callback_query(F.data == "dict_cards")
async def show_card(callback: types.CallbackQuery):
    # Сценарий карточек [cite: 94, 97]
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="👁 Показать перевод", callback_data="show_trans"))
    await callback.message.edit_text("Слово: **Resilience**", reply_markup=builder.as_markup(), parse_mode="Markdown")


# handlers/dictionary.py


# Хендлер для показа перевода
@router.callback_query(F.data == "show_trans")
async def show_translation_with_choice(callback: types.CallbackQuery):
    # В реальности здесь нужно передавать ID слова через callback_data
    # Для примера используем ID = 1
    word_id = 1

    builder = InlineKeyboardBuilder()
    # Кнопки выбора
    builder.row(
        types.InlineKeyboardButton(text="✅ Помню", callback_data=f"word_up_{word_id}"),
        types.InlineKeyboardButton(text="❌ Забыл", callback_data=f"word_down_{word_id}")
    )

    # Показываем перевод (в реальности берется из БД)
    await callback.message.edit_text(
        "Слово: **Resilience**\nПеревод: **Стойкость**",
        reply_markup=builder.as_markup(),
        parse_mode="Markdown"
    )


# Хендлер для обработки прогресса
@router.callback_query(F.data.startswith("word_"))
async def handle_word_progress(callback: types.CallbackQuery):
    action_data = callback.data.split("_")
    action = action_data[1]  # up или down
    word_id = int(action_data[2])

    is_remembered = (action == "up")

    # Вызываем функцию обновления в БД
    await update_word_progress(word_id, is_remembered)

    # Ответ пользователю и переход к следующей карточке
    response_text = "💪 Так держать!" if is_remembered else "Ничего, повторение — мать учения!"
    await callback.answer(response_text)

    # Здесь можно вызвать функцию показа следующей карточки
    await show_card(callback)