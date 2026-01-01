from pydantic import BaseModel
from typing import List, Optional

class QuestionRequest(BaseModel):
    """Schema untuk endpoint /ask."""
    question: str

class QuestionResponse(BaseModel):
    """Schema standar untuk respons jawaban."""
    question: str
    answer: str
    context_used: List[str]
    latency_sec: float

class DocumentRequest(BaseModel):
    """Schema untuk endpoint /add."""
    text: str

class DocumentResponse(BaseModel):
    """Schema standar untuk respons penambahan dokumen."""
    id: str
    status: str