"""Pure update operations for immutable library catalog entities."""

from dataclasses import replace

from model import Author, Book, make_metadata


def add_genre(book: Book, genre: str) -> Book:
    """Return a new book with an additional genre."""
    normalized = genre.strip().lower()
    if not normalized:
        raise ValueError("Genre cannot be empty")
    return replace(book, genres=book.genres | frozenset({normalized}))


def change_availability(book: Book, available: bool) -> Book:
    """Return a new book with updated availability."""
    if not isinstance(available, bool):
        raise TypeError("Availability must be bool")
    return replace(book, available=available)


def create_new_edition(book: Book, publication_year: int | None = None) -> Book:
    """Return a new edition, preserving the previous book record."""
    year = publication_year if publication_year is not None else book.publication_year
    if year < book.publication_year:
        raise ValueError("A new edition cannot have an earlier publication year")
    metadata = dict(book.metadata)
    metadata["previous_edition"] = book.edition
    return replace(
        book,
        edition=book.edition + 1,
        publication_year=year,
        metadata=make_metadata(metadata),
    )


def add_author_award(author: Author, award: str) -> Author:
    """Return a new author record with one additional award."""
    normalized = award.strip()
    if not normalized:
        raise ValueError("Award cannot be empty")
    return replace(author, awards=author.awards | frozenset({normalized}))


def create_example_author() -> Author:
    return Author(
        1,
        "Lesya Ukrainka",
        "Ukraine",
        1871,
        frozenset({"Classic literature"}),
        {"language": "Ukrainian"},
    )


def create_example_book() -> Book:
    return Book(
        id=101, title="Лісова пісня", author=create_example_author(),
        publication_year=1911, edition=1, available=True,
        genres=frozenset({"drama", "fantasy"}),
        metadata={"publisher": "Книголав", "shelf": "A-12", "language": "uk"},
    )


def book_summary(book: Book) -> str:
    status = "доступна" if book.available else "видана"
    return f"#{book.id} {book.title} — {book.author.full_name} | видання {book.edition} | {status}"
