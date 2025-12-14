from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import uvicorn

import app.crud as crud
from app.database import init_db, AsyncSessionLocal  # Импортируем AsyncSessionLocal для lifespan
from app.routers import users, restaurants, dishes, cart, auth


# Контекстный менеджер для инициализации и очистки ресурсов приложения
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Startup: Initializing database...")
    await init_db()

    async with AsyncSessionLocal() as db:
        await crud.create_admin_user(db)

    print("Startup: Complete. Application is running.")
    yield
    print("Shutdown: Cleaning up resources.")


app = FastAPI(
    title="Food Delivery Aggregator API",
    description="API для агрегатора доставки еды с JWT аутентификацией",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Настройка CORS для разрешения запросов от фронтенда
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене лучше указать конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутеров из других файлов
app.include_router(users.router)
app.include_router(restaurants.router)
app.include_router(dishes.router)
app.include_router(cart.router)
app.include_router(auth.router)


# API-ориентированные эндпоинты и обработчики


# Обработчик ошибок валидации Pydantic. Он уже возвращал JSON, оставляем его.
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()}
    )


# Единый обработчик для всех HTTP-ошибок. Теперь он всегда возвращает JSON.
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Обрабатывает все HTTP исключения (404, 401, 403 и др.)
    и возвращает стандартизированный JSON ответ.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=getattr(exc, "headers", None)
    )


# Этот блок полезен для локального запуска и отладки
if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)