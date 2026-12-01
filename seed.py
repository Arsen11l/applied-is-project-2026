from datetime import datetime, timezone

from sqlmodel import Session, select

from app.database.db import engine, init_db
from app.database.models import Category, Product, Supplier, Transaction


def run_seed() -> None:
    init_db()

    with Session(engine) as session:
        existing_categories = session.exec(select(Category)).all()
        if existing_categories:
            return

        electronics = Category(name="Электроника", description="Комплектующие и гаджеты")
        tools = Category(name="Инструменты", description="Ручной и электроинструмент")
        packaging = Category(name="Упаковка", description="Коробки, плёнка, расходники")

        session.add_all([electronics, tools, packaging])
        session.commit()
        session.refresh(electronics)
        session.refresh(tools)
        session.refresh(packaging)

        sup_a = Supplier(name="ТехноПоставка", phone="+77010001122", email="sales@techno.kz")
        sup_b = Supplier(name="ПромСнаб", phone="+77020003344", email="info@promsnab.kz")
        sup_c = Supplier(name="УпакСервис", phone="+77050005566", email="order@upak.kz")

        session.add_all([sup_a, sup_b, sup_c])
        session.commit()
        session.refresh(sup_a)
        session.refresh(sup_b)
        session.refresh(sup_c)

        p1 = Product(
            name="Сканер штрихкода",
            sku="SKU-101",
            price=25000.0,
            quantity=15,
            category_id=electronics.id,
            supplier_id=sup_a.id,
        )
        p2 = Product(
            name="Принтер этикеток",
            sku="SKU-102",
            price=48000.0,
            quantity=8,
            category_id=electronics.id,
            supplier_id=sup_a.id,
        )
        p3 = Product(
            name="Стрейч-плёнка",
            sku="SKU-201",
            price=3200.0,
            quantity=50,
            category_id=packaging.id,
            supplier_id=sup_c.id,
        )
        p4 = Product(
            name="Набор отвёрток",
            sku="SKU-301",
            price=6500.0,
            quantity=20,
            category_id=tools.id,
            supplier_id=sup_b.id,
        )

        session.add_all([p1, p2, p3, p4])
        session.commit()
        session.refresh(p1)
        session.refresh(p2)
        session.refresh(p3)
        session.refresh(p4)

        now = datetime.now(timezone.utc)
        t1 = Transaction(product_id=p1.id, type="приход", amount=15, created_at=now)
        t2 = Transaction(product_id=p2.id, type="приход", amount=8, created_at=now)
        t3 = Transaction(product_id=p3.id, type="расход", amount=10, created_at=now)
        t4 = Transaction(product_id=p4.id, type="приход", amount=20, created_at=now)

        session.add_all([t1, t2, t3, t4])
        session.commit()


if __name__ == "__main__":
    run_seed()
    