import pytest

from invictus.pricing import apply_promo, get_plan, loyalty_points


def test_get_plan_known():
    assert get_plan(1) == ("1 месяц", 20000)


def test_get_plan_unknown():
    assert get_plan(99) is None


def test_promo_none_keeps_price():
    assert apply_promo(20000) == 20000


def test_promo_welcome10_gives_ten_percent():
    assert apply_promo(20000, "WELCOME10") == 18000


def test_promo_unknown_raises():
    with pytest.raises(ValueError):
        apply_promo(20000, "FAKE")


def test_loyalty_points_one_per_100():
    assert loyalty_points(20000) == 200


def test_loyalty_points_after_promo():
    assert loyalty_points(apply_promo(20000, "WELCOME10")) == 180


def test_loyalty_points_negative_raises():
    with pytest.raises(ValueError):
        loyalty_points(-1)
