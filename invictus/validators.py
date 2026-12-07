"""Проверка вводимых данных (телефон, имя)."""
import re

PHONE_RE = re.compile(r"\+7\d{10}")


def validate_phone(phone):
    """Телефон должен быть в формате +7XXXXXXXXXX."""
    return isinstance(phone, str) and PHONE_RE.fullmatch(phone) is not None


def validate_name(name):
    """Имя: строка от 2 до 60 символов без пробелов по краям."""
    if not isinstance(name, str):
        return False
    return 2 <= len(name.strip()) <= 60
