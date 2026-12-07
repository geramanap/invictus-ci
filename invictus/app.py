"""Минимальное веб-приложение Invictus Training Lab (для проверки развёртывания)."""
import os

from flask import Flask, jsonify, request

from . import __version__
from .pricing import apply_promo, get_plan, loyalty_points
from .validators import validate_phone


def create_app():
    """Фабрика приложения."""
    app = Flask(__name__)

    @app.get("/health")
    def health():
        return jsonify(status="ok", version=__version__)

    @app.get("/api/plans")
    def plans():
        return jsonify([{"id": 1, "name": "1 месяц", "price": 20000},
                        {"id": 2, "name": "3 месяца", "price": 50000},
                        {"id": 3, "name": "12 месяцев", "price": 150000}])

    @app.get("/api/quote")
    def quote():
        plan = get_plan(request.args.get("plan_id", type=int))
        if plan is None:
            return jsonify(error="Абонемент не найден"), 404
        try:
            paid = apply_promo(plan[1], request.args.get("promo"))
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        return jsonify(plan=plan[0], paid=paid, points=loyalty_points(paid))

    @app.post("/api/check-phone")
    def check_phone():
        data = request.get_json(silent=True) or {}
        return jsonify(valid=validate_phone(data.get("phone")))

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.environ.get("PORT", "5500")))
