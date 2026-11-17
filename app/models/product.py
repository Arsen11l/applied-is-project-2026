from typing import Optional

from sqlmodel import Field, SQLModel


class ProductBase(SQLModel):
    name: str
    sku: str
    quantity: int = 0
    unit: str = "шт"


class Product(ProductBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class ProductCreate(ProductBase):
    pass
