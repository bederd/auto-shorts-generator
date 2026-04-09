from abc import ABC, abstractmethod
from typing import List, Dict, Any

class TrendProvider(ABC):
    """Contract for any source that provides trending topics."""
    
    @abstractmethod
    def fetch_raw_trends(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch raw trend dictionaries to be normalized downstream."""
        pass
