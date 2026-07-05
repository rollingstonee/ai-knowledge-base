from dataclasses import dataclass, field
from pathlib import Path

from ingestion.chunker import chunk_documents
from ingestion.loader import load_documents
from llm.client import create_client
from llm.embeddings import embed_texts
from rag.pipeline import RagResult, answer_question
from vectorstore.chroma_store import add_chunks, get_collection, reset_collection

DATA_DIR = Path("data")
CHROMA_DIR = Path("storage/chroma")


@dataclass
class IndexResult:
    documents: int
    chunks: int


@dataclass
class VerboseResult:
    documents: int = 0
    chunks: int = 0
    answer: str = ""
    sources: list[str] = field(default_factory=list)
    logs: list[str] = field(default_factory=list)


def save_upload(filename: str, content: str) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / filename
    path.write_text(content, encoding="utf-8")
    return path


def _preview(text: str, limit: int = 100) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + "..."


def index_documents() -> IndexResult:
    result, _ = index_documents_verbose()
    return IndexResult(documents=result.documents, chunks=result.chunks)


def index_documents_verbose() -> tuple[IndexResult, list[str]]:
    logs: list[str] = []

    def log(msg: str) -> None:
        logs.append(msg)

    log("▶ Старт индексации")
    log("─" * 50)

    documents = load_documents(DATA_DIR)
    log(f"📂 Загружено документов: {len(documents)}")
    for name, text in documents:
        log(f"   • {name} — {len(text)} символов")

    log("")
    log("✂  Разбиение на чанки (size=300, overlap=50)")
    chunks = chunk_documents(documents, chunk_size=300, chunk_overlap=50)
    log(f"   Получено чанков: {len(chunks)}")
    log("")

    for chunk in chunks:
        log(f"   [{chunk.source} #{chunk.index}] {len(chunk.text)} симв.")
        log(f"   └─ {_preview(chunk.text)}")

    log("")
    log("🧬 Создание эмбеддингов (nomic-embed-text)")
    client = create_client()
    embeddings = embed_texts(client, [chunk.text for chunk in chunks])

    for chunk, embedding in zip(chunks, embeddings):
        sample = ", ".join(f"{v:.4f}" for v in embedding[:5])
        log(
            f"   [{chunk.source} #{chunk.index}] "
            f"dims={len(embedding)} | [{sample}, ...]"
        )

    log("")
    log("💾 Сохранение в ChromaDB")
    collection = reset_collection(CHROMA_DIR)
    add_chunks(collection, chunks, embeddings)
    log(f"   Путь: {CHROMA_DIR}")
    log(f"   Записано: {len(chunks)} чанков")
    log("")
    log("✓ Индексация завершена")

    return IndexResult(documents=len(documents), chunks=len(chunks)), logs


def ask(question: str, top_k: int = 3) -> RagResult:
    result, _ = ask_verbose(question, top_k=top_k)
    return RagResult(answer=result.answer, sources=result.sources)


def ask_verbose(question: str, top_k: int = 3) -> tuple[RagResult, list[str]]:
    logs: list[str] = []

    def log(msg: str) -> None:
        logs.append(msg)

    log("▶ RAG-запрос")
    log("─" * 50)
    log(f"❓ Вопрос: {question}")
    log("")

    client = create_client()
    collection = get_collection(CHROMA_DIR)

    log("🧬 Эмбеддинг вопроса")
    query_embedding = embed_texts(client, [question])[0]
    sample = ", ".join(f"{v:.4f}" for v in query_embedding[:5])
    log(f"   dims={len(query_embedding)} | [{sample}, ...]")
    log("")

    from vectorstore.chroma_store import search_chunks

    log(f"🔍 Поиск top-{top_k} чанков в ChromaDB")
    hits = search_chunks(collection, query_embedding, top_k=top_k)

    if not hits:
        log("   Чанки не найдены")
        log("")
        log("✓ Ответ: в документах нет информации")
        return RagResult(
            answer="В документах нет информации для ответа.",
            sources=[],
        ), logs

    for i, hit in enumerate(hits, 1):
        log(f"   #{i} [{hit['source']} #{hit['index']}]")
        log(f"   └─ {_preview(hit['text'])}")

    log("")
    log("🤖 Генерация ответа (llama3.2)")
    result = answer_question(client, collection, question, top_k=top_k)
    log(f"   Источники: {', '.join(result.sources)}")
    log("")
    log("💬 Ответ:")
    for line in result.answer.split("\n"):
        log(f"   {line}")
    log("")
    log("✓ Готово")

    return result, logs
