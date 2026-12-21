from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from .config import get_settings
from .dependencies import ServiceDep, SettingsDep
from .exceptions import OrderAlreadyCompletedError, OrderNotFoundError
from .routers import orders


app = FastAPI(
    title=get_settings().app_name,
    description="Сервис для приёма и учёта заказов кофейни.",
    version="1.0.0",
)
app.include_router(orders.router)


@app.exception_handler(OrderNotFoundError)
async def order_not_found(request: Request, error: OrderNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(error)})


@app.exception_handler(OrderAlreadyCompletedError)
async def order_already_completed(
    request: Request, error: OrderAlreadyCompletedError,
) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": str(error)})


@app.get("/", tags=["Сервис"], summary="Приветствие")
async def home(config: SettingsDep):
    return {"message": f"Добро пожаловать в сервис «{config.app_name}»!"}


@app.get("/info", tags=["Сервис"], summary="Информация о сервисе")
async def info(config: SettingsDep, service: ServiceDep):
    return {"name": config.app_name, "order_count": service.count_orders()}
