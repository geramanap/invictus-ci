"""Абонементы, промокоды и баллы лояльности."""

PLANS = {1: ("1 месяц", 20000), 2: ("3 месяца", 50000), 3: ("12 месяцев", 150000)}
PROMOS = {"WELCOME10": 10}


def get_plan(plan_id):
    """Вернуть (название, цена) абонемента или None."""
    return PLANS.get(plan_id)


def apply_promo(price, code=None):
    """Цена с учётом промокода; неизвестный промокод вызывает ValueError."""
    if code is None:
        return price
    percent = PROMOS.get(code)
    if percent is None:
        raise ValueError("Промокод недействителен")
    return int(price * (100 - percent) / 100)


def loyalty_points(paid):
    """1 балл за каждые 100 ₸ фактической оплаты."""
    if paid < 0:
        raise ValueError("Сумма не может быть отрицательной")
    return paid // 100
