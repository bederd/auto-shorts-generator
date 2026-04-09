from abc import ABC, abstractmethod
from typing import Dict, Any

class StorageInterface(ABC):
    """Contract for saving and loading artifacts/assets."""
    
    @abstractmethod
    def save_json(self, path: str, data: Dict[str, Any]) -> bool:
        pass
        
    @abstractmethod
    def load_json(self, path: str) -> Dict[str, Any]:
        pass
        
    @abstractmethod
    def save_binary(self, path: str, data: bytes) -> bool:
        pass
