"""
Torrent client integration
"""

import webbrowser
import subprocess
import platform
from typing import List, Optional
from pathlib import Path


class TorrentClient:
    """Handles torrent client integration"""
    
    @staticmethod
    def open_magnet(magnet_link: str, method: str = "default") -> bool:
        """
        Open magnet link with specified method
        
        Args:
            magnet_link: Magnet URI
            method: Opening method (default, transmission, qbittorrent, deluge)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if method == "default":
                return TorrentClient._open_with_default(magnet_link)
            elif method == "transmission":
                return TorrentClient._open_with_transmission(magnet_link)
            elif method == "qbittorrent":
                return TorrentClient._open_with_qbittorrent(magnet_link)
            elif method == "deluge":
                return TorrentClient._open_with_deluge(magnet_link)
            else:
                return False
        except Exception:
            return False
    
    @staticmethod
    def _open_with_default(magnet_link: str) -> bool:
        """Open magnet with system default handler"""
        try:
            webbrowser.open(magnet_link)
            return True
        except:
            return False
    
    @staticmethod
    def _open_with_transmission(magnet_link: str, 
                               host: str = "localhost",
                               port: int = 9091,
                               username: str = "",
                               password: str = "") -> bool:
        """Add torrent to Transmission via RPC"""
        try:
            import transmission_rpc
            
            client = transmission_rpc.Client(
                host=host,
                port=port,
                username=username if username else None,
                password=password if password else None
            )
            
            client.add_torrent(magnet_link)
            return True
        except ImportError:
            # Fallback to CLI if RPC not available
            try:
                subprocess.run(['transmission-remote', '-a', magnet_link], 
                             check=True, capture_output=True)
                return True
            except:
                return False
        except Exception:
            return False
    
    @staticmethod
    def _open_with_qbittorrent(magnet_link: str) -> bool:
        """Open magnet with qBittorrent"""
        try:
            if platform.system() == "Windows":
                subprocess.Popen(['qbittorrent', magnet_link])
            elif platform.system() == "Darwin":  # macOS
                subprocess.Popen(['open', '-a', 'qBittorrent', magnet_link])
            else:  # Linux
                subprocess.Popen(['qbittorrent', magnet_link])
            return True
        except:
            return False
    
    @staticmethod
    def _open_with_deluge(magnet_link: str) -> bool:
        """Open magnet with Deluge"""
        try:
            subprocess.Popen(['deluge', magnet_link])
            return True
        except:
            return False
    
    @staticmethod
    def save_magnet_file(magnet_link: str, filepath: str) -> bool:
        """Save magnet link to a .magnet file"""
        try:
            with open(filepath, 'w') as f:
                f.write(magnet_link)
            return True
        except:
            return False
    
    @staticmethod
    def bulk_add(magnet_links: List[str], method: str = "default") -> tuple:
        """
        Add multiple magnets
        
        Returns:
            Tuple of (successful_count, failed_count)
        """
        success = 0
        failed = 0
        
        for magnet in magnet_links:
            if TorrentClient.open_magnet(magnet, method):
                success += 1
            else:
                failed += 1
        
        return success, failed