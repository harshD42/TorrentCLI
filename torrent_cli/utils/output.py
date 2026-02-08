"""
Output formatting for search results
"""

import json
import csv
from io import StringIO
from typing import List
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from ..core.models import TorrentResult


class OutputFormatter:
    """Handles formatting and display of search results"""
    
    def __init__(self, color_enabled: bool = True):
        self.console = Console(color_system="auto" if color_enabled else None)
    
    def format_table(self, results: List[TorrentResult], title: str = "Search Results"):
        """Display results as a rich table"""
        if not results:
            self.console.print("[yellow]No results found.[/yellow]")
            return
        
        table = Table(title=title, show_header=True, header_style="bold magenta")
        
        # Define columns
        table.add_column("#", style="dim", width=4)
        table.add_column("Title", style="cyan", no_wrap=False, max_width=50)
        table.add_column("Size", justify="right", style="green", width=10)
        table.add_column("Seeds", justify="right", style="bold green", width=7)
        table.add_column("Leech", justify="right", style="red", width=7)
        table.add_column("Source", style="blue", width=10)
        table.add_column("Quality", style="yellow", width=10)
        
        # Add rows
        for idx, result in enumerate(results, 1):
            # Color-code seeders
            if result.seeders > 100:
                seed_style = "bold green"
            elif result.seeders > 10:
                seed_style = "green"
            else:
                seed_style = "yellow"
            
            quality = result.quality or "-"
            
            table.add_row(
                str(idx),
                result.title,
                result.size,
                f"[{seed_style}]{result.seeders}[/{seed_style}]",
                str(result.leechers),
                result.source_site,
                quality
            )
        
        self.console.print(table)
        self.console.print(f"\n[bold]Total results:[/bold] {len(results)}")
    
    def format_json(self, results: List[TorrentResult]) -> str:
        """Format results as JSON"""
        data = [result.model_dump(exclude_none=True) for result in results]
        return json.dumps(data, indent=2)
    
    def format_csv(self, results: List[TorrentResult]) -> str:
        """Format results as CSV"""
        if not results:
            return ""
        
        output = StringIO()
        fieldnames = ['title', 'size', 'seeders', 'leechers', 'source_site', 
                     'quality', 'magnet_link', 'info_url']
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        for result in results:
            writer.writerow({
                'title': result.title,
                'size': result.size,
                'seeders': result.seeders,
                'leechers': result.leechers,
                'source_site': result.source_site,
                'quality': result.quality or '',
                'magnet_link': result.magnet_link,
                'info_url': result.info_url or ''
            })
        
        return output.getvalue()
    
    def format_magnet_list(self, results: List[TorrentResult]) -> str:
        """Format results as plain magnet link list"""
        return '\n'.join([result.magnet_link for result in results])
    
    def print_detailed(self, result: TorrentResult, index: int = None):
        """Print detailed information for a single result"""
        title = f"Result #{index}" if index else "Torrent Details"
        
        panel_content = f"""[bold cyan]Title:[/bold cyan] {result.title}
[bold green]Size:[/bold green] {result.size}
[bold]Seeders:[/bold] [green]{result.seeders}[/green] | [bold]Leechers:[/bold] [red]{result.leechers}[/red]
[bold blue]Source:[/bold blue] {result.source_site}
[bold]Health Score:[/bold] {result.health_score():.1f}/100"""
        
        if result.quality:
            panel_content += f"\n[bold yellow]Quality:[/bold yellow] {result.quality}"
        if result.category:
            panel_content += f"\n[bold]Category:[/bold] {result.category}"
        if result.uploader:
            panel_content += f"\n[bold]Uploader:[/bold] {result.uploader}"
        if result.upload_date:
            panel_content += f"\n[bold]Uploaded:[/bold] {result.upload_date}"
        
        panel_content += f"\n\n[bold]Magnet Link:[/bold]\n[dim]{result.magnet_link[:100]}...[/dim]"
        
        if result.info_url:
            panel_content += f"\n\n[bold]Info URL:[/bold] {result.info_url}"
        
        panel = Panel(panel_content, title=title, border_style="blue")
        self.console.print(panel)
    
    def print_error(self, message: str):
        """Print error message"""
        self.console.print(f"[bold red]Error:[/bold red] {message}")
    
    def print_success(self, message: str):
        """Print success message"""
        self.console.print(f"[bold green]✓[/bold green] {message}")
    
    def print_warning(self, message: str):
        """Print warning message"""
        self.console.print(f"[bold yellow]⚠[/bold yellow] {message}")
    
    def print_info(self, message: str):
        """Print info message"""
        self.console.print(f"[bold blue]ℹ[/bold blue] {message}")