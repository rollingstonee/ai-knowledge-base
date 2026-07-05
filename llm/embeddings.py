from ollama import Client

from config import get_ollama_embedding_model


def embed_texts(
    client: Client,
    texts: list[str],
    model: str | None = None,
) -> list[list[float]]:
    """Возвращает эмбеддинги для списка текстов через Ollama."""
    if not texts:
        return []

    response = client.embed(
        model=model or get_ollama_embedding_model(),
        input=texts,
    )
    return response["embeddings"]
