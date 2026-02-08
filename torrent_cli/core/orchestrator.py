"""
Orchestrator for coordinating multi-site searches
"""

import time
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from .models import TorrentResult, SearchFilters
from .browser import BrowserManager
from .cache import CacheManager
from ..parsers.registry import ParserRegistry


class Orchestrator:
    """Coordinates searches across multiple torrent sites"""
    
    def __init__(self, cache_manager: CacheManager, request_delay: int = 2):
        self.cache = cache_manager
        self.request_delay = request_delay
        self.browser_manager: Optional[BrowserManager] = None
        self.registry: Optional[ParserRegistry] = None
    
    def __enter__(self):
        """Context manager entry"""
        self.browser_manager = BrowserManager(headless=True)
        self.browser_manager.start()
        self.registry = ParserRegistry(self.browser_manager)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        if self.browser_manager:
            self.browser_manager.close()
    
    def search(self, query: str, sites: List[str], 
               filters: Optional[SearchFilters] = None,
               use_cache: bool = True,
               verbose: bool = False) -> List[TorrentResult]:
        """
        Search across multiple sites
        
        Args:
            query: Search query string
            sites: List of site names to search
            filters: Optional search filters
            use_cache: Whether to use cached results
            verbose: Show progress information
            
        Returns:
            Combined list of TorrentResult objects
        """
        if filters is None:
            filters = SearchFilters()
        
        all_results = []
        
        if verbose:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            ) as progress:
                task = progress.add_task(f"Searching {len(sites)} site(s)...", total=len(sites))
                
                for site in sites:
                    progress.update(task, description=f"Searching {site}...")
                    results = self._search_site(query, site, filters, use_cache)
                    all_results.extend(results)
                    progress.advance(task)
                    time.sleep(self.request_delay)
        else:
            for site in sites:
                results = self._search_site(query, site, filters, use_cache)
                all_results.extend(results)
                time.sleep(self.request_delay)
        
        # Remove duplicates based on magnet link
        seen_magnets = set()
        unique_results = []
        for result in all_results:
            if result.magnet_link not in seen_magnets:
                seen_magnets.add(result.magnet_link)
                unique_results.append(result)
        
        # Final sort
        if filters.sort_by == "seeders":
            unique_results.sort(key=lambda x: x.seeders, reverse=(filters.order == "desc"))
        elif filters.sort_by == "leechers":
            unique_results.sort(key=lambda x: x.leechers, reverse=(filters.order == "desc"))
        elif filters.sort_by == "size" and all(r.size_bytes for r in unique_results):
            unique_results.sort(key=lambda x: x.size_bytes or 0, reverse=(filters.order == "desc"))
        
        return unique_results[:filters.max_results]
    
    def _search_site(self, query: str, site: str, 
                     filters: SearchFilters, use_cache: bool) -> List[TorrentResult]:
        """Search a single site with caching"""
        # Check cache first
        if use_cache:
            cached = self.cache.get(query, site, filters.model_dump())
            if cached:
                return cached
        
        # Get parser
        parser = self.registry.get_parser(site)
        if not parser:
            return []
        
        try:
            # Perform search
            results = parser.search(query, filters)
            
            # Cache results
            if use_cache and results:
                self.cache.set(query, site, filters.model_dump(), results)
            
            return results
        except Exception as e:
            # Silent fail for individual sites
            return []
    
    def search_parallel(self, query: str, sites: List[str],
                       filters: Optional[SearchFilters] = None,
                       use_cache: bool = True,
                       max_workers: int = 3) -> List[TorrentResult]:
        """
        Search multiple sites in parallel (experimental)
        Note: May be less stable due to browser resource constraints
        """
        if filters is None:
            filters = SearchFilters()
        
        all_results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_site = {
                executor.submit(self._search_site, query, site, filters, use_cache): site
                for site in sites
            }
            
            for future in as_completed(future_to_site):
                try:
                    results = future.result()
                    all_results.extend(results)
                except Exception:
                    pass
        
        # Remove duplicates and sort
        seen_magnets = set()
        unique_results = []
        for result in all_results:
            if result.magnet_link not in seen_magnets:
                seen_magnets.add(result.magnet_link)
                unique_results.append(result)
        
        if filters.sort_by == "seeders":
            unique_results.sort(key=lambda x: x.seeders, reverse=(filters.order == "desc"))
        
        return unique_results[:filters.max_results]