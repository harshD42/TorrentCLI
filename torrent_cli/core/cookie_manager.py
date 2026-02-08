"""
Cookie manager for persisting browser sessions across Cloudflare challenges
"""

import json
from pathlib import Path
from typing import List, Dict, Optional


class CookieManager:
    """Manages persistent cookies for bypassing Cloudflare"""
    
    def __init__(self, cookie_dir: str = ".cache/torrent_cli/cookies"):
        self.cookie_dir = Path.home() / cookie_dir
        self.cookie_dir.mkdir(parents=True, exist_ok=True)
    
    def get_cookie_file(self, site_name: str) -> Path:
        """Get cookie file path for a site"""
        return self.cookie_dir / f"{site_name}_cookies.json"
    
    def save_cookies(self, site_name: str, cookies: List[Dict]):
        """Save cookies for a site"""
        cookie_file = self.get_cookie_file(site_name)
        with open(cookie_file, 'w') as f:
            json.dump(cookies, f, indent=2)
        print(f"✓ Saved cookies to: {cookie_file}")
    
    def load_cookies(self, site_name: str) -> Optional[List[Dict]]:
        """Load cookies for a site"""
        cookie_file = self.get_cookie_file(site_name)
        if not cookie_file.exists():
            return None
        
        try:
            with open(cookie_file, 'r') as f:
                cookies = json.load(f)
            return cookies
        except Exception as e:
            print(f"Warning: Could not load cookies: {e}")
            return None
    
    def has_cookies(self, site_name: str) -> bool:
        """Check if cookies exist for a site"""
        return self.get_cookie_file(site_name).exists()
    
    def delete_cookies(self, site_name: str):
        """Delete cookies for a site"""
        cookie_file = self.get_cookie_file(site_name)
        if cookie_file.exists():
            cookie_file.unlink()
            print(f"✓ Deleted cookies for {site_name}")
    
    def list_sites_with_cookies(self) -> List[str]:
        """List all sites with saved cookies"""
        cookie_files = self.cookie_dir.glob("*_cookies.json")
        return [f.stem.replace('_cookies', '') for f in cookie_files]