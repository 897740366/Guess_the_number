from game.logic import GameSession

_games: dict[str, GameSession] = {}


def save_game(game: GameSession) -> None:
    _games[game.game_id] = game


def get_game(game_id: str) -> GameSession | None:
    return _games.get(game_id)


def clear_games() -> None:
    _games.clear()
