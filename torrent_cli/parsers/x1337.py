"""
Parser for 1337x using cloudscraper (bypasses Cloudflare automatically)
"""

from typing import List, Optional
from bs4 import BeautifulSoup
import cloudscraper
from .base_parser import BaseParser
from ..core.models import TorrentResult, SearchFilters


class X1337Parser(BaseParser):
    """Parser for 1337x using cloudscraper for Cloudflare bypass"""
    
    def __init__(self, browser_manager):
        super().__init__(browser_manager)
        # Create cloudscraper session
        self.scraper = cloudscraper.create_scraper(
            browser={
                'browser': 'chrome',
                'platform': 'windows',
                'mobile': False
            }
        )
    
    @property
    def site_name(self) -> str:
        return "1337x"
    
    @property
    def base_url(self) -> str:
        return "https://1337xx.to"
    
    def search(self, query: str, filters: Optional[SearchFilters] = None) -> List[TorrentResult]:
        """Search 1337x using cloudscraper"""
        if filters is None:
            filters = SearchFilters()
        
        # Build search URL
        search_query = query.replace(' ', '+')
        search_url = f"{self.base_url}/search/{search_query}/1/"
        
        try:
            # Use cloudscraper instead of browser
            response = self.scraper.get(search_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            results = []
            rows = soup.select('table.table-list tbody tr')
            
            for row in rows:
                try:
                    # Extract title and URL
                    title_elem = row.select_one('td.coll-1 a:nth-of-type(2)')
                    if not title_elem:
                        continue
                    
                    title = title_elem.text.strip()
                    info_path = title_elem['href']
                    info_url = self.base_url + info_path
                    
                    # Get seeders and leechers
                    seeders_elem = row.select_one('td.coll-2')
                    leechers_elem = row.select_one('td.coll-3')
                    seeders = int(seeders_elem.text.replace(',', '')) if seeders_elem else 0
                    leechers = int(leechers_elem.text.replace(',', '')) if leechers_elem else 0
                    
                    # Get size
                    size_elem = row.select_one('td.coll-4')
                    size = size_elem.text.strip() if size_elem else "Unknown"
                    
                    # Get uploader
                    uploader_elem = row.select_one('td.coll-5 a')
                    uploader = uploader_elem.text if uploader_elem else "Unknown"
                    
                    # Extract magnet from info page
                    magnet_link = self.extract_magnet(info_url)
                    if not magnet_link:
                        continue
                    
                    result = TorrentResult(
                        title=title,
                        magnet_link=magnet_link,
                        size=size,
                        size_bytes=self._parse_size_to_bytes(size),
                        seeders=seeders,
                        leechers=leechers,
                        uploader=uploader,
                        source_site=self.site_name,
                        info_url=info_url
                    )
                    
                    # Apply filters
                    if result.seeders >= filters.min_seeders:
                        results.append(result)
                    
                    if len(results) >= filters.max_results:
                        break
                        
                except Exception as e:
                    continue
            
            # Sort results
            if filters.sort_by == "seeders":
                results.sort(key=lambda x: x.seeders, reverse=(filters.order == "desc"))
            elif filters.sort_by == "leechers":
                results.sort(key=lambda x: x.leechers, reverse=(filters.order == "desc"))
            elif filters.sort_by == "size" and all(r.size_bytes for r in results):
                results.sort(key=lambda x: x.size_bytes or 0, reverse=(filters.order == "desc"))
            
            return results
            
        except Exception as e:
            raise Exception(f"1337x search failed: {str(e)}")
    
    def extract_magnet(self, page_url: str) -> Optional[str]:
        """Extract magnet link from torrent page using cloudscraper"""
        try:
            response = self.scraper.get(page_url, timeout=30)
            soup = BeautifulSoup(response.text, 'lxml')
            
            # Find magnet link
            magnet_elem = soup.select_one('a[href^="magnet:"]')
            
            return magnet_elem['href'] if magnet_elem else None
        except:
            return None
    
    def get_categories(self) -> List[str]:
        """Return available categories"""
        return [
            "Movies", "TV", "Games", "Music",
            "Apps", "Documentaries", "Anime", "Other"
        ]