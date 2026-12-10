"""Immutable domain models for a library catalog (variant 2)."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType


def make_metadata(source: Mapping[str, object] | None = None, **kwargs: object) -> Mapping[str, object]:
    """Create a read-only metadata mapping backed by a private copy."""
    data: dict[str, object] = dict(source or {})
    data.update(kwargs)
    return MappingProxyType(data)


@dataclass(frozen=True, slots=True)
class Author:
    """Immutable library author."""

    id: int
    full_name: str
    country: str
    birth_year: int | None
    awards: frozenset[str]
    metadata: Mapping[str, object]

    def __post_init__(self) -> None:
        if self.id <= 0:
            raise ValueError("Author id must be positive")
        if not self.full_name.strip():
            raise ValueError("Author name cannot be empty")
        object.__setattr__(self, "awards", frozenset(self.awards))
        object.__setattr__(self, "metadata", make_metadata(self.metadata))

    def __hash__(self) -> int:
        return hash((self.id, self.full_name, self.country, self.birth_year, self.awards))


@dataclass(frozen=True, slots=True)
class Book:
    """Immutable book record in the library catalog."""

    id: int
    title: str
    author: Author
    publication_year: int
    edition: int
    available: bool
    genres: frozenset[str]
    metadata: Mapping[str, object]

    def __post_init__(self) -> None:
        if self.id <= 0:
            raise ValueError("Book id must be positive")
        if not self.title.strip():
            raise ValueError("Book title cannot be empty")
        if self.edition < 1:
            raise ValueError("Edition must be at least 1")
        if self.publication_year < 0:
            raise ValueError("Publication year cannot be negative")
        object.__setattr__(self, "genres", frozenset(self.genres))
        object.__setattr__(self, "metadata", make_metadata(self.metadata))

    def __hash__(self) -> int:
        # MappingProxyType is not hashable; metadata is excluded from identity.
        return hash(
            (
                self.id,
                self.title,
                self.author,
                self.publication_year,
                self.edition,
                self.available,
                self.genres,
            )
        )
