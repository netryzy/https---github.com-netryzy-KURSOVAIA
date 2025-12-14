from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

import app.crud as crud
import app.schemas as schemas
import app.auth as auth
from app.database import get_db
from app.models import User as UserModel  # Импортируем для аннотаций

router = APIRouter(
    prefix="/restaurants",
    tags=["Рестораны"]  # Группировка в документации Swagger
)



@router.post("/", response_model=schemas.Restaurant, status_code=status.HTTP_201_CREATED,
             summary="Создание нового ресторана",
             description="Доступно только для администраторов")
async def create_restaurant(
        restaurant_data: schemas.RestaurantCreate,
        db: AsyncSession = Depends(get_db),
        current_user: UserModel = Depends(auth.get_current_admin_user)
):
    return await crud.create_restaurant(db, restaurant=restaurant_data, user_id=current_user.id)

@router.get("/", response_model=List[schemas.Restaurant],
            summary="Получение списка всех активных ресторанов",
            description ="Доступно для всех пользователей")
async def read_restaurants(
        skip: int = Query(0, ge=0, description="Количество записей для пропуска"),
        limit: int = Query(100, ge=1, le=200, description="Максимальное количество записей для возврата"),
        db: AsyncSession = Depends(get_db)
):
    # active_only=True по умолчанию в вашей crud-функции, что идеально для публичного API
    restaurants = await crud.get_restaurants(db, skip=skip, limit=limit)
    return restaurants


@router.get("/{restaurant_id}", response_model=schemas.Restaurant,
            summary="Получение информации о конкретном ресторане по ID",
            description="Доступно для всех пользователей")
async def read_restaurant(
        restaurant_id: int = Path(..., gt=0, description="ID ресторана"),
        db: AsyncSession = Depends(get_db)
):
    db_restaurant = await crud.get_restaurant(db, restaurant_id=restaurant_id)
    if db_restaurant is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
    return db_restaurant


@router.patch("/{restaurant_id}", response_model=schemas.Restaurant,
              summary="Обновление информации о ресторане",
              description="Позволяет частично обновлять данные (только переданные поля). Доступно только для администраторов")
async def update_restaurant(
        restaurant_update_data: schemas.RestaurantUpdate,
        restaurant_id: int = Path(..., gt=0, description="ID ресторана, которого нужно изменить"),
        db: AsyncSession = Depends(get_db),
        current_user: UserModel = Depends(auth.get_current_admin_user)
):
    updated_restaurant = await crud.update_restaurant(
        db, restaurant_id=restaurant_id, restaurant_update=restaurant_update_data
    )
    if updated_restaurant is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
    return updated_restaurant


@router.delete("/{restaurant_id}", status_code=status.HTTP_200_OK,
               summary="Удаление ресторана",
               description="Доступно только для администраторов")
async def delete_restaurant(
        restaurant_id: int = Path(..., gt=0, description="ID ресторана"),
        db: AsyncSession = Depends(get_db),
        current_user: UserModel = Depends(auth.get_current_admin_user)
):
    success = await crud.delete_restaurant(db, restaurant_id=restaurant_id)
    if not success:
        # Даже если crud возвращает False, правильнее кидать 404,
        # так как с точки зрения клиента ресурса для удаления не существует.
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
    # При успехе с кодом 204 тело ответа должно быть пустым
    return None


@router.post("/{restaurant_id}/dishes", response_model=schemas.Dish, status_code=status.HTTP_201_CREATED,
             summary="Создание нового блюда для конкретного ресторана",
             description="Доступно только для администраторов")
async def create_dish_for_restaurant(
        restaurant_id: int,
        dish_data: schemas.DishCreate,
        db: AsyncSession = Depends(get_db),
        current_user: UserModel = Depends(auth.get_current_admin_user)
):

    # Проверяем, существует ли сам ресторан
    db_restaurant = await crud.get_restaurant(db, restaurant_id=restaurant_id)
    if not db_restaurant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")

    return await crud.create_dish(db, dish=dish_data, restaurant_id=restaurant_id, user_id=current_user.id)


# ✅ НОВЫЙ ЭНДПОИНТ для получения блюд конкретного ресторана
@router.get("/{restaurant_id}/dishes", response_model=List[schemas.Dish],
            summary="Получение списка блюд для конкретного ресторана",
            description="Доступно для всех пользователей"
)
async def read_dishes_from_restaurant(
        restaurant_id: int,
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1),
        db: AsyncSession = Depends(get_db)
):
    dishes = await crud.get_dishes_by_restaurant(db, restaurant_id=restaurant_id, skip=skip, limit=limit)
    return dishes