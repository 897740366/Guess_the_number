import pytest
from fastapi.testclient import TestClient

from game import store
from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_store():
    store.clear_games()
    yield
    store.clear_games()


def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_start_game():
    response = client.post("/api/game/start", json={})
    assert response.status_code == 200
    data = response.json()
    assert "game_id" in data
    assert data["min_value"] == 1
    assert data["max_value"] == 100
    assert data["max_attempts"] == 10
    assert data["attempts_remaining"] == 10
    assert data["status"] == "playing"


def test_start_game_custom_params():
    response = client.post(
        "/api/game/start",
        json={"min_value": 1, "max_value": 50, "max_attempts": 5},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["max_value"] == 50
    assert data["max_attempts"] == 5


def test_start_game_invalid_range():
    response = client.post(
        "/api/game/start",
        json={"min_value": 100, "max_value": 50},
    )
    assert response.status_code == 400


def test_get_game_state():
    start = client.post("/api/game/start", json={}).json()
    game_id = start["game_id"]

    response = client.get(f"/api/game/{game_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["game_id"] == game_id
    assert data["guesses"] == []
    assert "target" not in data


def test_get_game_not_found():
    response = client.get("/api/game/nonexistent-id")
    assert response.status_code == 404


def test_guess_flow_win(monkeypatch):
    from game import logic

    original_create = logic.create_game

    def fixed_create(**kwargs):
        game = original_create(**kwargs)
        game.target = 42
        return game

    monkeypatch.setattr(logic, "create_game", fixed_create)

    start = client.post("/api/game/start", json={}).json()
    game_id = start["game_id"]

    low = client.post(f"/api/game/{game_id}/guess", json={"value": 10})
    assert low.status_code == 200
    assert low.json()["status"] == "too_low"

    high = client.post(f"/api/game/{game_id}/guess", json={"value": 80})
    assert high.status_code == 200
    assert high.json()["status"] == "too_high"

    win = client.post(f"/api/game/{game_id}/guess", json={"value": 42})
    assert win.status_code == 200
    data = win.json()
    assert data["status"] == "win"
    assert data["game_status"] == "won"
    assert data["target"] == 42


def test_guess_lose(monkeypatch):
    from game import logic

    original_create = logic.create_game

    def fixed_create(**kwargs):
        game = original_create(**kwargs)
        game.target = 50
        game.max_attempts = 1
        game.attempts_remaining = 1
        return game

    monkeypatch.setattr(logic, "create_game", fixed_create)

    start = client.post("/api/game/start", json={}).json()
    game_id = start["game_id"]

    response = client.post(f"/api/game/{game_id}/guess", json={"value": 10})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "lose"
    assert data["game_status"] == "lost"
    assert data["target"] == 50


def test_guess_invalid_range():
    start = client.post("/api/game/start", json={}).json()
    game_id = start["game_id"]

    response = client.post(f"/api/game/{game_id}/guess", json={"value": 200})
    assert response.status_code == 400


def test_guess_after_win(monkeypatch):
    from game import logic

    original_create = logic.create_game

    def fixed_create(**kwargs):
        game = original_create(**kwargs)
        game.target = 7
        return game

    monkeypatch.setattr(logic, "create_game", fixed_create)

    start = client.post("/api/game/start", json={}).json()
    game_id = start["game_id"]

    client.post(f"/api/game/{game_id}/guess", json={"value": 7})
    response = client.post(f"/api/game/{game_id}/guess", json={"value": 8})
    assert response.status_code == 400
