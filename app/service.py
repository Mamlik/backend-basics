from decimal import Decimal

from sqlalchemy.orm import Session

from .models import Order
from .repositories import OrderRepository, UserRepository


def create_order(session: Session, user_id: int, amount: Decimal) -> Order:
    with session.begin():
        if amount <= 0:
            raise ValueError("Сумма заказа должна быть положительной")
        user = UserRepository(session).get_by_id(user_id)
        if user is None:
            raise LookupError("Пользователь не найден")
        if user.balance < amount:
            raise ValueError("Недостаточно средств")

        user.balance -= amount
        order = Order(user_id=user_id, amount=amount, status="pending")
        OrderRepository(session).add(order)
    return order
