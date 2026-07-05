# AI Knowledge Base

Небольшое RAG-приложение: загружаете текстовые документы и задаёте вопросы по их содержимому. Ответы формируются на основе найденных фрагментов документов, а не «из головы» модели.

**Стек:** Python · Ollama · ChromaDB · FastAPI · Docker

---

## Возможности

- Загрузка документов `.txt` и `.md`
- Разбиение текста на чанки с перекрытием
- Эмбеддинги и векторный поиск через ChromaDB
- RAG-ответы через локальную модель Ollama
- Dashboard с консолью процесса (чанки, эмбеддинги, поиск)
- REST API + Swagger UI
- Docker Compose для развёртывания

---

## Быстрый старт

### 1. Требования

- Python 3.12+
- [Ollama](https://ollama.com/) (локально или в Docker)

### 2. Модели Ollama

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

### 3. Установка

```bash
git clone https://github.com/rollingstonee/ai-knowledge-base.git
cd ai-knowledge-base

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
```

### 4. Запуск

```bash
# Убедитесь, что Ollama запущен
uvicorn api.app:app --reload
```

| Страница | URL |
|----------|-----|
| Dashboard | http://127.0.0.1:8000 |
| Swagger API | http://127.0.0.1:8000/docs |

---

## Как пользоваться

### Dashboard (рекомендуется)

1. Откройте http://127.0.0.1:8000
2. **Выбрать файл** — загрузите `.txt` или `.md`
3. **Индексировать** — обработка документов (чанки → эмбеддинги → ChromaDB)
4. Введите вопрос → **Спросить**
5. Смотрите процесс в чёрной консоли

### API

```bash
# Загрузить файл
curl -X POST http://127.0.0.1:8000/upload -F "file=@document.txt"

# Индексировать
curl -X POST http://127.0.0.1:8000/index

# Задать вопрос
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "О чём этот документ?"}'
```

### CLI

```bash
python main.py
```

---

## Docker

```bash
docker compose up -d

# Скачать модели (один раз)
docker compose exec ollama ollama pull llama3.2
docker compose exec ollama ollama pull nomic-embed-text

# Индексация и вопрос
curl -X POST http://localhost:8000/index
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Что такое RAG?"}'
```

---

## API-эндпоинты

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/health` | Проверка сервера |
| POST | `/upload` | Загрузка документа |
| POST | `/index` | Индексация всех документов |
| POST | `/index/verbose` | Индексация + подробные логи |
| POST | `/ask` | Вопрос по базе знаний |
| POST | `/ask/verbose` | Вопрос + подробные логи |

---

## Структура проекта

```
ai-knowledge-base/
├── api/                 # FastAPI, Dashboard, Swagger
├── services/            # Бизнес-логика
├── ingestion/           # Загрузка и чанки
├── llm/                 # Ollama: чат и эмбеддинги
├── vectorstore/         # ChromaDB
├── rag/                 # RAG-пайплайн
├── data/                # Документы (не в git)
├── storage/chroma/      # Векторная БД (не в git)
├── main.py              # CLI
├── architect.md         # Подробная архитектура
└── docker-compose.yml
```

---

## Конфигурация

Файл `.env` (скопируйте из `.env.example`):

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_CHAT_MODEL=llama3.2
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
```

---

## Как это работает

```
Документ → Чанки → Эмбеддинги → ChromaDB
                                      ↓
Вопрос → Эмбеддинг → Поиск top-3 чанков → LLM → Ответ
```

Подробнее: [architect.md](architect.md)

---

## Безопасность

- `.env`, `data/` и `storage/` не попадают в git
- API без авторизации — только для локальной разработки
- Не загружайте в систему пароли, ключи и персональные данные

---

## Лицензия

MIT
