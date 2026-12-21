from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field


class DrinkSize(str, Enum):
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"


class OrderStatus(str, Enum):
    PENDING = "pending"
    READY = "ready"
    COMPLETED = "completed"


Drink = Annotated[str, Field(min_length=1, description="Название напитка из меню", examples=["Латте"])]
Size = Annotated[DrinkSize, Field(description="Размер напитка", examples=["medium"])]
Quantity = Annotated[int, Field(gt=0, description="Количество порций", examples=[2])]
CustomerName = Annotated[str | None, Field(description="Имя клиента", examples=["Ирина"])]
Status = Annotated[OrderStatus, Field(description="Статус заказа", examples=["ready"])]


class OrderCreate(BaseModel):
    drink: Drink
    size: Size
    quantity: Quantity
    customer_name: CustomerName = None


class OrderUpdate(BaseModel):
    drink: Drink | None = None
    size: Size | None = None
    quantity: Quantity | None = None
    customer_name: CustomerName = None
    status: Status | None = None


class Order(OrderCreate):
    id: int
    status: Status = OrderStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.now)
