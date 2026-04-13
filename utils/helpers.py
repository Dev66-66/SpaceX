def is_valid_iso8601(value: str) -> bool:
    if not isinstance(value, str):
        return False
    try:
        from datetime import datetime
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def is_valid_url(value) -> bool:
    if value is None:
        return True
    return isinstance(value, str) and value.startswith(("http://", "https://"))


def assert_fields_present(obj: dict, fields: list):
    missing = [f for f in fields if f not in obj]
    assert not missing, f"Отсутствуют поля: {missing}"


def get_nested(obj: dict, *keys):
    for key in keys:
        if isinstance(obj, dict):
            obj = obj.get(key)
        else:
            return None
    return obj
