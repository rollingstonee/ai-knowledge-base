from services.knowledge_base import ask, index_documents

TEST_QUESTION = "Что такое RAG и какие у него этапы?"


def ask_demo(question: str = TEST_QUESTION) -> None:
    print(f"\nВопрос: {question}")
    result = ask(question)

    print("\nИсточники:")
    for source in result.sources:
        print(f"  - {source}")

    print("\nОтвет:")
    print(result.answer)


def main() -> None:
    result = index_documents()
    print(f"Загружено документов: {result.documents}")
    print(f"Получено чанков: {result.chunks}")
    ask_demo()


if __name__ == "__main__":
    main()
