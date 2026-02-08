"""
Parser for The Pirate Bay
"""

from typing import List, Optional
from bs4 import BeautifulSoup
from .base_parser import BaseParser
from ..core.models import TorrentResult, SearchFilters


class PirateBayParser(BaseParser):
    """Parser for The Pirate Bay torrent site"""
    
    @property
    def site_name(self) -> str:
        return "piratebay"
    
    @property
    def base_url(self) -> str:
        # Try multiple mirrors as TPB often changes domains
        return "https://thepiratebay.org"  # Also try: tpb.party, piratebay.party
    
    def search(self, query: str, filters: Optional[SearchFilters] = None) -> List[TorrentResult]:
        """Search The Pirate Bay"""
        if filters is None:
            filters = SearchFilters()
        
        # Build search URL using new format
        search_query = query.replace(' ', '+')
        search_url = f"{self.base_url}/search.php?q={search_query}"
        
        try:
            page = self.browser.get(search_url, wait_for='domcontentloaded')
            
            # Wait for content to load
            page.wait_for_timeout(3000)
            
            content = page.content()
            soup = BeautifulSoup(content, 'lxml')
            
            results = []
            
            # NEW: Site now uses li.list-entry structure
            entries = soup.select('li.list-entry')
            
            if not entries:
                # Fallback to old structure
                entries = soup.select('table#searchResult tr')
            
            for entry in entries:
                try:
                    # Extract title - new structure uses span.list-item.item-name
                    title_elem = entry.select_one('span.item-name a')
                    if not title_elem:
                        # Try old structure
                        title_elem = entry.select_one('a.detLink')
                    if not title_elem:
                        continue
                    
                    title = title_elem.text.strip()
                    info_url = self.base_url + title_elem.get('href', '')
                    
                    # Get magnet link - new structure
                    magnet_elem = entry.select_one('a[href^="magnet:"]')
                    if not magnet_elem:
                        continue
                    magnet_link = magnet_elem['href']
                    
                    # Get size - new structure uses span.item-size
                    size = "Unknown"
                    size_elem = entry.select_one('span.item-size')
                    if size_elem:
                        size = size_elem.text.strip()
                    else:
                        # Try old structure
                        desc_elem = entry.select_one('font.detDesc')
                        if desc_elem:
                            desc_text = desc_elem.text
                            if 'Size' in desc_text:
                                parts = desc_text.split(',')
                                if len(parts) > 1:
                                    size_parts = parts[1].strip().split()
                                    if len(size_parts) > 2:
                                        size = f"{size_parts[1]} {size_parts[2]}"
                    
                    # Get seeders and leechers - new structure uses span.item-seed and item-leech
                    seeders = 0
                    leechers = 0
                    
                    seed_elem = entry.select_one('span.item-seed')
                    leech_elem = entry.select_one('span.item-leech')
                    
                    if seed_elem:
                        try:
                            seeders = int(seed_elem.text.strip())
                        except:
                            pass
                    if leech_elem:
                        try:
                            leechers = int(leech_elem.text.strip())
                        except:
                            pass
                    
                    # Fallback to old structure
                    if seeders == 0 and leechers == 0:
                        td_list = entry.find_all('td')
                        if len(td_list) >= 2:
                            try:
                                seeders = int(td_list[-2].text.strip())
                                leechers = int(td_list[-1].text.strip())
                            except:
                                pass
                    
                    # Get category - new structure
                    category = None
                    cat_elem = entry.select_one('span.item-type a')
                    if cat_elem:
                        category = cat_elem.text.strip()
                    
                    # Get uploader
                    uploader = "Anonymous"
                    uploader_elem = entry.select_one('span.item-user a')
                    if uploader_elem:
                        uploader = uploader_elem.text.strip()
                    
                    result = TorrentResult(
                        title=title,
                        magnet_link=magnet_link,
                        size=size,
                        size_bytes=self._parse_size_to_bytes(size),
                        seeders=seeders,
                        leechers=leechers,
                        category=category,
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
            
            page.close()
            
            # Sort results
            if filters.sort_by == "seeders":
                results.sort(key=lambda x: x.seeders, reverse=(filters.order == "desc"))
            elif filters.sort_by == "leechers":
                results.sort(key=lambda x: x.leechers, reverse=(filters.order == "desc"))
            elif filters.sort_by == "size" and all(r.size_bytes for r in results):
                results.sort(key=lambda x: x.size_bytes or 0, reverse=(filters.order == "desc"))
            
            return results
            
        except Exception as e:
            raise Exception(f"PirateBay search failed: {str(e)}")
    
    def extract_magnet(self, page_url: str) -> Optional[str]:
        """Extract magnet link from torrent page"""
        try:
            page = self.browser.get(page_url)
            content = page.content()
            soup = BeautifulSoup(content, 'lxml')
            
            magnet_elem = soup.select_one('a[href^="magnet:"]')
            page.close()
            
            return magnet_elem['href'] if magnet_elem else None
        except:
            return None
    
    def get_categories(self) -> List[str]:
        """Return available categories"""
        return [
            "Audio", "Video", "Applications", 
            "Games", "Porn", "Other"
        ]