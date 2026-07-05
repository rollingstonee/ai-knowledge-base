from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1, examples=["Что такое RAG?"])


class AskResponse(BaseModel):
    answer: str
    sources: list[str]


class IndexResponse(BaseModel):
    documents: int
    chunks: int
    message: str


class UploadResponse(BaseModel):
    filename: str
    message: str


class VerboseResponse(BaseModel):
    documents: int | None = None
    chunks: int | None = None
    answer: str | None = None
    sources: list[str] | None = None
    logs: list[str]
