from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.config import Settings, settings
from app.core.cors import setup_cors
from app.routes.interpret import router

ORIGIN = "http://localhost:5173"
PATH = "/v1/intent/interpret"


def make_client(monkeypatch, frontend_url=None):
    monkeypatch.delenv("FRONTEND_URL", raising=False)
    monkeypatch.delenv("ALLOWED_ORIGINS", raising=False)
    if frontend_url:
        monkeypatch.setenv("FRONTEND_URL", frontend_url)
    config = Settings(_env_file=None)
    monkeypatch.setattr(settings, "frontend_url", config.frontend_url)
    app = FastAPI()
    setup_cors(app)
    app.include_router(router)
    return TestClient(app)


def preflight(client, origin):
    return client.options(PATH, headers={
        "Origin": origin,
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "content-type,store",
    })


def test_local_quote_preflight_and_post_without_prompt(monkeypatch):
    client = make_client(monkeypatch)
    monkeypatch.setattr(settings, "intent_prompt_url", None)
    response = preflight(client, ORIGIN)
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == ORIGIN
    response = client.post(
        PATH,
        headers={"Origin": ORIGIN, "Store": "default"},
        json={"intent": {"text": "trail jacket", "signals": {}}, "attributes": []},
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == ORIGIN
    assert response.json()["filters"] == []


def test_explicit_origin_replaces_local_defaults(monkeypatch):
    origin = "https://shop.example.test"
    client = make_client(monkeypatch, origin)
    assert preflight(client, origin).status_code == 200
    response = preflight(client, ORIGIN)
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers
