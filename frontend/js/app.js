const startBtn = document.getElementById("start-btn");
const guessBtn = document.getElementById("guess-btn");
const guessInput = document.getElementById("guess-input");
const feedbackEl = document.getElementById("feedback");
const historyList = document.getElementById("history-list");
const rangeInfo = document.getElementById("range-info");
const attemptsInfo = document.getElementById("attempts-info");

let currentGameId = null;
let gameActive = false;

function showFeedback(message, type = "info") {
  feedbackEl.textContent = message;
  feedbackEl.className = `feedback ${type}`;
}

function hideFeedback() {
  feedbackEl.className = "feedback hidden";
}

function setGameControls(active) {
  gameActive = active;
  guessInput.disabled = !active;
  guessBtn.disabled = !active;
}

function updateStatus(min, max, remaining) {
  rangeInfo.textContent = `范围：${min} - ${max}`;
  attemptsInfo.textContent = `剩余次数：${remaining}`;
}

function addHistoryItem(guess, status) {
  const li = document.createElement("li");
  li.textContent = `猜测 ${guess}`;

  if (status === "too_low") {
    li.textContent += " — 太小了";
    li.classList.add("low");
  } else if (status === "too_high") {
    li.textContent += " — 太大了";
    li.classList.add("high");
  } else if (status === "win") {
    li.textContent += " — 猜对了！";
    li.classList.add("win");
  } else if (status === "lose") {
    li.textContent += " — 游戏结束";
    li.classList.add("lose");
  }

  historyList.prepend(li);
}

function resetUI() {
  currentGameId = null;
  historyList.innerHTML = "";
  guessInput.value = "";
  hideFeedback();
  setGameControls(false);
  updateStatus(1, 100, "-");
}

async function handleStart() {
  startBtn.disabled = true;
  hideFeedback();

  try {
    const data = await startGame();
    currentGameId = data.game_id;
    historyList.innerHTML = "";
    guessInput.value = "";
    updateStatus(data.min_value, data.max_value, data.attempts_remaining);
    setGameControls(true);
    guessInput.min = data.min_value;
    guessInput.max = data.max_value;
    showFeedback("游戏已开始，请输入你的猜测。", "info");
    guessInput.focus();
  } catch (err) {
    showFeedback(`无法开始游戏：${err.message}`, "error");
    resetUI();
  } finally {
    startBtn.disabled = false;
  }
}

async function handleGuess() {
  if (!currentGameId || !gameActive) return;

  const value = parseInt(guessInput.value, 10);
  if (Number.isNaN(value)) {
    showFeedback("请输入有效数字。", "error");
    return;
  }

  guessBtn.disabled = true;

  try {
    const data = await submitGuess(currentGameId, value);
    updateStatus(
      parseInt(guessInput.min, 10),
      parseInt(guessInput.max, 10),
      data.attempts_remaining
    );
    addHistoryItem(data.guess, data.status);

    if (data.status === "win") {
      showFeedback(data.message, "success");
      setGameControls(false);
    } else if (data.status === "lose") {
      showFeedback(`${data.message} 正确答案是 ${data.target}。`, "error");
      setGameControls(false);
    } else {
      showFeedback(data.message, "info");
      guessInput.value = "";
      guessInput.focus();
    }
  } catch (err) {
    showFeedback(`猜测失败：${err.message}`, "error");
  } finally {
    if (gameActive) {
      guessBtn.disabled = false;
    }
  }
}

startBtn.addEventListener("click", handleStart);
guessBtn.addEventListener("click", handleGuess);

guessInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && gameActive) {
    handleGuess();
  }
});

resetUI();
