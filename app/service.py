from .exceptions import OrderAlreadyCompletedError, OrderNotFoundError
from .repository import OrderRepository
from .schemas import Order, OrderCreate, OrderStatus, OrderUpdate


class OrderService:
    def __init__(self, repository: OrderRepository):
        self._repository = repository

    def create_order(self, data: OrderCreate) -> Order:
        order = Order(id=self._repository.next_id(), **data.model_dump())
        return self._repository.add(order)

    def list_orders(
        self, limit: int, offset: int = 0, status: OrderStatus | None = None,
    ) -> list[Order]:
        orders = self._repository.get_all()
        if status is not None:
            orders = [order for order in orders if order.status == status]
        return orders[offset : offset + limit]

    def count_orders(self) -> int:
        return len(self._repository.get_all())

    def get_order(self, order_id: int) -> Order:
        order = self._repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(order_id)
        return order

    def update_order(self, order_id: int, data: OrderUpdate) -> Order:
        self._check_editable(order_id)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        order = self._repository.update(order_id, changes)
        if order is None:
            raise OrderNotFoundError(order_id)
        return order

    def delete_order(self, order_id: int) -> None:
        self._check_editable(order_id)
        self._repository.delete(order_id)

    def _check_editable(self, order_id: int) -> None:
        if self.get_order(order_id).status == OrderStatus.COMPLETED:
            raise OrderAlreadyCompletedError(order_id)
