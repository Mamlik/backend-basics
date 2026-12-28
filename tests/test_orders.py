from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import delete, event, select

from app.db import SessionLocal, engine
from app.models import Order, User
from app.repositories import OrderRepository, UserRepository
from app.service import create_order


@pytest.fixture
def users():
    with SessionLocal.begin() as session:
        repo = UserRepository(session)
        customers = [
            repo.create(f"{uuid4()}@example.com", Decimal("100.00")) for _ in range(3)
        ]
    yield customers
    ids = [user.id for user in customers]
    with SessionLocal.begin() as session:
        session.execute(delete(Order).where(Order.user_id.in_(ids)))
        session.execute(delete(User).where(User.id.in_(ids)))


def test_create_order(users):
    user = users[0]
    with SessionLocal() as session:
        order = create_order(session, user.id, Decimal("25.00"))
    with SessionLocal() as session:
        saved = UserRepository(session).get_by_email(user.email)
        assert saved.balance == Decimal("75.00")
        assert len(saved.orders) == 1
        assert saved.orders[0].id == order.id
        assert saved.orders[0].amount == Decimal("25.00")
        assert saved.orders[0].status == "pending"
        assert saved.orders[0].user is saved


def test_failure_after_debit_rolls_back_order(users, monkeypatch):
    user = users[0]

    def fail(repo, order):
        repo.session.flush()
        balance = repo.session.scalar(select(User.balance).where(User.id == user.id))
        assert balance == Decimal("75.00")
        raise RuntimeError("Сбой перед добавлением заказа")

    monkeypatch.setattr(OrderRepository, "add", fail)
    with SessionLocal() as session, pytest.raises(RuntimeError, match="Сбой"):
        create_order(session, user.id, Decimal("25.00"))

    with SessionLocal() as session:
        saved = session.get(User, user.id)
        assert saved.balance == Decimal("100.00")
        assert saved.orders == []


def read_orders(batch):
    queries = []

    def record(conn, cursor, statement, params, context, many):
        queries.append(statement)

    with SessionLocal() as session:
        event.listen(engine, "before_cursor_execute", record)
        try:
            if batch:
                users = UserRepository(session).list_with_orders()
            else:
                users = session.scalars(select(User).order_by(User.id)).all()
            data = {u.id: sorted(o.amount for o in u.orders) for u in users}
        finally:
            event.remove(engine, "before_cursor_execute", record)
    return data, queries


def test_selectinload_removes_n_plus_one(users):
    for user in users:
        with SessionLocal() as session:
            create_order(session, user.id, Decimal("10.00"))

    lazy, first = read_orders(batch=False)
    eager, second = read_orders(batch=True)
    print(
        f"Пользователей: {len(lazy)}, lazy: {len(first)}, selectinload: {len(second)}"
    )
    assert lazy == eager
    assert len(first) == 1 + len(lazy)
    assert len(second) == 2
    assert " IN (" in second[1]
