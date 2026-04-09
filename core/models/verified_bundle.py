from pydantic import BaseModel, Field
from typing import List
from core.models.source_record import SourceRecord

class VerifiedBundle(BaseModel):
    """A research-backed trend packet holding factual evidence."""
    trend_id: str
    topic: str
    category: str
    verification_status: str
    sources: List[SourceRecord] = Field(default_factory=list)
    facts: List[str] = Field(default_factory=list)
    summary: str
