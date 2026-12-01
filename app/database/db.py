from sqlmodel import Session, SQLModel, create_engine

# Импорт моделей нужен, чтобы create_all увидел все таблицы
from app.database.models import Category, Product, Supplier, Transaction  # noqa: F401

sqlite_url = "sqlite:///database.db"
engine = create_engine(sqlite_url, echo=True)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session