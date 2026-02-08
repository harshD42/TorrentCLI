"""
Helper utility functions
"""

import yaml
from pathlib import Path
from typing import Dict, Any


def load_config(config_path: str = None) -> Dict[str, Any]:
    """Load configuration from YAML file"""
    if config_path is None:
        # Try default locations
        config_locations = [
            Path('config/settings.yaml'),
            Path.home() / '.config/torrent-cli/settings.yaml',
            Path(__file__).parent.parent.parent / 'config/settings.yaml'
        ]
        
        for location in config_locations:
            if location.exists():
                config_path = str(location)
                break
    
    if config_path and Path(config_path).exists():
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    # Return default config if no file found
    return {
        'browser': {'headless': True, 'timeout': 30000},
        'cache': {'enabled': True, 'ttl': 3600},
        'search': {'default_limit': 20, 'request_delay': 2},
        'output': {'default_format': 'table', 'color_enabled': True},
        'sites': ['piratebay', '1337x', 'yts']
    }


def format_size(bytes_size: int) -> str:
    """Convert bytes to human-readable format"""
    if bytes_size is None:
        return "Unknown"
    
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    
    return f"{bytes_size:.2f} PB"


def sanitize_filename(filename: str) -> str:
    """Remove invalid characters from filename"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename.strip()


def truncate_string(text: str, max_length: int = 50) -> str:
    """Truncate string with ellipsis if too long"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."