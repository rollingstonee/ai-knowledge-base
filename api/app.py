from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from api.schemas import (
    AskRequest,
    AskResponse,
    IndexResponse,
    UploadResponse,
    VerboseResponse,
)
from ingestion.loader import SUPPORTED_EXTENSIONS
from services.knowledge_base import (
    ask,
    ask_verbose,
    index_documents,
    index_documents_verbose,
    save_upload,
)

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(
    title="AI Knowledge Base",
    version="0.1.0",
    docs_url=None,
    redoc_url=None,
    description=(
        "RAG-приложение: загрузка документов → индексация → вопросы по содержимому.\n\n"
        "**Удобный интерфейс с кнопками:** [Открыть Dashboard](/)\n\n"
        "Порядок работы: `upload` → `index` → `ask`"
    ),
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
async def dashboard() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/docs", include_in_schema=False)
async def swagger_ui() -> HTMLResponse:
    response = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} - Swagger UI",
    )
    html = response.body.decode()
    custom_css = '<link rel="stylesheet" type="text/css" href="/static/swagger-custom.css?v=2">'
    banner = """
    <div style="padding:12px 20px;background:#1e3a5f;color:#fff;font-family:sans-serif;font-size:14px;">
      <strong>Dashboard с кнопками:</strong>
      <a href="/" style="color:#93c5fd;margin-left:8px;">→ Открыть главную страницу</a>
      <span style="color:#94a3b8;margin-left:12px;">(там есть «Выбрать файл», консоль и все кнопки)</span>
    </div>
    """
    html = html.replace("</head>", f"{custom_css}</head>")
    html = html.replace('<div id="swagger-ui">', f"{banner}<div id=\"swagger-ui\">")
    return HTMLResponse(html)


@app.get("/health", tags=["Система"], summary="Проверка сервера")
def health() -> dict[str, str]:
    """Проверяет, что API запущен и отвечает."""
    return {"status": "ok"}


@app.post("/upload", response_model=UploadResponse, tags=["1. Документы"], summary="Загрузить файл")
async def upload_document(file: UploadFile = File(...)) -> UploadResponse:
    """
    Загружает `.txt` или `.md` в папку `data/`.

    **Как использовать в Swagger:**
    1. Нажмите на эту строку, чтобы раскрыть
    2. Нажмите **Try it out**
    3. Появится кнопка **Choose File** — выберите файл
    4. Нажмите **Execute**
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="Имя файла не указано")

    suffix = Path(file.filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Поддерживаются только: {', '.join(sorted(SUPPORTED_EXTENSIONS))}",
        )

    content = (await file.read()).decode("utf-8")
    if not content.strip():
        raise HTTPException(status_code=400, detail="Файл пустой")

    save_upload(file.filename, content)
    return UploadResponse(
        filename=file.filename,
        message="Файл сохранён. Вызовите POST /index для индексации.",
    )


@app.post("/index", response_model=IndexResponse, tags=["2. Индексация"], summary="Индексировать документы")
def reindex() -> IndexResponse:
    """
    Читает все файлы из `data/`, режет на чанки, создаёт эмбеддинги,
    сохраняет в ChromaDB. Возвращает количество документов и чанков.
    """
    result = index_documents()
    return IndexResponse(
        documents=result.documents,
        chunks=result.chunks,
        message="Индексация завершена",
    )


@app.post("/index/verbose", response_model=VerboseResponse, tags=["2. Индексация"], summary="Индексировать (с логами)")
def reindex_verbose() -> VerboseResponse:
    """
    То же, что `/index`, но возвращает подробные логи:
    каждый чанк, эмбеддинги, сохранение в базу.
    Используется Dashboard-консолью.
    """
    result, logs = index_documents_verbose()
    return VerboseResponse(documents=result.documents, chunks=result.chunks, logs=logs)


@app.post("/ask", response_model=AskResponse, tags=["3. Вопросы"], summary="Задать вопрос")
def ask_question(payload: AskRequest) -> AskResponse:
    """
    Ищет релевантные чанки в базе и генерирует ответ через llama3.2.
    Перед использованием нужно вызвать `/index`.
    """
    result = ask(payload.question)
    return AskResponse(answer=result.answer, sources=result.sources)


@app.post("/ask/verbose", response_model=VerboseResponse, tags=["3. Вопросы"], summary="Задать вопрос (с логами)")
def ask_question_verbose(payload: AskRequest) -> VerboseResponse:
    """
    То же, что `/ask`, но с подробными логами: эмбеддинг вопроса,
    найденные чанки, ответ модели.
    """
    result, logs = ask_verbose(payload.question)
    return VerboseResponse(answer=result.answer, sources=result.sources, logs=logs)
