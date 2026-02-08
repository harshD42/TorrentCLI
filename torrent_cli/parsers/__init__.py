"""
Parser modules for different torrent sites
"""

from .base_parser import BaseParser
from .registry import ParserRegistry

__all__ = ['BaseParser', 'ParserRegistry']