from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Field, Session, SQLModel, select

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


@router.get("/", response_model=List[Product])
def get_items(session: Session = Depends(get_session)):
    items = session.exec(select(Product)).all()
    return items


@router.get("/{item_id}", response_model=Product)
def get_item(item_id: int, session: Session = Depends(get_session)):
    item = session.get(Product, item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар не найден",
        )
    return item


@router.post("/", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate, session: Session = Depends(get_session)):
    item = Product.model_validate(payload)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item