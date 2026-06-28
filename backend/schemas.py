from enum import Enum

from pydantic import BaseModel, Field


class GuessStatus(str, Enum):
    TOO_LOW = "too_low"
    TOO_HIGH = "too_high"
    WIN = "win"
    LOSE = "lose"
    PLAYING = "playing"


class GameStatus(str, Enum):
    PLAYING = "playing"
    WON = "won"
    LOST = "lost"


class StartGameRequest(BaseModel):
    min_value: int = Field(default=1, ge=1)
    max_value: int = Field(default=100, ge=2)
    max_attempts: int = Field(default=10, ge=1, le=50)


class GuessRequest(BaseModel):
    value: int


class StartGameResponse(BaseModel):
    game_id: str
    min_value: int
    max_value: int
    max_attempts: int
    attempts_remaining: int
    status: GameStatus


class GuessResponse(BaseModel):
    game_id: str
    guess: int
    status: GuessStatus
    game_status: GameStatus
    attempts_remaining: int
    message: str
    target: int | None = None


class GameStateResponse(BaseModel):
    game_id: str
    min_value: int
    max_value: int
    max_attempts: int
    attempts_remaining: int
    guesses: list[int]
    status: GameStatus
