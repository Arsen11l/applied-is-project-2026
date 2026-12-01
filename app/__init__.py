from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Field, Session, SQLModel, col, select

from app.database.db import get_session
from app.database.models import Product

router = APIRouter(prefix="/items", tags=["items"])


class ItemCreate(SQLModel):
    name: str = Field(min_length=1, max_length=200)
    sku: str = Field(min_length=1, max_length=100)
    price: float = Field(ge=0)
    quantity: int = Field(ge=0)
    category_id: Optional[int] = None
    supplier_id: Optional[int] = None


class ItemUpdate(SQLModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    sku: Optional[str] = Field(default=None, min_length=1, max_length=100)
    price: Optional[float] = Field(default=None, ge=0)
    quantity: Optional[int] = Field(default=None, ge=0)
    category_id: Optional[int] = None
    supplier_id: Optional[int] = None


@router.get("", response_model=List[Product])
def get_items(
    search: Optional[str] = Query(default=None, description="Часть названия"),
    min_price: Optional[float] = Query(default=None, ge=0),
    max_price: Optional[float] = Query(default=None, ge=0),
    session: Session = Depends(get_session),
):
    statement = select(Product)
    if search:
        statement = statement.where(col(Product.name).ilike(f"%{search}%"))
    if min_price is not None:
        statement = statement.where(Product.price >= min_price)
    if max_price is not None:
        statement = statement.where(Product.price <= max_price)
    return session.exec(statement).all()


@router.get("/{item_id}", response_model=Product)
def get_item(item_id: int, session: Session = Depends(get_session)):
    db_item = session.get(Product, item_id)
    if not db_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Товар не найден")
    return db_item


@router.post("/", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate, session: Session = Depends(get_session)):
    item = Product.model_validate(payload)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.patch("/{item_id}", response_model=Product)
def update_item(item_id: int, payload: ItemUpdate, session: Session = Depends(get_session)):
    db_item = session.get(Product, item_id)
    if not db_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Товар не найден")
    update_data = payload.model_dump(exclude_unset=True)
    db_item.sqlmodel_update(update_data)
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


@router.delete("/{item_id}")
def delete_item(item_id: int, session: Session = Depends(get_session)):
    db_item = session.get(Product, item_id)
    if not db_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Товар не найден")
    session.delete(db_item)
    session.commit()
    return {"message": "Товар удалён"}