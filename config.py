import os

from dotenv import load_dotenv

load_dotenv()


def get_ollama_base_url() -> str:
    return os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")


def get_ollama_chat_model() -> str:
    return os.getenv("OLLAMA_CHAT_MODEL", "llama3.2")


def get_ollama_embedding_model() -> str:
    return os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
