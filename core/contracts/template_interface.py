from abc import ABC, abstractmethod
from typing import List
from core.models.content_packet import ContentPacket
from core.models.render_job import RenderJob

class TemplateInterface(ABC):
    """Contract defining how templates prepare render jobs."""
    
    @abstractmethod
    def get_name(self) -> str:
        pass
        
    @abstractmethod
    def get_supported_categories(self) -> List[str]:
        pass
        
    @abstractmethod
    def get_required_fields(self) -> List[str]:
        pass
        
    @abstractmethod
    def validate_packet(self, packet: ContentPacket) -> bool:
        """Check if this template can process the provided packet."""
        pass
        
    @abstractmethod
    def build_render_job(self, packet: ContentPacket) -> RenderJob:
        """Construct the render manifest for Colab or local generators."""
        pass
