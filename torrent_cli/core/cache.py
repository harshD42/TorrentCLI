"""
Cache manager for storing search results
"""

import hashlib
import json
from pathlib import Path
from typing import List, Optional
from diskcache import Cache
from .models import TorrentResult


class CacheManager:
    """Manages caching of search results"""
    
    def __init__(self, cache_dir: str = ".cache/torrent_cli", ttl: int = 3600, enabled: bool = True):
        self.enabled = enabled
        self.ttl = ttl
        
        if self.enabled:
            cache_path = Path.home() / cache_dir
            cache_path.mkdir(parents=True, exist_ok=True)
            self.cache = Cache(str(cache_path))
        else:
            self.cache = None
    
    def _make_key(self, query: str, site: str, filters: dict) -> str:
        """Generate cache key from search parameters"""
        key_data = f"{query}:{site}:{json.dumps(filters, sort_keys=True)}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, query: str, site: str, filters: dict) -> Optional[List[TorrentResult]]:
        """Retrieve cached results"""
        if not self.enabled or not self.cache:
            return None
        
        key = self._make_key(query, site, filters)
        cached_data = self.cache.get(key)
        
        if cached_data:
            # Deserialize back to TorrentResult objects
            return [TorrentResult(**item) for item in cached_data]
        
        return None
    
    def set(self, query: str, site: str, filters: dict, results: List[TorrentResult]):
        """Store results in cache"""
        if not self.enabled or not self.cache:
            return
        
        key = self._make_key(query, site, filters)
        # Serialize TorrentResult objects to dicts
        serialized = [result.model_dump() for result in results]
        self.cache.set(key, serialized, expire=self.ttl)
    
    def clear(self):
        """Clear all cached data"""
        if self.cache:
            self.cache.clear()
    
    def close(self):
        """Close cache connection"""
        if self.cache:
            self.cache.close()