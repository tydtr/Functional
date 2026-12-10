"""Console demonstration for laboratory work 3, variant 2."""

from core import (
    add_genre,
    change_availability,
    create_example_book,
    create_new_edition,
    book_summary,
)


def main() -> None:
    book = create_example_book()
    while True:
        print("\n=== БІБЛІОТЕЧНИЙ КАТАЛОГ (варіант 2) ===")
        print("1. Показати книгу")
        print("2. Додати жанр")
        print("3. Змінити доступність")
        print("4. Створити нове видання")
        print("0. Вихід")
        choice = input("Оберіть дію: ").strip()
        try:
            if choice == "1":
                print(book_summary(book))
                print("Жанри:", ", ".join(sorted(book.genres)))
                print("Метадані:", dict(book.metadata))
            elif choice == "2":
                book = add_genre(book, input("Новий жанр: "))
                print("Створено нову версію запису.")
            elif choice == "3":
                value = input("Доступна? (так/ні): ").strip().lower()
                if value not in {"так", "ні"}:
                    raise ValueError("Введіть 'так' або 'ні'")
                book = change_availability(book, value == "так")
                print("Створено нову версію запису.")
            elif choice == "4":
                year_text = input("Рік нового видання (Enter — без зміни року): ").strip()
                year = int(year_text) if year_text else None
                book = create_new_edition(book, year)
                print("Створено нове видання.")
            elif choice == "0":
                print("До побачення!")
                break
            else:
                print("Невідомий пункт меню.")
        except (ValueError, TypeError) as error:
            print("Помилка:", error)


if __name__ == "__main__":
    main()
