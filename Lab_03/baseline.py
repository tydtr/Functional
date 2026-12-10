"""Mutable reference model used only for performance comparison."""

from dataclasses import dataclass, field


@dataclass
class MutableBook:
    id: int
    title: str
    available: bool = True
    edition: int = 1
    genres: set[str] = field(default_factory=set)
    metadata: dict[str, object] = field(default_factory=dict)


def mutable_add_genre(book: MutableBook, genre: str) -> MutableBook:
    book.genres.add(genre)
    return book


def mutable_change_availability(book: MutableBook, available: bool) -> MutableBook:
    book.available = available
    return book
