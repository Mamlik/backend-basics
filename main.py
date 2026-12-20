from datetime import datetime
from enum import Enum
from itertools import count
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    app_name: str
    default_page_size: int = Field(gt=0)
    max_page_size: int = Field(gt=0)


settings = Settings()


def get_settings() -> Settings:
    return settings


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


app = FastAPI(
    title=settings.app_name,
    description="Сервис для приёма и учёта заказов кофейни.",
    version="1.0.0",
)

orders: dict[int, Order] = {}
order_ids = count(1)
AppSettings = Annotated[Settings, Depends(get_settings)]


@app.get("/", tags=["Сервис"], summary="Приветствие")
async def home(config: AppSettings):
    return {"message": f"Добро пожаловать в сервис «{config.app_name}»!"}


@app.get("/info", tags=["Сервис"], summary="Информация о сервисе")
async def info(config: AppSettings):
    return {"name": config.app_name, "order_count": len(orders)}


@app.post(
    "/orders", response_model=Order, status_code=status.HTTP_201_CREATED,
    tags=["Заказы"], summary="Создать заказ",
)
async def create_order(data: OrderCreate):
    order = Order(id=next(order_ids), **data.model_dump())
    orders[order.id] = order
    return order


@app.get("/orders", response_model=list[Order], tags=["Заказы"], summary="Список заказов")
async def list_orders(
    config: AppSettings,
    status: OrderStatus | None = None,
    limit: Annotated[int | None, Query(ge=1, le=settings.max_page_size)] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    if limit is None:
        limit = config.default_page_size
    matching = [order for order in orders.values() if status is None or order.status == status]
    return matching[offset : offset + limit]


def find_order(order_id: int) -> Order:
    order = orders.get(order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Заказ не найден")
    return order


@app.get("/orders/{order_id}", response_model=Order, tags=["Заказы"], summary="Получить заказ")
async def get_order(order_id: int):
    return find_order(order_id)


@app.patch("/orders/{order_id}", response_model=Order, tags=["Заказы"], summary="Обновить заказ")
async def update_order(order_id: int, data: OrderUpdate):
    order = find_order(order_id)
    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    order = order.model_copy(update=changes)
    orders[order_id] = order
    return order


@app.delete(
    "/orders/{order_id}", status_code=status.HTTP_204_NO_CONTENT,
    tags=["Заказы"], summary="Отменить заказ",
)
async def delete_order(order_id: int):
    find_order(order_id)
    del orders[order_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
