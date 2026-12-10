"""Предметна модель товару з каталогу."""

from __future__ import annotations

from functools import total_ordering


@total_ordering
class Product:
    """Товар; порядок порівняння: rating, потім price, потім name."""

    def __init__(
        self, name: str, category: str, price: float, rating: float, stock: int
    ) -> None:
        self.name = " ".join(name.split()).title()
        self.category = category.strip().title()
        self.price = float(price)
        self.rating = float(rating)
        self.stock = int(stock)

    def _key(self) -> tuple[float, float, str]:
        return (self.rating, self.price, self.name.casefold())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Product):
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Product):
            return NotImplemented
        return self._key() < other._key()

    def __repr__(self) -> str:
        return (
            f"Product(name={self.name!r}, category={self.category!r}, "
            f"price={self.price}, rating={self.rating}, stock={self.stock})"
        )
