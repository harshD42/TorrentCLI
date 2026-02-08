"""
Parser registry for managing site parsers
"""

from typing import Dict, List, Type, Optional
from .base_parser import BaseParser
from .piratebay import PirateBayParser
from .x1337 import X1337Parser
#from .x1337_cloudscraper import X1337CloudscraperParser
from .yts import YTSParser
from ..core.browser import BrowserManager


class ParserRegistry:
    """Registry for managing torrent site parsers"""
    
    # Available parser classes
    _parsers: Dict[str, Type[BaseParser]] = {
        'piratebay': PirateBayParser,
        '1337x': X1337Parser,
        'yts': YTSParser,
    }
    
    def __init__(self, browser_manager: BrowserManager):
        self.browser = browser_manager
        self._instances: Dict[str, BaseParser] = {}
    
    def get_parser(self, site_name: str) -> Optional[BaseParser]:
        """Get parser instance for a site"""
        site_name = site_name.lower()
        
        if site_name not in self._parsers:
            return None
        
        # Lazy initialization
        if site_name not in self._instances:
            parser_class = self._parsers[site_name]
            self._instances[site_name] = parser_class(self.browser)
        
        return self._instances[site_name]
    
    def get_available_sites(self) -> List[str]:
        """Get list of available site names"""
        return list(self._parsers.keys())
    
    def is_site_available(self, site_name: str) -> bool:
        """Check if a site parser is available"""
        return site_name.lower() in self._parsers
    
    @classmethod
    def register_parser(cls, site_name: str, parser_class: Type[BaseParser]):
        """Register a new parser class"""
        cls._parsers[site_name.lower()] = parser_class