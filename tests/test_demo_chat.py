import httpx
import pytest
from fastapi.testclient import TestClient

from kraken_head import main
from kraken_head.main import app

client = TestClient(app)


def say(text: str, role: str = "owner", **extra) -> dict:
    return client.post("/api/messages", json={"text": text, "role": role, **extra}).json()


def make_preview() -> dict:
    question = say("اعمل طلب لمحمد بـ ٣ كراسي", "sales_user")
    assert question["kind"] == "question"
    choice = {"request_id": question["request_id"], "option_id": "c1"}
    return say("محمد أحمد", "sales_user", choice=choice)["preview"]


def test_stock_question():
    assert "10" in say("فاضل كام كرسي في المخزن؟")["text"]


@pytest.mark.parametrize("text", ["بعنا كام الأسبوع اللي فات؟", "اعمل طلب بـ 3 كراسي"])
def test_stock_user_cannot_use_sales(text):
    answer = say(text, "stock_user")
    assert answer["kind"] == "text"
    assert answer["tool"] is None


def test_order_asks_then_previews():
    lines = dict(make_preview()["lines"])
    assert lines["العميل"] == "محمد أحمد"
    assert lines["الكمية"] == "3"


def test_confirming_twice_creates_one_order():
    path = f"/api/operations/{make_preview()['operation_id']}/confirm"
    assert client.post(path).json() == client.post(path).json()


def test_cancelled_order_cannot_be_confirmed():
    base = f"/api/operations/{make_preview()['operation_id']}"
    client.post(f"{base}/cancel")
    assert client.post(f"{base}/confirm").json()["tool"] is None


def test_shortage_is_shown_in_preview():
    question = say("اعمل طلب لمحمد بـ 12 كرسي")
    choice = {"request_id": question["request_id"], "option_id": "c2"}
    assert say("محمد سيد", choice=choice)["preview"]["warnings"]


def test_pieces_report_a_stopped_service(monkeypatch):
    def refuse(*args, **kwargs):
        raise httpx.ConnectError("stopped")

    monkeypatch.setattr(main.httpx, "get", refuse)
    pieces = client.get("/api/pieces").json()
    assert pieces["head"] is True
    assert pieces["tools"] is False
    assert pieces["odoo"] is False
