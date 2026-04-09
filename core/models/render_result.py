from pydantic import BaseModel
from typing import Optional

class RenderResult(BaseModel):
    """Result payload from the rendering engine."""
    job_id: str
    success: bool
    output_path: Optional[str] = None
    error_message: Optional[str] = None
    render_time_sec: float
