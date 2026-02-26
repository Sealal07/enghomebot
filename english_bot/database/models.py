from sqlalchemy import Column, Integer, String, BigInteger, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(BigInteger, primary_key=True) # Telegram ID [cite: 26, 27]
    username = Column(String, nullable=True)
    # Статистика для прогресса [cite: 15, 65, 67]
    correct_answers = Column(Integer, default=0)
    total_questions = Column(Integer, default=0)
    current_level = Column(String, default="A1") # Для вывода статистики

class PersonalWord(Base):
    """Личный словарь пользователя [cite: 22, 50]"""
    __tablename__ = "personal_dictionary"
    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, ForeignKey("users.id"))
    word = Column(String)
    translation = Column(String)
    # Механика карточек: считаем правильные нажатия [cite: 101, 103]
    learned_count = Column(Integer, default=0)
    is_learned = Column(Boolean, default=False)

class Word(Base):
    """Общая база для рассылки 'Слово дня' [cite: 53, 56]"""
    __tablename__ = "words"
    id = Column(Integer, primary_key=True)
    word = Column(String) # Resilience [cite: 56]
    translation = Column(String) # Стойкость [cite: 57]
    example = Column(String, nullable=True) # Her resilience helped... [cite: 58]

class Idiom(Base):
    """База идиом [cite: 18, 77]"""
    __tablename__ = "idioms"
    id = Column(Integer, primary_key=True)
    phrase = Column(String) # To break the ice [cite: 78]
    translation = Column(String) # Растопить лед [cite: 80]
    example = Column(String) # A joke is a good way... [cite: 81]

class TestQuestion(Base):
    """Вопросы для тестов по уровням [cite: 12, 13]"""
    __tablename__ = "test_questions"
    id = Column(Integer, primary_key=True)
    level = Column(String) # A1, A2, B1, B2 [cite: 13, 61]
    question_text = Column(String) # Текст вопроса [cite: 14]
    options = Column(String) # Варианты ответов (через запятую или JSON) [cite: 14]
    correct_option = Column(Integer) # Индекс правильного ответа