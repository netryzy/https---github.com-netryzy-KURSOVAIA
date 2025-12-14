from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime

# Pydantic-схемы для валидации данных
# Валидация типов данных и обязательных полей

# User schemas
class UserBase(BaseModel):
    username: str
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str
class UserCreate(UserBase):
    password: str


class User(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime

    class Config:
        orm_mode = True


# Схемы для Токенов
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None

# Restaurant schemas 
class RestaurantBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    address: Optional[str] = Field(None, max_length=200)
    phone: Optional[str] = Field(None, max_length=20)

class RestaurantCreate(RestaurantBase):
    pass

class RestaurantUpdate(RestaurantBase):
    pass

class Restaurant(RestaurantBase):
    id: int
    rating: float
    is_active: bool
    created_at: datetime
    
    class Config:
        orm_mode = True


class DishBase(BaseModel):
    name: str = Field(..., min_length=2, description="Название блюда")
    description: Optional[str] = None
    price: float = Field(..., gt=0, description="Цена должна быть больше нуля")
    category: Optional[str] = None
    is_available: bool = True


class DishCreate(DishBase):
    pass


class DishUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2)
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    category: Optional[str] = None
    is_available: Optional[bool] = None


class Dish(DishBase):
    id: int
    restaurant_id: int  # Показываем, к какому ресторану относится блюдо

    class Config:
        orm_mode = True


# --- Схемы для Корзины (Cart) ---

class CartItemBase(BaseModel):
    dish_id: int
    quantity: int = Field(..., gt=0, description="Количество должно быть больше нуля")


class CartItemCreate(CartItemBase):
    pass


class CartItemUpdate(BaseModel):
    quantity: int = Field(..., gt=0, description="Количество должно быть больше нуля")


class CartItem(CartItemBase):
    id: int
    dish: Dish

    class Config:
        orm_mode = True


# Виртуальная схема для удобного ответа API
class Cart(BaseModel):
    items: List[CartItem]
    total_items: int
    total_price: float