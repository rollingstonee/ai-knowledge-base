from pathlib import Path

SUPPORTED_EXTENSIONS = {".txt", ".md"}


def load_documents(directory: Path) -> list[tuple[str, str]]:
    """Загружает текстовые документы из папки. Возвращает (имя файла, содержимое)."""
    if not directory.is_dir():
        raise FileNotFoundError(f"Папка не найдена: {directory}")

    documents: list[tuple[str, str]] = []

    for path in sorted(directory.iterdir()):
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        content = path.read_text(encoding="utf-8").strip()
        if content:
            documents.append((path.name, content))

    return documents
