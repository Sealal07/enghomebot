from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from .models import Base, User, PersonalWord
from config import DATABASE_URL
from sqlalchemy import update, select
engine = create_async_engine(DATABASE_URL, echo=False)
SessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_or_create_user(user_id: int, username: str = None):
    async with SessionLocal() as session:
        user = await session.get(User, user_id)
        if not user:
            user = User(id=user_id, username=username)
            session.add(user)
            await session.commit()
        return user

# database/engine.py (дополнение)

async def update_word_progress(word_id: int, remembered: bool):
    async with SessionLocal() as session:
        word = await session.get(PersonalWord, word_id)
        if not word:
            return

        if remembered:
            word.learned_count += 1
            if word.learned_count >= 3:
                word.is_learned = True
        else:
            # Не даем уйти в минус и сбрасываем статус "изучено"
            word.learned_count = max(0, word.learned_count - 1)
            word.is_learned = False

        await session.commit()


async def add_to_personal_dict(user_id: int, word: str, translation: str):
    async with SessionLocal() as session:
        # Проверяем на дубликаты
        existing = await session.execute(
            select(PersonalWord).where(
                PersonalWord.user_id == user_id,
                PersonalWord.word == word
            )
        )
        if existing.scalar_one_or_none():
            return  # Слово уже есть

        new_word = PersonalWord(
            user_id=user_id,
            word=word,
            translation=translation
        )
        session.add(new_word)
        await session.commit()