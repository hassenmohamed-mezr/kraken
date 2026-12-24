import pytest
from fastapi.testclient import TestClient

from kraken_head.main import app as head
from kraken_tools.main import app as tools


@pytest.mark.parametrize(("app", "name"), [(head, "head"), (tools, "tools")])
def test_service_answers(app, name):
    assert TestClient(app).get("/health").json() == {"service": name, "status": "ok"}
