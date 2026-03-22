# ------------------- База данных пользователей -------------------
users_db = []

def find_user_by_email(email: str):
    for user in users_db:
        if user['email'] == email:
            return user
    return None

# ------------------- База данных товаров (Задание 3.2) -------------------
products_db = [
    {"product_id": 123, "name": "Smartphone", "category": "Electronics", "price": 599.99},
    {"product_id": 456, "name": "Phone Case", "category": "Accessories", "price": 19.99},
    {"product_id": 789, "name": "Iphone", "category": "Electronics", "price": 1299.99},
    {"product_id": 101, "name": "Headphones", "category": "Accessories", "price": 99.99},
    {"product_id": 202, "name": "Smartwatch", "category": "Electronics", "price": 299.99}
]

def find_product_by_id(product_id: int):
    """Поиск товара по ID"""
    for product in products_db:
        if product["product_id"] == product_id:
            return product
    return None

def search_products(keyword: str, category: str = None, limit: int = 10):
    """
    Поиск товаров по ключевому слову (в названии) и категории
    """
    results = []
    for product in products_db:
        if keyword.lower() in product["name"].lower():
            if category:
                if product["category"].lower() == category.lower():
                    results.append(product)
            else:
                results.append(product)
    
    return results[:limit]

# ------------------- База данных пользователей для аутентификации (Задание 5.2) -------------------
# Храним: user_id -> {username, password}
users_auth_db = {
    1: {"username": "user123", "password": "password123", "name": "Иван Петров"},
    2: {"username": "alice", "password": "alice123", "name": "Алиса Иванова"},
    3: {"username": "bob", "password": "bob123", "name": "Боб Смирнов"}
}

def find_user_by_username(username: str):
    """Поиск пользователя по имени"""
    for user_id, user_data in users_auth_db.items():
        if user_data["username"] == username:
            return user_id, user_data
    return None, None

def find_user_by_id(user_id: int):
    """Поиск пользователя по ID"""
    if user_id in users_auth_db:
        return user_id, users_auth_db[user_id]
    return None, None