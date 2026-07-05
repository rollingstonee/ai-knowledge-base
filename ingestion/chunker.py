from dataclasses import dataclass


@dataclass
class Chunk:
    text: str
    source: str
    index: int


def split_text(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> list[str]:
    """Разбивает текст на чанки фиксированного размера с перекрытием."""
    if chunk_size <= 0:
        raise ValueError("chunk_size должен быть больше 0")
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap должен быть меньше chunk_size")

    normalized = " ".join(text.split())
    if not normalized:
        return []

    chunks: list[str] = []
    start = 0

    while start < len(normalized):
        end = start + chunk_size
        chunks.append(normalized[start:end])
        if end >= len(normalized):
            break
        start = end - chunk_overlap

    return chunks


def chunk_document(
    source: str,
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> list[Chunk]:
    parts = split_text(text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return [Chunk(text=part, source=source, index=i) for i, part in enumerate(parts)]


def chunk_documents(
    documents: list[tuple[str, str]],
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> list[Chunk]:
    chunks: list[Chunk] = []
    for source, text in documents:
        chunks.extend(
            chunk_document(
                source,
                text,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
            )
        )
    return chunks
