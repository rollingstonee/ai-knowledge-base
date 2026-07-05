const consoleEl = document.getElementById("console");
const questionInput = document.getElementById("question");
const statusEl = document.getElementById("status");
const indexBtn = document.getElementById("index-btn");
const askBtn = document.getElementById("ask-btn");
const clearBtn = document.getElementById("clear-btn");
const uploadInput = document.getElementById("upload");
const uploadBtn = document.getElementById("upload-btn");
const filenameEl = document.getElementById("filename");

function setStatus(text) {
  statusEl.textContent = text;
}

function classifyLine(line) {
  if (line.startsWith("✓")) return "line-success";
  if (line.startsWith("▶") || line.startsWith("─")) return "line-info";
  if (line.startsWith("❌") || line.includes("Ошибка")) return "line-error";
  if (line.startsWith("⚠")) return "line-warn";
  if (line.startsWith("   └─")) return "line-dim";
  return "";
}

function appendLine(line) {
  const span = document.createElement("div");
  span.className = classifyLine(line);
  span.textContent = line;
  consoleEl.appendChild(span);
  consoleEl.scrollTop = consoleEl.scrollHeight;
}

function appendLogs(logs) {
  logs.forEach(appendLine);
}

function clearConsole() {
  consoleEl.innerHTML = "";
  setStatus("");
}

function setLoading(loading) {
  indexBtn.disabled = loading;
  askBtn.disabled = loading;
  uploadBtn.disabled = loading;
}

async function runIndex() {
  setLoading(true);
  setStatus("Индексация...");
  appendLine("");
  appendLine(`▶ ${new Date().toLocaleTimeString()} — запрос индексации`);

  try {
    const res = await fetch("/index/verbose", { method: "POST" });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    appendLogs(data.logs);
    setStatus(`Готово: ${data.documents} док., ${data.chunks} чанков`);
  } catch (err) {
    appendLine(`❌ Ошибка: ${err.message}`);
    setStatus("Ошибка");
  } finally {
    setLoading(false);
  }
}

async function runAsk() {
  const question = questionInput.value.trim();
  if (!question) {
    appendLine("⚠ Введите вопрос");
    return;
  }

  setLoading(true);
  setStatus("RAG-запрос...");
  appendLine("");
  appendLine(`▶ ${new Date().toLocaleTimeString()} — запрос ответа`);

  try {
    const res = await fetch("/ask/verbose", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    appendLogs(data.logs);
    setStatus("Ответ получен");
  } catch (err) {
    appendLine(`❌ Ошибка: ${err.message}`);
    setStatus("Ошибка");
  } finally {
    setLoading(false);
  }
}

async function runUpload() {
  const file = uploadInput.files[0];
  if (!file) return;

  filenameEl.textContent = file.name;
  setLoading(true);
  setStatus("Загрузка...");
  appendLine("");
  appendLine(`▶ ${new Date().toLocaleTimeString()} — загрузка ${file.name}`);

  try {
    const form = new FormData();
    form.append("file", file);
    const res = await fetch("/upload", { method: "POST", body: form });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    appendLine(`✓ ${data.message}`);
    appendLine(`   Файл: ${data.filename}`);
    setStatus("Файл загружен — нажмите «Индексировать»");
    uploadInput.value = "";
  } catch (err) {
    appendLine(`❌ Ошибка: ${err.message}`);
    setStatus("Ошибка");
  } finally {
    setLoading(false);
  }
}

indexBtn.addEventListener("click", runIndex);
askBtn.addEventListener("click", runAsk);
clearBtn.addEventListener("click", clearConsole);
uploadBtn.addEventListener("click", () => uploadInput.click());
uploadInput.addEventListener("change", runUpload);

appendLine("AI Knowledge Base — консоль процессов");
appendLine("1) Выберите файл  →  2) Индексировать  →  3) Спросить");
appendLine("─".repeat(50));
