from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

import app.crud as crud
import app.schemas as schemas
import app.auth as auth
from app.database import get_db
from app.models import User as UserModel

router = APIRouter(
    prefix="/dishes",
    tags=["Блюда"]
)

@router.get("/", response_model=List[schemas.Dish],
            summary="Получение списка всех блюд из всех ресторанов",
            description="Доступно для всех пользователей")
async def read_all_dishes(
    skip: int = Query(0, ge=0, description="Пропустить N блюд"),
    limit: int = Query(100, ge=1, description="Вернуть до N блюд"),
    db: AsyncSession = Depends(get_db)
):
    dishes = await crud.get_all_dishes(db, skip=skip, limit=limit)
    return dishes


@router.get("/{dish_id}", response_model=schemas.Dish,
            summary="Получение информации о конкретном блюде по его ID",
            description="Доступно для всех пользователей")

async def read_dish(
    dish_id: int = Path(..., gt=0, description="ID блюда"),
    db: AsyncSession = Depends(get_db)
):
    db_dish = await crud.get_dish(db, dish_id=dish_id)
    if db_dish is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dish not found")
    return db_dish


@router.put("/{dish_id}", response_model=schemas.Dish,
            summary="Обновление информации о блюде",
            description="Доступно только для администраторов")
async def update_dish(
    dish_update_data: schemas.DishUpdate,
    dish_id: int = Path(..., gt=0, description="ID блюда, которое нужно изменить"),
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(auth.get_current_admin_user)
):
    updated_dish = await crud.update_dish(db, dish_id=dish_id, dish_update=dish_update_data)
    if updated_dish is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dish not found")
    return updated_dish


@router.delete("/{dish_id}", status_code=status.HTTP_200_OK,
               summary="Удаление блюда по его ID",
               description="Доступно только для администраторов")
async def delete_dish(
    dish_id: int = Path(..., gt=0),
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(auth.get_current_admin_user)
):
    success = await crud.delete_dish(db, dish_id=dish_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dish not found")
    return None