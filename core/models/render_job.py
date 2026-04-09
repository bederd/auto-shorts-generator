from pydantic import BaseModel, Field
from typing import Dict, Any

class RenderJob(BaseModel):
    """Instructions sent to the rendering engine (e.g. Colab)."""
    job_id: str
    content_id: str
    template_name: str
    render_manifest: Dict[str, Any] = Field(default_factory=dict)
    output_target: str
    status: str = "pending"
