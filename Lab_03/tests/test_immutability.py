from dataclasses import FrozenInstanceError
from types import MappingProxyType

import pytest

from core import (
    add_author_award,
    add_genre,
    change_availability,
    create_example_author,
    create_example_book,
    create_new_edition,
)
from model import Author, Book, make_metadata


def test_domain_entities_are_frozen() -> None:
    book = create_example_book()
    with pytest.raises(FrozenInstanceError):
        book.title = "Changed"  # type: ignore[misc]
    author = create_example_author()
    with pytest.raises(FrozenInstanceError):
        author.full_name = "Changed"  # type: ignore[misc]


def test_immutable_collection_types_and_metadata() -> None:
    book = create_example_book()
    assert isinstance(book.genres, frozenset)
    assert isinstance(book.metadata, MappingProxyType)
    assert isinstance(book.author.awards, frozenset)


def test_add_genre_is_pure_update() -> None:
    original = create_example_book()
    updated = add_genre(original, "історичний роман")
    assert updated is not original
    assert "історичний роман" not in original.genres
    assert "історичний роман" in updated.genres

def test_change_availability_is_pure_update() -> None:
    original = create_example_book()
    updated = change_availability(original, False)
    assert updated is not original
    assert original.available is True
    assert updated.available is False

def test_new_edition_preserves_previous_book() -> None:
    original = create_example_book()
    updated = create_new_edition(original, 2026)
    assert updated is not original
    assert original.edition == 1
    assert updated.edition == 2
    assert updated.publication_year == 2026
    assert updated.metadata["previous_edition"] == 1

def test_author_award_update_is_pure() -> None:
    author = create_example_author()
    updated = add_author_award(author, "Shevchenko National Prize")
    assert updated is not author
    assert "Shevchenko National Prize" not in author.awards
    assert "Shevchenko National Prize" in updated.awards

def test_metadata_is_read_only_and_source_is_copied() -> None:
    source = {"publisher": "Old"}
    metadata = make_metadata(source)
    source["publisher"] = "Changed"
    assert metadata["publisher"] == "Old"
    with pytest.raises(TypeError):
        metadata["publisher"] = "Blocked"  # type: ignore[index]

def test_constructor_defensively_copies_mutable_inputs() -> None:
    author = create_example_author()
    genres = {"poetry"}
    metadata = {"shelf": "B-1"}
    book = Book(9, "Test", author, 2020, 1, True, genres, metadata)  # type: ignore[arg-type]
    genres.add("drama")
    metadata["shelf"] = "B-2"
    assert book.genres == frozenset({"poetry"})
    assert book.metadata["shelf"] == "B-1"

def test_book_is_hashable() -> None:
    book = create_example_book()
    updated = add_genre(book, "poetry")
    assert len({book, updated}) == 2
    assert {book: "original"}[book] == "original"

def test_invalid_values_are_rejected() -> None:
    with pytest.raises(ValueError):
        add_genre(create_example_book(), "  ")
    with pytest.raises(ValueError):
        create_new_edition(create_example_book(), 1900)
    with pytest.raises(ValueError):
        Author(0, "", "", None, frozenset(), {})
