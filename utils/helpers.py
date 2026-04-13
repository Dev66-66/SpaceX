"""Вспомогательные функции для тестов SpaceX API."""

def is_valid_iso8601(value: str) -> bool:
    """Проверяет, является ли строка датой в формате ISO 8601."""
    if not isinstance(value, str):
        return False
    try:
        from datetime import datetime
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def is_valid_url(value) -> bool:
    """Проверяет, является ли значение корректным URL или None."""
    if value is None:
        return True
    return isinstance(value, str) and value.startswith(("http://", "https://"))


def assert_fields_present(obj: dict, fields: list):
    """Проверяет наличие всех заданных полей в словаре."""
    missing = [f for f in fields if f not in obj]
    assert not missing, f"Отсутствуют поля: {missing}"


def get_nested(obj: dict, *keys):
    """Безопасно извлекает вложенное значение."""
    for key in keys:
        if isinstance(obj, dict):
            obj = obj.get(key)
        else:
            return None
    return obj
