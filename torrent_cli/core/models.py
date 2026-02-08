"""
Data models for torrent search results and configuration
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator


class TorrentResult(BaseModel):
    """Standardized torrent result model"""
    
    title: str = Field(..., description="Torrent title")
    magnet_link: str = Field(..., description="Magnet URI")
    size: str = Field(..., description="File size (human readable)")
    size_bytes: Optional[int] = Field(None, description="File size in bytes")
    seeders: int = Field(0, description="Number of seeders")
    leechers: int = Field(0, description="Number of leechers")
    upload_date: Optional[str] = Field(None, description="Upload date")
    category: Optional[str] = Field(None, description="Content category")
    source_site: str = Field(..., description="Source website")
    quality: Optional[str] = Field(None, description="Video quality (if applicable)")
    uploader: Optional[str] = Field(None, description="Uploader name")
    info_url: Optional[str] = Field(None, description="Info page URL")
    
    @field_validator('seeders', 'leechers', mode='before')
    @classmethod
    def parse_int_safely(cls, v):
        """Safely parse integer values"""
        if isinstance(v, int):
            return v
        if isinstance(v, str):
            return int(v.replace(',', '').replace('K', '000').replace('M', '000000')) if v else 0
        return 0
    
    def health_score(self) -> float:
        """Calculate torrent health score (0-100)"""
        if self.seeders == 0:
            return 0.0
        total = self.seeders + self.leechers
        if total == 0:
            return 0.0
        ratio = self.seeders / total
        return min(100.0, ratio * 100 + (self.seeders / 10))


class SearchFilters(BaseModel):
    """Search filter parameters"""
    
    category: Optional[str] = None
    min_seeders: int = 0
    max_results: int = 20
    sort_by: str = "seeders"  # seeders, leechers, date, size
    order: str = "desc"  # asc, desc


class Config(BaseModel):
    """Application configuration"""
    
    browser_headless: bool = True
    browser_timeout: int = 30000
    cache_enabled: bool = True
    cache_ttl: int = 3600
    default_limit: int = 20
    request_delay: int = 2
    output_format: str = "table"
    enabled_sites: List[str] = ["piratebay", "1337x", "yts"]