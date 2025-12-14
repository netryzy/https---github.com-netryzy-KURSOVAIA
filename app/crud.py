from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.orm import selectinload
from typing import List, Optional
import app.models as models
import app.schemas as schemas
from app.auth import get_password_hash
from sqlalchemy.orm import selectinload

async def get_user(db: AsyncSession, user_id: int) -> Optional[models.User]:
    result = await db.execute(
        select(models.User).where(models.User.id == user_id)
    )
    return result.scalar_one_or_none()

async def get_user_by_username(db: AsyncSession, username: str) -> Optional[models.User]:
    result = await db.execute(
        select(models.User).where(models.User.username == username)
    )
    return result.scalar_one_or_none()

async def get_users(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[models.User]:
    result = await db.execute(
        select(models.User).offset(skip).limit(limit)
    )
    return result.scalars().all()

async def create_user(db: AsyncSession, user: schemas.UserCreate) -> models.User:
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        hashed_password=hashed_password,
        full_name=user.full_name,
        is_admin=False
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def create_admin_user(db: AsyncSession) -> models.User:
    admin = await get_user_by_username(db, "admin")
    if not admin:
        hashed_password = get_password_hash("admin123")
        admin = models.User(
            username="admin",
            hashed_password=hashed_password,
            full_name="Administrator",
            is_admin=True
        )
        db.add(admin)
        await db.commit()
        await db.refresh(admin)
    return admin

# Restaurant CRUD operations - минимум 3 CRUD эндпоинта
async def get_restaurant(db: AsyncSession, restaurant_id: int) -> Optional[models.Restaurant]:
    result = await db.execute(
        select(models.Restaurant).where(models.Restaurant.id == restaurant_id)
    )
    return result.scalar_one_or_none()

async def get_restaurants(
    db: AsyncSession, 
    skip: int = 0, 
    limit: int = 100,
    active_only: bool = True
) -> List[models.Restaurant]:
    query = select(models.Restaurant)
    if active_only:
        query = query.where(models.Restaurant.is_active == True)
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    return result.scalars().all()

async def create_restaurant(
    db: AsyncSession, 
    restaurant: schemas.RestaurantCreate, 
    user_id: int
) -> models.Restaurant:
    db_restaurant = models.Restaurant(
        **restaurant.dict(),
        created_by=user_id
    )
    db.add(db_restaurant)
    await db.commit()
    await db.refresh(db_restaurant)
    return db_restaurant

async def update_restaurant(
    db: AsyncSession, 
    restaurant_id: int, 
    restaurant_update: schemas.RestaurantUpdate
) -> Optional[models.Restaurant]:
    db_restaurant = await get_restaurant(db, restaurant_id)
    if not db_restaurant:
        return None
    
    for field, value in restaurant_update.dict(exclude_unset=True).items():
        setattr(db_restaurant, field, value)
    
    await db.commit()
    await db.refresh(db_restaurant)
    return db_restaurant

async def delete_restaurant(db: AsyncSession, restaurant_id: int) -> bool:
    db_restaurant = await get_restaurant(db, restaurant_id)
    if not db_restaurant:
        return False
    
    await db.execute(
        delete(models.Restaurant).where(models.Restaurant.id == restaurant_id)
    )
    await db.commit()
    return True

# Dish CRUD operations
async def get_dish(db: AsyncSession, dish_id: int) -> Optional[models.Dish]:
    result = await db.execute(
        select(models.Dish).where(models.Dish.id == dish_id)
    )
    return result.scalar_one_or_none()

async def get_dishes_by_restaurant(
    db: AsyncSession, 
    restaurant_id: int, 
    skip: int = 0, 
    limit: int = 100
) -> List[models.Dish]:
    result = await db.execute(
        select(models.Dish)
        .where(
            models.Dish.restaurant_id == restaurant_id, 
            models.Dish.is_available == True
        )
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()

async def get_all_dishes(
    db: AsyncSession, 
    skip: int = 0, 
    limit: int = 100
) -> List[models.Dish]:
    result = await db.execute(
        select(models.Dish)
        .where(models.Dish.is_available == True)
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()

async def create_dish(
    db: AsyncSession,
    dish: schemas.DishCreate,
    restaurant_id: int,  # Добавляем параметр сюда
    user_id: int
) -> models.Dish:
    db_dish = models.Dish(
        **dish.dict(),
        restaurant_id=restaurant_id,  # Используем его здесь при создании модели
        created_by=user_id
    )
    db.add(db_dish)
    await db.commit()
    await db.refresh(db_dish)
    return db_dish

async def update_dish(
    db: AsyncSession, 
    dish_id: int, 
    dish_update: schemas.DishUpdate
) -> Optional[models.Dish]:
    db_dish = await get_dish(db, dish_id)
    if not db_dish:
        return None
    
    for field, value in dish_update.dict(exclude_unset=True).items():
        setattr(db_dish, field, value)
    
    await db.commit()
    await db.refresh(db_dish)
    return db_dish

async def delete_dish(db: AsyncSession, dish_id: int) -> bool:
    db_dish = await get_dish(db, dish_id)
    if not db_dish:
        return False
    
    await db.execute(
        delete(models.Dish).where(models.Dish.id == dish_id)
    )
    await db.commit()
    return True

# Cart CRUD operations
async def get_cart_items(db: AsyncSession, user_id: int) -> List[models.CartItem]:
    result = await db.execute(
        select(models.CartItem)
        .options(selectinload(models.CartItem.dish))
        .where(models.CartItem.user_id == user_id)
        .order_by(models.CartItem.added_at.desc())
    )
    return result.scalars().all()

async def get_cart_item(
    db: AsyncSession, 
    cart_item_id: int, 
    user_id: int
) -> Optional[models.CartItem]:
    result = await db.execute(
        select(models.CartItem)
        .where(
            models.CartItem.id == cart_item_id, 
            models.CartItem.user_id == user_id
        )
    )
    return result.scalar_one_or_none()





async def add_to_cart(
        db: AsyncSession,
        cart_item: schemas.CartItemCreate,
        user_id: int
) -> models.CartItem:
    # Проверяем, есть ли уже такое блюдо в корзине
    result = await db.execute(
        select(models.CartItem)
        .where(
            models.CartItem.user_id == user_id,
            models.CartItem.dish_id == cart_item.dish_id
        )
    )
    existing_item = result.scalar_one_or_none()

    item_to_return_id = None

    if existing_item:
        existing_item.quantity += cart_item.quantity
        await db.commit()
        await db.refresh(existing_item)
        item_to_return_id = existing_item.id
    else:
        db_cart_item = models.CartItem(
            **cart_item.dict(),
            user_id=user_id
        )
        db.add(db_cart_item)
        await db.commit()
        await db.refresh(db_cart_item)
        item_to_return_id = db_cart_item.id

    # После коммита делаем финальный SELECT, чтобы получить объект
    # с гарантированно загруженной связью 'dish'.
    final_result = await db.execute(
        select(models.CartItem)
        .options(selectinload(models.CartItem.dish))  # Жадно загружаем блюдо
        .where(models.CartItem.id == item_to_return_id)
    )

    return final_result.scalar_one()  # Возвращаем свежезагруженный объект


async def update_cart_item(
        db: AsyncSession,
        cart_item_id: int,
        cart_update: schemas.CartItemUpdate,
        user_id: int
) -> Optional[models.CartItem]:
    # Сначала получим объект, чтобы убедиться, что он существует и принадлежит пользователю
    result = await db.execute(
        select(models.CartItem).where(
            models.CartItem.id == cart_item_id,
            models.CartItem.user_id == user_id
        )
    )
    db_cart_item = result.scalar_one_or_none()

    if not db_cart_item:
        return None

    # Обновляем количество и сохраняем
    db_cart_item.quantity = cart_update.quantity
    await db.commit()


    # После коммита делаем финальный SELECT, чтобы получить обновленный объект
    # с гарантированно загруженной связью 'dish'.
    final_result = await db.execute(
        select(models.CartItem)
        .options(selectinload(models.CartItem.dish))  # <-- "Жадно" загружаем блюдо
        .where(models.CartItem.id == cart_item_id)
    )

    return final_result.scalar_one_or_none()
async def remove_from_cart(
    db: AsyncSession, 
    cart_item_id: int, 
    user_id: int
) -> bool:
    db_cart_item = await get_cart_item(db, cart_item_id, user_id)
    if not db_cart_item:
        return False
    
    await db.execute(
        delete(models.CartItem)
        .where(
            models.CartItem.id == cart_item_id, 
            models.CartItem.user_id == user_id
        )
    )
    await db.commit()
    return True

async def clear_cart(db: AsyncSession, user_id: int) -> bool:
    await db.execute(
        delete(models.CartItem).where(models.CartItem.user_id == user_id)
    )
    await db.commit()
    return True