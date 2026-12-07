import pytest

from invictus.validators import validate_name, validate_phone


@pytest.mark.parametrize("phone", ["+77011234567", "+77020000002"])
def test_phone_valid(phone):
    assert validate_phone(phone)


@pytest.mark.parametrize("phone", ["abcdefghijkl", "87011234567", "+7701123456", "", None, 77011234567])
def test_phone_invalid(phone):
    assert not validate_phone(phone)


def test_name_valid():
    assert validate_name("Айгерим")


@pytest.mark.parametrize("name", ["А", "  ", "x" * 61, None, 5])
def test_name_invalid(name):
    assert not validate_name(name)
