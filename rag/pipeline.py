from dataclasses import dataclass

from ollama import Client

from llm.client import ask
from llm.embeddings import embed_texts
from vectorstore.chroma_store import Collection, search_chunks


@dataclass
class RagResult:
    answer: str
    sources: list[str]


def build_prompt(question: str, contexts: list[str]) -> str:
    context_text = "\n\n".join(f"[{i + 1}] {text}" for i, text in enumerate(contexts))
    return f"""Ты помощник по базе знаний. Ответь на вопрос, используя только фрагменты документов ниже.
Фрагменты могут быть обрезаны — собери ответ из доступной информации.
Отвечай кратко и по существу на русском языке.

Фрагменты:
{context_text}

Вопрос: {question}"""


def answer_question(
    client: Client,
    collection: Collection,
    question: str,
    top_k: int = 3,
) -> RagResult:
    query_embedding = embed_texts(client, [question])[0]
    hits = search_chunks(collection, query_embedding, top_k=top_k)

    if not hits:
        return RagResult(
            answer="В документах нет информации для ответа.",
            sources=[],
        )

    contexts = [hit["text"] for hit in hits]
    sources = [f"{hit['source']} #{hit['index']}" for hit in hits]
    prompt = build_prompt(question, contexts)
    answer = ask(client, prompt)

    return RagResult(answer=answer, sources=sources)
