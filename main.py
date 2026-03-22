from fastapi import FastAPI, HTTPException, Query, Response, Request, Cookie, Header
from typing import Optional
from models import UserCreate, Product, CommonHeaders
from database import (
    users_db, find_user_by_email,
    products_db, find_product_by_id, search_products,
    users_auth_db, find_user_by_username, find_user_by_id
)
from auth import (
    create_signed_cookie_with_time, 
    verify_and_check_session, 
    extend_session,
    SESSION_LIFETIME,
    EXTEND_THRESHOLD
)
import time
from datetime import datetime

app = FastAPI(title="Контрольная работа №2")

# ------------------- Задание 3.1 -------------------
@app.post("/create_user", response_model=UserCreate)
async def create_user(user: UserCreate):
    """Создание нового пользователя"""
    if find_user_by_email(user.email):
        raise HTTPException(status_code=400, detail="Email уже существует")
    
    user_dict = user.model_dump()
    users_db.append(user_dict)
    return user_dict

# ------------------- Задание 3.2 -------------------
@app.get("/product/{product_id}", response_model=Product)
async def get_product(product_id: int):
    """Получение информации о товаре по ID"""
    product = find_product_by_id(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Товар не найден")
    return product

@app.get("/products/search")
async def search_products_endpoint(
    keyword: str = Query(..., description="Ключевое слово для поиска"),
    category: Optional[str] = Query(None, description="Категория для фильтрации"),
    limit: int = Query(10, ge=1, le=50, description="Максимальное количество товаров")
):
    """Поиск товаров"""
    results = search_products(keyword, category, limit)
    return results

# ------------------- Задание 5.3 (Сессии с продлением) -------------------
@app.post("/login")
async def login(
    response: Response,
    username: str = Query(..., description="Имя пользователя"),
    password: str = Query(..., description="Пароль")
):
    """Вход в систему - устанавливает cookie с временем последней активности"""
    user_id, user_data = find_user_by_username(username)
    
    if user_id is None or user_data["password"] != password:
        raise HTTPException(status_code=401, detail="Неверное имя пользователя или пароль")
    
    current_time = int(time.time())
    signed_cookie = create_signed_cookie_with_time(user_id, current_time)
    
    response.set_cookie(
        key="session_token",
        value=signed_cookie,
        httponly=True,
        max_age=SESSION_LIFETIME,
        secure=False
    )
    
    return {
        "message": f"Добро пожаловать, {user_data['username']}!",
        "user_id": user_id,
        "session_expires_in": f"{SESSION_LIFETIME} секунд (5 минут)",
        "login_time": current_time
    }

@app.get("/profile")
async def get_profile(
    response: Response,
    request: Request,
    session_token: Optional[str] = Cookie(None)
):
    """Защищенный маршрут с автоматическим продлением сессии"""
    if session_token is None:
        raise HTTPException(status_code=401, detail="Session expired: отсутствует cookie")
    
    result = verify_and_check_session(session_token)
    
    if result is None:
        raise HTTPException(status_code=401, detail="Session expired: сессия недействительна или истекла")
    
    user_id, needs_extend, last_activity = result
    
    _, user_data = find_user_by_id(user_id)
    
    if user_data is None:
        raise HTTPException(status_code=401, detail="Session expired: пользователь не найден")
    
    current_time = int(time.time())
    time_passed = current_time - last_activity
    
    extended = False
    if needs_extend:
        new_cookie = extend_session(session_token)
        if new_cookie:
            response.set_cookie(
                key="session_token",
                value=new_cookie,
                httponly=True,
                max_age=SESSION_LIFETIME,
                secure=False
            )
            extended = True
    
    return {
        "user_id": user_id,
        "username": user_data["username"],
        "name": user_data["name"],
        "message": f"Привет, {user_data['name']}!",
        "session_info": {
            "last_activity": last_activity,
            "current_time": current_time,
            "time_passed_seconds": time_passed,
            "extended": extended
        }
    }

@app.get("/session-info")
async def get_session_info(
    session_token: Optional[str] = Cookie(None)
):
    """Информация о текущей сессии"""
    if session_token is None:
        return {"message": "Нет активной сессии", "has_session": False}
    
    result = verify_and_check_session(session_token)
    
    if result is None:
        return {"message": "Сессия недействительна или истекла", "valid": False}
    
    user_id, needs_extend, last_activity = result
    current_time = int(time.time())
    time_passed = current_time - last_activity
    
    return {
        "valid": True,
        "user_id": user_id,
        "last_activity": last_activity,
        "current_time": current_time,
        "time_passed_seconds": time_passed,
        "time_remaining_seconds": max(0, SESSION_LIFETIME - time_passed),
        "needs_extend": needs_extend
    }

@app.post("/logout")
async def logout(
    response: Response,
    session_token: Optional[str] = Cookie(None)
):
    """Выход из системы - удаляет cookie"""
    response.delete_cookie("session_token")
    return {"message": "Вы вышли из системы"}

# ------------------- Задание 5.4 (Работа с заголовками) -------------------
@app.get("/headers")
async def get_headers(
    user_agent: str = Header(..., alias="User-Agent", description="User-Agent заголовок"),
    accept_language: str = Header(..., alias="Accept-Language", description="Accept-Language заголовок")
):
    """Получение заголовков User-Agent и Accept-Language"""
    if not CommonHeaders.validate_accept_language(accept_language):
        raise HTTPException(
            status_code=400, 
            detail="Неверный формат Accept-Language заголовка"
        )
    
    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language
    }

@app.get("/info")
async def get_info(
    response: Response,
    user_agent: str = Header(..., alias="User-Agent", description="User-Agent заголовок"),
    accept_language: str = Header(..., alias="Accept-Language", description="Accept-Language заголовок")
):
    """Получение информации с заголовками и X-Server-Time"""
    if not CommonHeaders.validate_accept_language(accept_language):
        raise HTTPException(
            status_code=400, 
            detail="Неверный формат Accept-Language заголовка"
        )
    
    current_time = datetime.now().isoformat()
    response.headers["X-Server-Time"] = current_time
    
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": user_agent,
            "Accept-Language": accept_language
        }
    }

# ------------------- Проверка работы -------------------
@app.get("/")
async def root():
    return {"message": "Сервер работает! Перейдите на /docs"}