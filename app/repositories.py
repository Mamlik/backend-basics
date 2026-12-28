from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from .models import Order, User


class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(self, email: str, balance: Decimal) -> User:
        user = User(email=email, balance=balance)
        self.session.add(user)
        return user

    def get_by_email(self, email: str) -> User | None:
        return self.session.scalar(select(User).where(User.email == email))

    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id, with_for_update=True)

    def list_with_orders(self) -> list[User]:
        query = select(User).options(selectinload(User.orders)).order_by(User.id)
        return list(self.session.scalars(query))


class OrderRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, order: Order) -> None:
        self.session.add(order)
