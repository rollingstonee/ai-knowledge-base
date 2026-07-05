from pathlib import Path

import chromadb
from chromadb.api.models.Collection import Collection

from ingestion.chunker import Chunk

COLLECTION_NAME = "knowledge_base"


def get_client(persist_dir: Path) -> chromadb.ClientAPI:
    persist_dir.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(persist_dir))


def get_collection(persist_dir: Path, name: str = COLLECTION_NAME) -> Collection:
    return get_client(persist_dir).get_or_create_collection(name=name)


def reset_collection(persist_dir: Path, name: str = COLLECTION_NAME) -> Collection:
    """Удаляет и пересоздаёт коллекцию (нужно при смене размерности эмбеддингов)."""
    client = get_client(persist_dir)
    try:
        client.delete_collection(name=name)
    except Exception:
        pass
    return client.create_collection(name=name)


def add_chunks(
    collection: Collection,
    chunks: list[Chunk],
    embeddings: list[list[float]],
) -> None:
    if len(chunks) != len(embeddings):
        raise ValueError("Количество чанков и эмбеддингов должно совпадать")
    if not chunks:
        return

    ids = [f"{chunk.source}:{chunk.index}" for chunk in chunks]
    documents = [chunk.text for chunk in chunks]
    metadatas = [{"source": chunk.source, "index": chunk.index} for chunk in chunks]

    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings,
    )


def search_chunks(
    collection: Collection,
    query_embedding: list[float],
    top_k: int = 3,
) -> list[dict]:
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas"],
    )

    hits: list[dict] = []
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    for document, metadata in zip(documents, metadatas):
        hits.append(
            {
                "text": document,
                "source": metadata["source"],
                "index": metadata["index"],
            }
        )

    return hits
