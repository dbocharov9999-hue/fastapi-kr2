from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import time
import json

# Секретный ключ для подписи
SECRET_KEY = "my-super-secret-key-for-signing-cookies-2025"
SALT = "session-cookie-salt"

# Создаем сериализатор для подписи
serializer = URLSafeTimedSerializer(SECRET_KEY)

# Константы для времени сессии (в секундах)
SESSION_LIFETIME = 300  # 5 минут = 300 секунд
EXTEND_THRESHOLD = 180  # 3 минуты = 180 секунд (продлеваем если прошло >= 3 минут)

def create_signed_cookie_with_time(user_id: int, current_time: int = None) -> str:
    """
    Создает подписанный токен с временем последней активности
    Формат: {"user_id": 1, "last_activity": 1715000400}
    """
    if current_time is None:
        current_time = int(time.time())  # UNIX timestamp
    
    data = {
        "user_id": user_id,
        "last_activity": current_time
    }
    
    # Сериализуем и подписываем
    signed_value = serializer.dumps(data, salt=SALT)
    return signed_value

def verify_and_check_session(cookie_value: str):
    """
    Проверяет подпись и актуальность сессии
    Возвращает:
    - user_id: если сессия действительна и не требует продления
    - (user_id, needs_extend): если сессия действительна и требует продления
    - None: если сессия недействительна
    """
    try:
        # Проверяем подпись (max_age=None - проверяем только подпись, не время)
        data = serializer.loads(cookie_value, salt=SALT, max_age=None)
        
        user_id = data.get("user_id")
        last_activity = data.get("last_activity")
        
        if user_id is None or last_activity is None:
            return None
        
        current_time = int(time.time())
        time_passed = current_time - last_activity
        
        # Проверяем, не истекла ли сессия (больше 5 минут)
        if time_passed > SESSION_LIFETIME:
            return None  # Сессия истекла
        
        # Проверяем, нужно ли продлить сессию (прошло >= 3 минут)
        if time_passed >= EXTEND_THRESHOLD:
            # Нужно продлить - возвращаем user_id и флаг
            return (user_id, True, last_activity)
        else:
            # Не нужно продлевать
            return (user_id, False, last_activity)
            
    except (BadSignature, SignatureExpired):
        return None

def extend_session(cookie_value: str) -> str:
    """
    Продлевает сессию - создает новую с обновленным временем
    """
    try:
        data = serializer.loads(cookie_value, salt=SALT, max_age=None)
        user_id = data.get("user_id")
        
        if user_id is None:
            return None
        
        # Создаем новую сессию с текущим временем
        new_cookie = create_signed_cookie_with_time(user_id)
        return new_cookie
        
    except (BadSignature, SignatureExpired):
        return None