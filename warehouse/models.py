from datetime import date
from decimal import Decimal

from sqlalchemy import (
    String,
    Numeric,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from .extensions import db


class Product(db.Model):

    __tablename__ = "products"

    __table_args__ = (
        CheckConstraint(
            "price >= 0",
            name="check_product_price"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    brand: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    size: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    color: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    def __repr__(self):
        return (
            f"<Product {self.name} "
            f"| {self.brand} "
            f"| {self.size} "
            f"| {self.price}>"
        )