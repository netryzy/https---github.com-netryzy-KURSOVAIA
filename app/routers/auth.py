from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

import app.crud as crud
import app.schemas as schemas
import app.auth as auth
from app.database import get_db

router = APIRouter(
    prefix="/auth",  # Префикс для всех эндпоинтов в этом файле
    tags=["Аутентификация"]  # Группировка в документации Swagger
)


@router.post("/register", response_model=schemas.User, status_code=status.HTTP_201_CREATED,
             summary="Регистрация нового пользователя",
             description="Создает нового пользователя в базе данных")
async def register_user(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):

    db_user = await crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )

    created_user = await crud.create_user(db, user)
    return created_user


@router.post("/login", response_model=schemas.Token,
             summary="Аутентификация пользователя и выдача JWT токена",
             description="Принимает `username` и `password` в JSON")
async def login_for_access_token(
        data: schemas.UserLogin,
        db: AsyncSession = Depends(get_db)
):

    user = await crud.get_user_by_username(db, username=data.username)

    if not user or not auth.verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}