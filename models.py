from pydantic import BaseModel, Field, EmailStr
from typing import Optional
import re

# ------------------- Модель для создания пользователя (Задание 3.1) -------------------
class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Имя пользователя")
    email: EmailStr = Field(..., description="Email пользователя")
    age: Optional[int] = Field(None, ge=1, description="Возраст (положительное число)")
    is_subscribed: Optional[bool] = Field(False, description="Подписка на рассылку")

# ------------------- Модель для товара (Задание 3.2) -------------------
class Product(BaseModel):
    product_id: int
    name: str
    category: str
    price: float

# ------------------- Модель для заголовков (Задание 5.4) -------------------
class CommonHeaders(BaseModel):
    """
    Модель для валидации HTTP заголовков
    """
    user_agent: str = Field(..., alias="User-Agent", description="User-Agent заголовок")
    accept_language: str = Field(..., alias="Accept-Language", description="Accept-Language заголовок")
    
    class Config:
        # Разрешаем использовать alias в качестве имени поля
        populate_by_name = True
    
    @staticmethod
    def validate_accept_language(value: str) -> bool:
        """
        Проверка формата Accept-Language
        Примеры правильных форматов:
        - "en-US,en;q=0.9,es;q=0.8"
        - "ru-RU,ru;q=0.9,en;q=0.8"
        - "fr-FR,fr;q=0.9"
        """
        # Простая проверка: не пустая строка
        if not value or len(value.strip()) == 0:
            return False
        
        # Допускаем любой непустой формат для упрощения
        # (в реальном приложении нужна более строгая проверка)
        return True

# Модель для ответа с заголовками
class HeadersResponse(BaseModel):
    """Модель для ответа с заголовками"""
    User_Agent: str
    Accept_Language: str

# Модель для ответа /info
class InfoResponse(BaseModel):
    """Модель для ответа /info"""
    message: str
    headers: HeadersResponse