"""
Parser for YTS (YIFY Movies)
"""

from typing import List, Optional
from bs4 import BeautifulSoup
from .base_parser import BaseParser
from ..core.models import TorrentResult, SearchFilters


class YTSParser(BaseParser):
    """Parser for YTS torrent site"""
    
    @property
    def site_name(self) -> str:
        return "yts"
    
    @property
    def base_url(self) -> str:
        return "https://yts.bz"
    
    def search(self, query: str, filters: Optional[SearchFilters] = None) -> List[TorrentResult]:
        """Search YTS"""
        if filters is None:
            filters = SearchFilters()
        
        # Build search URL
        search_query = query.replace(' ', '%20')
        search_url = f"{self.base_url}/browse-movies/{search_query}/all/all/0/latest/0/all"
        
        try:
            page = self.browser.get(search_url)
            content = page.content()
            soup = BeautifulSoup(content, 'lxml')
            
            results = []
            movie_divs = soup.select('div.browse-movie-wrap')
            
            for movie_div in movie_divs:
                try:
                    # Get movie title and URL
                    title_elem = movie_div.select_one('a.browse-movie-title')
                    if not title_elem:
                        continue
                    
                    title = title_elem.text.strip()
                    info_url = title_elem['href']
                    
                    # Get year
                    year_elem = movie_div.select_one('div.browse-movie-year')
                    year = year_elem.text.strip() if year_elem else ""
                    
                    # Get quality info
                    quality_elem = movie_div.select_one('div.browse-movie-tags')
                    quality = quality_elem.text.strip() if quality_elem else None
                    
                    # Visit detail page to get torrents
                    movie_results = self._parse_movie_page(info_url, title, year, quality, filters)
                    results.extend(movie_results)
                    
                    if len(results) >= filters.max_results:
                        break
                        
                except Exception as e:
                    continue
            
            page.close()
            return results[:filters.max_results]
            
        except Exception as e:
            raise Exception(f"YTS search failed: {str(e)}")
    
    def _parse_movie_page(self, url: str, title: str, year: str, 
                          quality: Optional[str], filters: SearchFilters) -> List[TorrentResult]:
        """Parse individual movie page for torrent links"""
        results = []
        
        try:
            page = self.browser.get(url)
            content = page.content()
            soup = BeautifulSoup(content, 'lxml')
            
            # Find all download links
            torrent_links = soup.select('a.download-torrent')
            
            for link in torrent_links:
                try:
                    magnet_link = link.get('href', '')
                    if not magnet_link.startswith('magnet:'):
                        continue
                    
                    # Get quality from parent
                    parent = link.find_parent('p')
                    if parent:
                        quality_text = parent.select_one('span')
                        if quality_text:
                            torrent_quality = quality_text.text.strip()
                        else:
                            torrent_quality = quality
                    else:
                        torrent_quality = quality
                    
                    # Get size
                    size_elem = parent.find('p', class_='quality-size') if parent else None
                    size = size_elem.text.strip() if size_elem else "Unknown"
                    
                    # Get seeders/leechers from technical specs
                    seeds_elem = soup.select_one('span#seeders')
                    peers_elem = soup.select_one('span#peers')
                    seeders = int(seeds_elem.text.replace(',', '')) if seeds_elem else 10
                    leechers = int(peers_elem.text.replace(',', '')) if peers_elem else 5
                    
                    full_title = f"{title} ({year}) [{torrent_quality}]" if year else f"{title} [{torrent_quality}]"
                    
                    result = TorrentResult(
                        title=full_title,
                        magnet_link=magnet_link,
                        size=size,
                        size_bytes=self._parse_size_to_bytes(size),
                        seeders=seeders,
                        leechers=leechers,
                        quality=torrent_quality,
                        category="Movies",
                        source_site=self.site_name,
                        info_url=url
                    )
                    
                    if result.seeders >= filters.min_seeders:
                        results.append(result)
                        
                except Exception as e:
                    continue
            
            page.close()
            
        except Exception as e:
            pass
        
        return results
    
    def extract_magnet(self, page_url: str) -> Optional[str]:
        """Extract magnet link from torrent page"""
        try:
            page = self.browser.get(page_url)
            content = page.content()
            soup = BeautifulSoup(content, 'lxml')
            
            magnet_elem = soup.select_one('a.download-torrent[href^="magnet:"]')
            page.close()
            
            return magnet_elem['href'] if magnet_elem else None
        except:
            return None
    
    def get_categories(self) -> List[str]:
        """Return available categories"""
        return ["Movies"]