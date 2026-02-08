"""
Abstract base parser for torrent sites
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from ..core.models import TorrentResult, SearchFilters
from ..core.browser import BrowserManager


class BaseParser(ABC):
    """Abstract base class for site-specific parsers"""
    
    def __init__(self, browser_manager: BrowserManager):
        self.browser = browser_manager
        
    @property
    @abstractmethod
    def site_name(self) -> str:
        """Return the site name"""
        pass
    
    @property
    @abstractmethod
    def base_url(self) -> str:
        """Return the base URL of the site"""
        pass
    
    @abstractmethod
    def search(self, query: str, filters: Optional[SearchFilters] = None) -> List[TorrentResult]:
        """
        Search the site and return normalized results
        
        Args:
            query: Search query string
            filters: Optional search filters
            
        Returns:
            List of TorrentResult objects
        """
        pass
    
    @abstractmethod
    def extract_magnet(self, page_url: str) -> Optional[str]:
        """
        Extract magnet link from a torrent page
        
        Args:
            page_url: URL of the torrent info page
            
        Returns:
            Magnet URI string or None
        """
        pass
    
    def get_categories(self) -> List[str]:
        """Return available categories for this site"""
        return []
    
    def _parse_size_to_bytes(self, size_str: str) -> Optional[int]:
        """Convert human-readable size to bytes"""
        if not size_str:
            return None
            
        size_str = size_str.strip().upper()
        units = {
            'B': 1,
            'KB': 1024,
            'MB': 1024 ** 2,
            'GB': 1024 ** 3,
            'TB': 1024 ** 4,
            'KIB': 1024,
            'MIB': 1024 ** 2,
            'GIB': 1024 ** 3,
            'TIB': 1024 ** 4
        }
        
        try:
            # Extract number and unit
            parts = size_str.split()
            if len(parts) >= 2:
                number = float(parts[0].replace(',', ''))
                unit = parts[1].upper()
                return int(number * units.get(unit, 1))
        except:
            pass
            
        return None