from ollama import Client

from config import get_ollama_base_url, get_ollama_chat_model


def create_client() -> Client:
    return Client(host=get_ollama_base_url())


def ask(client: Client, prompt: str, model: str | None = None) -> str:
    response = client.chat(
        model=model or get_ollama_chat_model(),
        messages=[{"role": "user", "content": prompt}],
    )
    return response["message"]["content"]
