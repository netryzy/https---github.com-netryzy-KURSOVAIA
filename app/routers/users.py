from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

import app.crud as crud
import app.schemas as schemas
import app.auth as auth
from app.database import get_db
from app.models import User as UserModel  # Импортируем модель для аннотации типа

router = APIRouter(
    prefix="/users",
    tags=["Пользователи"]
)


@router.get("/me", response_model=schemas.User,
            summary="Получение информации о текущем авторизованном пользователе")
async def read_users_me(current_user: UserModel = Depends(auth.get_current_user)):
    return current_user


@router.get("/", response_model=List[schemas.User],
            summary="Получение списка всех пользователей",
            description="Доступно только для администраторов")
async def read_users(
        skip: int = 0,
        limit: int = 100,
        db: AsyncSession = Depends(get_db),
        current_user: UserModel = Depends(auth.get_current_admin_user)
):
    users = await crud.get_users(db, skip=skip, limit=limit)
    return users


@router.get("/{user_id}", response_model=schemas.User,
            summary="Получение информации о конкретном пользователе по ID",
            description="Доступно только для администраторов")
async def read_user(
        user_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: UserModel = Depends(auth.get_current_admin_user)
):
    db_user = await crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user