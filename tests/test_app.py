import pytest

from invictus.app import create_app


@pytest.fixture
def client():
    return create_app().test_client()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.get_json()["status"] == "ok"


def test_plans(client):
    assert len(client.get("/api/plans").get_json()) == 3


def test_quote_with_promo(client):
    r = client.get("/api/quote?plan_id=1&promo=WELCOME10").get_json()
    assert r["paid"] == 18000 and r["points"] == 180


def test_quote_unknown_plan(client):
    assert client.get("/api/quote?plan_id=99").status_code == 404


def test_quote_bad_promo(client):
    assert client.get("/api/quote?plan_id=1&promo=FAKE").status_code == 400


def test_check_phone(client):
    assert client.post("/api/check-phone", json={"phone": "+77011234567"}).get_json()["valid"] is True
    assert client.post("/api/check-phone", json={"phone": "abc"}).get_json()["valid"] is False
