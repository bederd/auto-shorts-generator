from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class SourceRecord(BaseModel):
    """External source documentation for fact verification."""
    title: str
    url: str
    publisher: Optional[str] = None
    published_at: Optional[datetime] = None
    source_type: str
    snippet: Optional[str] = None
