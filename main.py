import os
import sys

# Определяем базовую директорию (текущая папка или переданный путь)
if len(sys.argv) > 1:
    base_path = sys.argv[1]
else:
    base_path = "english_bot"

# Структура папок и файлов
structure = {
    "": [  # Корневая папка english_bot
        "bot.py",
        "config.py"
    ],
    "database": [
        "models.py",
        "engine.py"
    ],
    "handlers": [
        "common.py",
        "quiz.py",
        "translator.py",
        "daily.py",
        "dictionary.py"
    ],
    "utils": [
        "scheduler.py",
        "keyboards.py"
    ]
}


def create_structure():
    """Создает файловую структуру проекта"""

    print(f"Создаем структуру проекта в: {os.path.abspath(base_path)}")

    try:
        # Создаем базовую папку
        os.makedirs(base_path, exist_ok=True)

        # Создаем подпапки и файлы
        for folder, files in structure.items():
            # Полный путь к папке
            if folder:
                folder_path = os.path.join(base_path, folder)
                os.makedirs(folder_path, exist_ok=True)
                print(f"📁 Создана папка: {folder}")
            else:
                folder_path = base_path

            # Создаем файлы в папке
            for file in files:
                file_path = os.path.join(folder_path, file)
                if not os.path.exists(file_path):
                    with open(file_path, 'w', encoding='utf-8') as f:
                        # Добавляем базовое содержимое для некоторых файлов
                        if file == "__init__.py":
                            f.write(f'# Инициализация модуля {folder}\n')
                        elif file == "bot.py":
                            f.write('#!/usr/bin/env python3\n# Точка входа в бота\n\n')
                        elif file == "config.py":
                            f.write('# Конфигурация бота\nimport os\n\n')
                    print(f"   📄 Создан файл: {file}")
                else:
                    print(f"   ⚠️ Файл уже существует: {file}")

        # Создаем __init__.py в каждой папке для импортов
        for folder in structure.keys():
            if folder:  # Пропускаем корневую папку
                init_path = os.path.join(base_path, folder, "__init__.py")
                if not os.path.exists(init_path):
                    with open(init_path, 'w', encoding='utf-8') as f:
                        f.write(f'# Пакет {folder}\n')
                    print(f"   📄 Создан файл: __init__.py в {folder}")

        print(f"\n✅ Структура проекта успешно создана!")
        print(f"📍 Путь: {os.path.abspath(base_path)}")

        # Показываем созданную структуру
        print("\n📁 Итоговая структура:")
        show_structure(base_path)

    except Exception as e:
        print(f"❌ Ошибка при создании структуры: {e}")
        return False

    return True


def show_structure(path, prefix=""):
    """Рекурсивно показывает структуру папок и файлов"""
    try:
        items = sorted(os.listdir(path))
        for i, item in enumerate(items):
            if item.startswith('__pycache__') or item.endswith('.pyc'):
                continue

            is_last = i == len(items) - 1
            current_prefix = "└── " if is_last else "├── "
            item_path = os.path.join(path, item)

            if os.path.isdir(item_path):
                print(f"{prefix}{current_prefix}{item}/")
                new_prefix = prefix + ("    " if is_last else "│   ")
                show_structure(item_path, new_prefix)
            else:
                print(f"{prefix}{current_prefix}{item}")
    except Exception as e:
        print(f"Ошибка при отображении структуры: {e}")


def main():
    """Основная функция"""
    print("=" * 50)
    print("СОЗДАНИЕ СТРУКТУРЫ TELEGRAM БОТА ENGLISH_BOT")
    print("=" * 50)

    # Запрашиваем подтверждение
    print(f"\nБудет создана структура в папке: {base_path}")
    response = input("Продолжить? (y/n): ").strip().lower()

    if response == 'y' or response == 'yes':
        create_structure()
    else:
        print("❌ Операция отменена")

    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()