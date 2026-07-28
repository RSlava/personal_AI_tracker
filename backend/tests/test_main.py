"""Smoke and health tests for the application.

Tests cover:
- Health check endpoint
- App bootstrap (router registration, CORS)
- Root endpoint behavior
- Middleware configuration
"""

import pytest

pytestmark = pytest.mark.asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app


async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_health_method_not_allowed(client):
    """POST to /health should return 405."""
    response = await client.post("/health")
    assert response.status_code == 405


async def test_cors_headers(client):
    """CORS middleware should add Access-Control headers."""
    response = await client.options(
        "/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    # CORS headers for preflight
    assert "access-control-allow-origin" in response.headers


async def test_app_title():
    assert app.title == "Kanban Board API"
    assert app.version == "0.1.0"


async def test_api_routes_registered(client):
    """Verify all expected routes are registered by making HTTP requests."""
    expected = [
        ("GET", "/api/v1/boards", {}, 200),
        ("GET", "/api/v1/boards/99999", {}, 404),
        ("GET", "/api/v1/boards/99999/columns", {}, 404),
        ("PATCH", "/api/v1/boards/99999/columns/99999", {"title": "x"}, 404),
        ("DELETE", "/api/v1/boards/99999/columns/99999", {}, 404),
        ("GET", "/api/v1/boards/99999/columns/99999/cards", {}, 404),
        (
            "POST",
            "/api/v1/boards/99999/ai/suggest",
            {
                "prompt": "hello",
                "api_key": "test",
                "api_base": "http://test",
                "model": "test",
            },
            404,
        ),
        ("DELETE", "/api/v1/boards/99999/columns/99999/cards/99999", {}, 404),
        ("GET", "/health", {}, 200),
    ]
    for method, path, body, expected_status in expected:
        resp = await client.request(method, path, json=body)
        assert resp.status_code == expected_status, (
            f"{method} {path} returned {resp.status_code}, expected {expected_status}"
        )


async def test_404_for_unknown_route(client):
    response = await client.get("/nonexistent")
    assert response.status_code == 404


async def test_api_404_for_unknown_api_route(client):
    response = await client.get("/api/v1/nonexistent")
    assert response.status_code == 404
