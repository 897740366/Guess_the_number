from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from game import logic, store
from schemas import (
    GameStateResponse,
    GameStatus,
    GuessRequest,
    GuessResponse,
    StartGameRequest,
    StartGameResponse,
)

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app = FastAPI(title="Guess Number Game", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:8000",
        "http://localhost:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/game/start", response_model=StartGameResponse)
def start_game(body: StartGameRequest | None = None) -> StartGameResponse:
    request = body or StartGameRequest()
    if request.min_value >= request.max_value:
        raise HTTPException(status_code=400, detail="min_value must be less than max_value")

    game = logic.create_game(
        min_value=request.min_value,
        max_value=request.max_value,
        max_attempts=request.max_attempts,
    )
    store.save_game(game)

    return StartGameResponse(
        game_id=game.game_id,
        min_value=game.min_value,
        max_value=game.max_value,
        max_attempts=game.max_attempts,
        attempts_remaining=game.attempts_remaining,
        status=game.status,
    )


@app.get("/api/game/{game_id}", response_model=GameStateResponse)
def get_game_state(game_id: str) -> GameStateResponse:
    game = store.get_game(game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="Game not found")

    return GameStateResponse(
        game_id=game.game_id,
        min_value=game.min_value,
        max_value=game.max_value,
        max_attempts=game.max_attempts,
        attempts_remaining=game.attempts_remaining,
        guesses=game.guesses.copy(),
        status=game.status,
    )


@app.post("/api/game/{game_id}/guess", response_model=GuessResponse)
def submit_guess(game_id: str, body: GuessRequest) -> GuessResponse:
    game = store.get_game(game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="Game not found")

    try:
        guess_status, message, target = logic.make_guess(game, body.value)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    store.save_game(game)

    return GuessResponse(
        game_id=game.game_id,
        guess=body.value,
        status=guess_status,
        game_status=game.status,
        attempts_remaining=game.attempts_remaining,
        message=message,
        target=target,
    )


if FRONTEND_DIR.is_dir():
    app.mount("/css", StaticFiles(directory=FRONTEND_DIR / "css"), name="css")
    app.mount("/js", StaticFiles(directory=FRONTEND_DIR / "js"), name="js")

    @app.get("/")
    def serve_index() -> FileResponse:
        return FileResponse(FRONTEND_DIR / "index.html")
