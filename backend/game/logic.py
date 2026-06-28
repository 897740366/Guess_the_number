import random
import uuid
from dataclasses import dataclass, field

from schemas import GameStatus, GuessStatus


@dataclass
class GameSession:
    game_id: str
    target: int
    min_value: int
    max_value: int
    max_attempts: int
    attempts_remaining: int
    guesses: list[int] = field(default_factory=list)
    status: GameStatus = GameStatus.PLAYING


def create_game(
    min_value: int = 1,
    max_value: int = 100,
    max_attempts: int = 10,
) -> GameSession:
    if min_value >= max_value:
        raise ValueError("min_value must be less than max_value")

    target = random.randint(min_value, max_value)
    return GameSession(
        game_id=str(uuid.uuid4()),
        target=target,
        min_value=min_value,
        max_value=max_value,
        max_attempts=max_attempts,
        attempts_remaining=max_attempts,
    )


def make_guess(game: GameSession, value: int) -> tuple[GuessStatus, str, int | None]:
    if game.status != GameStatus.PLAYING:
        raise ValueError("Game is already finished")

    if value < game.min_value or value > game.max_value:
        raise ValueError(f"Guess must be between {game.min_value} and {game.max_value}")

    game.guesses.append(value)
    game.attempts_remaining -= 1

    if value < game.target:
        if game.attempts_remaining == 0:
            game.status = GameStatus.LOST
            return GuessStatus.LOSE, "次数用尽！数字太大了。", game.target
        return GuessStatus.TOO_LOW, "太小了，再大一点！", None

    if value > game.target:
        if game.attempts_remaining == 0:
            game.status = GameStatus.LOST
            return GuessStatus.LOSE, "次数用尽！数字太小了。", game.target
        return GuessStatus.TOO_HIGH, "太大了，再小一点！", None

    game.status = GameStatus.WON
    return GuessStatus.WIN, f"恭喜！你猜对了，答案是 {game.target}。", game.target
