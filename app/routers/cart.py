from fastapi import APIRouter, Depends, HTTPException, status, Path
from sqlalchemy.ext.asyncio import AsyncSession

import app.crud as crud
import app.schemas as schemas
import app.auth as auth
from app.database import get_db
from app.models import User as UserModel

router = APIRouter(
    prefix="/cart",
    tags=["Корзина"]
)


@router.get("/", response_model=schemas.Cart,
            summary="Получение содержимого корзины",
            description="Возвращает список товаров, общее количество и общую стоимость")
async def read_user_cart(
        db: AsyncSession = Depends(get_db),
        current_user: UserModel = Depends(auth.get_current_user)
):
    cart_items = await crud.get_cart_items(db, user_id=current_user.id)

    total_price = sum(item.dish.price * item.quantity for item in cart_items)
    total_items = sum(item.quantity for item in cart_items)

    return {
        "items": cart_items,
        "total_items": total_items,
        "total_price": total_price
    }


@router.post("/items", response_model=schemas.CartItem,
             summary="Добавление нового товара в корзину или увеличение количества существующего")
async def add_item_to_cart(
        item_data: schemas.CartItemCreate,
        db: AsyncSession = Depends(get_db),
        current_user: UserModel = Depends(auth.get_current_user)
):
    dish = await crud.get_dish(db, item_data.dish_id)
    if not dish:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dish not found")

    if not dish.is_available:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Dish is not available")

    return await crud.add_to_cart(db, cart_item=item_data, user_id=current_user.id)


@router.put("/items/{cart_item_id}", response_model=schemas.CartItem,
            summary="Обновление количества товара в корзине")
async def update_cart_item_quantity(
        item_update_data: schemas.CartItemUpdate,
        cart_item_id: int = Path(..., gt=0, description="ID элемента корзины"),
        db: AsyncSession = Depends(get_db),
        current_user: UserModel = Depends(auth.get_current_user)
):
    updated_item = await crud.update_cart_item(
        db, cart_item_id=cart_item_id, cart_update=item_update_data, user_id=current_user.id
    )
    if updated_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found in your cart")
    return updated_item


@router.delete("/items/{cart_item_id}", status_code=status.HTTP_200_OK,
               summary="Удаление одного товара из корзины")
async def remove_item_from_cart(
        cart_item_id: int = Path(..., gt=0, description="ID элемента корзины для удаления"),
        db: AsyncSession = Depends(get_db),
        current_user: UserModel = Depends(auth.get_current_user)
):
    success = await crud.remove_from_cart(db, cart_item_id=cart_item_id, user_id=current_user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found in your cart")
    return None


@router.delete("/", status_code=status.HTTP_200_OK,
               summary="Полная очистка корзины текущего пользователя")
async def clear_user_cart(
        db: AsyncSession = Depends(get_db),
        current_user: UserModel = Depends(auth.get_current_user)
):
    await crud.clear_cart(db, user_id=current_user.id)
    return None