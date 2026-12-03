import time
import uuid
import random


def generate_unique_username() -> str:
    """Генерирует уникальное имя пользователя"""
    return f"student_{int(time.time() * 1000)}"

 
def generate_password() -> str:
    """Генерирует пароль"""
    return f"$trongPassword{int(time.time() * 1000)}!"


def generate_item_name() -> str:
    """Генерирует уникальное название объявления"""
    return f"Test Item {uuid.uuid4().hex[:8]}"


def extract_uuid_from_status(status: str) -> str:
    """Извлекает UUID из строки статуса"""
    import re
    match = re.search(
        r'[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}',
        status,
        re.IGNORECASE
    )
    return match.group(0) if match else None

def generate_number() -> int:
    """Генерирует число от 1 до 2 000 000 000"""
    return random.randint(1, 2000000000)

def validate_uuid(uuid_string: str) -> bool:
    """Проверяет валидность UUID"""
    import re
    uuid_pattern = re.compile(
        r'^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$',
        re.IGNORECASE
    )
    return bool(uuid_pattern.match(uuid_string))