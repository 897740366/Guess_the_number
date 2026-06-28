const API_BASE =
  window.API_BASE ||
  (window.location.port === "8000" ? "" : "http://127.0.0.1:8000");

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const detail = data.detail || response.statusText;
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }

  return data;
}

function startGame(params = {}) {
  return request("/api/game/start", {
    method: "POST",
    body: JSON.stringify(params),
  });
}

function submitGuess(gameId, value) {
  return request(`/api/game/${gameId}/guess`, {
    method: "POST",
    body: JSON.stringify({ value }),
  });
}

function getGameState(gameId) {
  return request(`/api/game/${gameId}`);
}
