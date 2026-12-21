from typing import Annotated

from fastapi import APIRouter, Query, Response, status

from ..config import get_settings
from ..dependencies import ServiceDep, SettingsDep
from ..schemas import Order, OrderCreate, OrderStatus, OrderUpdate


router = APIRouter(prefix="/orders", tags=["Заказы"])


@router.post(
    "", response_model=Order, status_code=status.HTTP_201_CREATED, summary="Создать заказ",
)
async def create_order(data: OrderCreate, service: ServiceDep):
    return service.create_order(data)


@router.get("", response_model=list[Order], summary="Список заказов")
async def list_orders(
    service: ServiceDep,
    config: SettingsDep,
    status: OrderStatus | None = None,
    limit: Annotated[int | None, Query(ge=1, le=get_settings().max_page_size)] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return service.list_orders(
        limit=config.default_page_size if limit is None else limit,
        offset=offset,
        status=status,
    )


@router.get("/{order_id}", response_model=Order, summary="Получить заказ")
async def get_order(order_id: int, service: ServiceDep):
    return service.get_order(order_id)


@router.patch("/{order_id}", response_model=Order, summary="Обновить заказ")
async def update_order(order_id: int, data: OrderUpdate, service: ServiceDep):
    return service.update_order(order_id, data)


@router.delete(
    "/{order_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Отменить заказ",
)
async def delete_order(order_id: int, service: ServiceDep):
    service.delete_order(order_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
