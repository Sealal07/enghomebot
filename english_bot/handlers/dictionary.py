import random
from aiogram import Router, F, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import select
from database.engine import SessionLocal, update_word_progress
from database.models import PersonalWord

router = Router()


@router.message(F.text == "📖 Мой словарь")
async def dictionary_menu(message: types.Message):
    builder = InlineKeyboardBuilder()
    # Добавляем callback_data с индексом страницы 0
    builder.row(types.InlineKeyboardButton(text="📜 Список слов", callback_data="dict_list_0"))
    builder.row(types.InlineKeyboardButton(text="🎴 Карточки", callback_data="dict_cards"))
    await message.answer("Выбери режим работы со словарем:", reply_markup=builder.as_markup())


# --- РЕЖИМ СПИСКА (с пагинацией) ---
@router.callback_query(F.data.startswith("dict_list_"))
async def show_dict_list(callback: types.CallbackQuery):
    page = int(callback.data.split("_")[2])
    async with SessionLocal() as session:
        # Берем по 10 слов для страницы
        result = await session.execute(
            select(PersonalWord)
            .where(PersonalWord.user_id == callback.from_user.id)
            .limit(10).offset(page * 10)
        )
        words = result.scalars().all()

        if not words and page == 0:
            await callback.answer("В твоем словаре еще нет слов!", show_alert=True)
            return
        elif not words:
            await callback.answer("Это последняя страница.")
            return

        text = "📖 **Твои слова:**\n\n"
        for w in words:
            status = "✅" if w.is_learned else "⏳"
            text += f"{status} {w.word} — {w.translation}\n"

        builder = InlineKeyboardBuilder()
        if page > 0:
            builder.add(types.InlineKeyboardButton(text="⬅️ Назад", callback_data=f"dict_list_{page - 1}"))
        builder.add(types.InlineKeyboardButton(text="➡️ Вперед", callback_data=f"dict_list_{page + 1}"))

        await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="Markdown")


# --- РЕЖИМ КАРТОЧЕК ---
@router.callback_query(F.data == "dict_cards")
async def show_card(callback: types.CallbackQuery):
    async with SessionLocal() as session:
        # Ищем только те слова, которые пользователь еще не выучил
        result = await session.execute(
            select(PersonalWord).where(
                PersonalWord.user_id == callback.from_user.id,
                PersonalWord.is_learned == False
            )
        )
        words = result.scalars().all()

        if not words:
            await callback.message.edit_text("🎉 Ура! Все слова изучены или словарь пуст.")
            return

        word = random.choice(words)  # Выбираем случайное слово

        builder = InlineKeyboardBuilder()
        # Передаем ID слова в кнопку, чтобы знать, что именно показывать в следующем шаге
        builder.row(types.InlineKeyboardButton(text="👁 Показать перевод", callback_data=f"show_trans_{word.id}"))
        await callback.message.edit_text(f"Как переводится?\n\n**{word.word}**", reply_markup=builder.as_markup(),
                                         parse_mode="Markdown")


@router.callback_query(F.data.startswith("show_trans_"))
async def show_translation_with_choice(callback: types.CallbackQuery):
    word_id = int(callback.data.split("_")[2])

    async with SessionLocal() as session:
        word = await session.get(PersonalWord, word_id)

        builder = InlineKeyboardBuilder()
        builder.row(
            types.InlineKeyboardButton(text="✅ Помню", callback_data=f"word_up_{word_id}"),
            types.InlineKeyboardButton(text="❌ Забыл", callback_data=f"word_down_{word_id}")
        )

        await callback.message.edit_text(
            f"Слово: **{word.word}**\nПеревод: **{word.translation}**",
            reply_markup=builder.as_markup(),
            parse_mode="Markdown"
        )


@router.callback_query(F.data.startswith("word_"))
async def handle_word_progress(callback: types.CallbackQuery):
    # Разбираем callback: word_up_ID или word_down_ID
    parts = callback.data.split("_")
    is_remembered = (parts[1] == "up")
    word_id = int(parts[2])

    await update_word_progress(word_id, is_remembered)

    # Сразу вызываем функцию показа следующей карточки, чтобы цикл не прерывался
    await show_card(callback)