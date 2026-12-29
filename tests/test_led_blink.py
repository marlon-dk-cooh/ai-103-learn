import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from led_blink import server


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("LED_FAKE", "1")
    monkeypatch.setenv("LED_API_KEY", "secret")
    monkeypatch.setattr(server.time, "sleep", lambda s: None)
    return TestClient(server.app)


def test_requires_key(client):
    assert client.post("/blink", json={}).status_code == 401
    assert client.post("/blink", json={}, headers={"x-api-key": "bad"}).status_code == 401


def test_blinks(client):
    r = client.post("/blink", json={"times": 2}, headers={"x-api-key": "secret"})
    assert r.status_code == 200 and r.json()["blinks"] == 2


@pytest.mark.parametrize("body", [{"times": 11}, {"times": 0}, {"on_seconds": 5}])
def test_limits(client, body):
    assert client.post("/blink", json=body, headers={"x-api-key": "secret"}).status_code == 422


def test_spec_matches_foundry_requirements():
    spec = json.loads((Path(__file__).parent.parent / "led_blink" / "openapi.json").read_text())
    assert spec["paths"]["/blink"]["post"]["operationId"] == "blink_led"
    assert spec["components"]["securitySchemes"]["apiKeyHeader"]["name"] == "x-api-key"
    assert spec["security"] == [{"apiKeyHeader": []}]
