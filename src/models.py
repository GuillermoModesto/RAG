"""Pydantic data models exchanged between the RAG pipeline stages."""

import uuid

from pydantic import BaseModel, Field


class MinimalSource(BaseModel):
    """A source location: a file and the character span it covers."""
    file_path: str
    first_character_index: int
    last_character_index: int


class UnansweredQuestion(BaseModel):
    """A question, with an auto-generated id if none is provided."""
    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str


class AnsweredQuestion(UnansweredQuestion):
    """An answered question: adds the correct sources and the answer."""
    sources: list[MinimalSource]
    answer: str


class RagDataset(BaseModel):
    """A dataset of questions, answered or not."""
    rag_questions: list[AnsweredQuestion | UnansweredQuestion]


class MinimalSearchResults(BaseModel):
    """Retrieved sources for one question."""
    question_id: str
    question: str
    retrieved_sources: list[MinimalSource]


class MinimalAnswer(MinimalSearchResults):
    """Search results plus the generated answer."""
    answer: str


class StudentSearchResults(BaseModel):
    """Output of search_dataset: one result per question + k."""
    search_results: list[MinimalSearchResults]
    k: int


class StudentSearchResultsAndAnswer(BaseModel):
    """Output of answer_dataset: results with answers + k."""
    search_results: list[MinimalAnswer]
    k: int


class Chunk(BaseModel):
    """A piece of a file: its location and its exact text."""
    source: MinimalSource
    text: str
