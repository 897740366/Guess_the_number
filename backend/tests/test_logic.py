import pytest

from game.logic import GameSession, create_game, make_guess
from schemas import GameStatus, GuessStatus


def test_create_game_target_in_range():
    for _ in range(20):
        game = create_game(min_value=1, max_value=100, max_attempts=10)
        assert 1 <= game.target <= 100
        assert game.attempts_remaining == 10
        assert game.status == GameStatus.PLAYING
        assert game.guesses == []


def test_create_game_invalid_range():
    with pytest.raises(ValueError, match="min_value must be less than max_value"):
        create_game(min_value=100, max_value=50)


def test_guess_too_low():
    game = GameSession(
        game_id="test",
        target=50,
        min_value=1,
        max_value=100,
        max_attempts=10,
        attempts_remaining=10,
    )
    status, message, target = make_guess(game, 10)
    assert status == GuessStatus.TOO_LOW
    assert target is None
    assert game.attempts_remaining == 9
    assert game.status == GameStatus.PLAYING
    assert "太小" in message


def test_guess_too_high():
    game = GameSession(
        game_id="test",
        target=50,
        min_value=1,
        max_value=100,
        max_attempts=10,
        attempts_remaining=10,
    )
    status, message, target = make_guess(game, 90)
    assert status == GuessStatus.TOO_HIGH
    assert target is None
    assert game.attempts_remaining == 9
    assert "太大" in message


def test_guess_win():
    game = GameSession(
        game_id="test",
        target=42,
        min_value=1,
        max_value=100,
        max_attempts=10,
        attempts_remaining=10,
    )
    status, message, target = make_guess(game, 42)
    assert status == GuessStatus.WIN
    assert target == 42
    assert game.status == GameStatus.WON
    assert "恭喜" in message


def test_guess_lose_on_last_attempt():
    game = GameSession(
        game_id="test",
        target=50,
        min_value=1,
        max_value=100,
        max_attempts=1,
        attempts_remaining=1,
    )
    status, message, target = make_guess(game, 10)
    assert status == GuessStatus.LOSE
    assert target == 50
    assert game.status == GameStatus.LOST
    assert game.attempts_remaining == 0


def test_guess_out_of_range():
    game = GameSession(
        game_id="test",
        target=50,
        min_value=1,
        max_value=100,
        max_attempts=10,
        attempts_remaining=10,
    )
    with pytest.raises(ValueError, match="Guess must be between"):
        make_guess(game, 101)


def test_guess_after_game_finished():
    game = GameSession(
        game_id="test",
        target=50,
        min_value=1,
        max_value=100,
        max_attempts=10,
        attempts_remaining=10,
        status=GameStatus.WON,
    )
    with pytest.raises(ValueError, match="Game is already finished"):
        make_guess(game, 50)
