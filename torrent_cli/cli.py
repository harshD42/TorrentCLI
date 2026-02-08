"""
Main CLI interface using Click
"""

import sys
import click
from pathlib import Path
from typing import List
from .core import Orchestrator, SearchFilters, CacheManager
from .utils import OutputFormatter, load_config
from .torrent import TorrentClient


# Load configuration
CONFIG = load_config()

# Version info
__version__ = "1.0.0"


@click.group()
@click.version_option(version=__version__, prog_name="torrent-cli")
@click.pass_context
def cli(ctx):
    """
    Torrent CLI - Professional torrent search and download tool
    
    Search across multiple torrent sites with a single command.
    """
    ctx.ensure_object(dict)


@cli.command()
@click.argument('query', type=str)
@click.option('--sites', '-s', multiple=True, 
              help='Sites to search (piratebay, 1337x, yts). Can be specified multiple times.')
@click.option('--all-sites', '-a', is_flag=True, 
              help='Search all available sites')
@click.option('--limit', '-l', default=20, type=int, 
              help='Maximum number of results to display (default: 20)')
@click.option('--min-seeds', '-m', default=0, type=int, 
              help='Minimum number of seeders (default: 0)')
@click.option('--sort-by', '-S', 
              type=click.Choice(['seeders', 'leechers', 'size', 'date']),
              default='seeders',
              help='Sort results by field (default: seeders)')
@click.option('--order', '-o', 
              type=click.Choice(['asc', 'desc']),
              default='desc',
              help='Sort order (default: desc)')
@click.option('--format', '-f',
              type=click.Choice(['table', 'json', 'csv', 'magnet']),
              default='table',
              help='Output format (default: table)')
@click.option('--output', '-O', type=click.Path(),
              help='Save output to file')
@click.option('--no-cache', is_flag=True,
              help='Disable cache for this search')
@click.option('--verbose', '-v', is_flag=True,
              help='Show detailed progress information')
def search(query, sites, all_sites, limit, min_seeds, sort_by, order, 
          format, output, no_cache, verbose):
    """
    Search for torrents across multiple sites
    
    Example:
        torrent-cli search "ubuntu" --sites piratebay --limit 10
        
        torrent-cli search "movies" --all-sites --min-seeds 50
        
        torrent-cli search "python" -s 1337x -s yts --format json -O results.json
    """
    # Initialize output formatter
    formatter = OutputFormatter(color_enabled=CONFIG['output'].get('color_enabled', True))
    
    # Determine which sites to search
    if all_sites:
        search_sites = CONFIG.get('sites', ['piratebay', '1337x', 'yts'])
    elif sites:
        search_sites = list(sites)
    else:
        # Default to enabled sites from config
        search_sites = CONFIG.get('sites', ['piratebay', '1337x', 'yts'])
    
    # Validate limit
    if limit > 100:
        formatter.print_warning("Limit capped at 100 results")
        limit = 100
    
    # Create search filters
    filters = SearchFilters(
        min_seeders=min_seeds,
        max_results=limit,
        sort_by=sort_by,
        order=order
    )
    
    # Initialize cache
    cache_config = CONFIG.get('cache', {})
    cache = CacheManager(
        ttl=cache_config.get('ttl', 3600),
        enabled=cache_config.get('enabled', True) and not no_cache
    )
    
    try:
        # Show search info
        if verbose:
            formatter.print_info(f"Searching for: '{query}'")
            formatter.print_info(f"Sites: {', '.join(search_sites)}")
            formatter.print_info(f"Min seeders: {min_seeds}")
        
        # Perform search
        with Orchestrator(cache, request_delay=CONFIG['search'].get('request_delay', 2)) as orch:
            results = orch.search(
                query=query,
                sites=search_sites,
                filters=filters,
                use_cache=not no_cache,
                verbose=verbose
            )
        
        # Format and output results
        if not results:
            formatter.print_warning("No results found")
            return
        
        if format == 'table':
            formatter.format_table(results, title=f"Search Results for '{query}'")
        elif format == 'json':
            output_text = formatter.format_json(results)
            if output:
                Path(output).write_text(output_text)
                formatter.print_success(f"Results saved to {output}")
            else:
                click.echo(output_text)
        elif format == 'csv':
            output_text = formatter.format_csv(results)
            if output:
                Path(output).write_text(output_text)
                formatter.print_success(f"Results saved to {output}")
            else:
                click.echo(output_text)
        elif format == 'magnet':
            output_text = formatter.format_magnet_list(results)
            if output:
                Path(output).write_text(output_text)
                formatter.print_success(f"Magnet links saved to {output}")
            else:
                click.echo(output_text)
        
    except Exception as e:
        formatter.print_error(str(e))
        sys.exit(1)
    finally:
        cache.close()


@cli.command()
@click.argument('query', type=str)
@click.option('--sites', '-s', multiple=True,
              help='Sites to search')
@click.option('--all-sites', '-a', is_flag=True,
              help='Search all available sites')
@click.option('--index', '-i', type=int,
              help='Download specific result by index number')
@click.option('--top', '-t', type=int,
              help='Download top N results')
@click.option('--min-seeds', '-m', default=10, type=int,
              help='Minimum seeders (default: 10)')
@click.option('--client', '-c',
              type=click.Choice(['default', 'transmission', 'qbittorrent', 'deluge']),
              default='default',
              help='Torrent client to use (default: system default)')
@click.option('--save-magnets', type=click.Path(),
              help='Save magnet links to file instead of opening')
@click.option('--verbose', '-v', is_flag=True,
              help='Show detailed information')
def download(query, sites, all_sites, index, top, min_seeds, client, save_magnets, verbose):
    """
    Search and download torrents
    
    Example:
        torrent-cli download "ubuntu iso" --top 1
        
        torrent-cli download "movies" --index 3 --client transmission
        
        torrent-cli download "series" --top 5 --save-magnets magnets.txt
    """
    formatter = OutputFormatter()
    
    # Determine sites
    if all_sites:
        search_sites = CONFIG.get('sites', ['piratebay', '1337x', 'yts'])
    elif sites:
        search_sites = list(sites)
    else:
        search_sites = CONFIG.get('sites', ['piratebay', '1337x', 'yts'])
    
    # Create filters
    filters = SearchFilters(
        min_seeders=min_seeds,
        max_results=50,  # Get more results for selection
        sort_by='seeders',
        order='desc'
    )
    
    # Initialize cache
    cache = CacheManager(enabled=True)
    
    try:
        # Search
        if verbose:
            formatter.print_info(f"Searching for: '{query}'")
        
        with Orchestrator(cache, request_delay=2) as orch:
            results = orch.search(query, search_sites, filters, verbose=verbose)
        
        if not results:
            formatter.print_warning("No results found")
            return
        
        # Determine which torrents to download
        to_download = []
        if index:
            if 1 <= index <= len(results):
                to_download = [results[index - 1]]
            else:
                formatter.print_error(f"Index {index} out of range (1-{len(results)})")
                return
        elif top:
            to_download = results[:min(top, len(results))]
        else:
            # Show results and ask for selection
            formatter.format_table(results[:20], title=f"Search Results for '{query}'")
            formatter.print_info("Use --index N or --top N to download")
            return
        
        # Save to file or open in client
        if save_magnets:
            magnets = [r.magnet_link for r in to_download]
            Path(save_magnets).write_text('\n'.join(magnets))
            formatter.print_success(f"Saved {len(magnets)} magnet link(s) to {save_magnets}")
        else:
            # Add to torrent client
            formatter.print_info(f"Adding {len(to_download)} torrent(s) to {client}...")
            success, failed = TorrentClient.bulk_add(
                [r.magnet_link for r in to_download],
                method=client
            )
            formatter.print_success(f"Successfully added: {success}")
            if failed > 0:
                formatter.print_warning(f"Failed: {failed}")
        
    except Exception as e:
        formatter.print_error(str(e))
        sys.exit(1)
    finally:
        cache.close()


@cli.command()
@click.option('--clear-cache', is_flag=True,
              help='Clear all cached search results')
@click.option('--show-sites', is_flag=True,
              help='Show available torrent sites')
@click.option('--show-config', is_flag=True,
              help='Show current configuration')
def config(clear_cache, show_sites, show_config):
    """
    Configuration and maintenance commands
    
    Example:
        torrent-cli config --clear-cache
        
        torrent-cli config --show-sites
        
        torrent-cli config --show-config
    """
    formatter = OutputFormatter()
    
    if clear_cache:
        cache = CacheManager(enabled=True)
        cache.clear()
        cache.close()
        formatter.print_success("Cache cleared successfully")
    
    if show_sites:
        from .parsers.registry import ParserRegistry
        from .core.browser import BrowserManager
        
        browser = BrowserManager(headless=True)
        registry = ParserRegistry(browser)
        sites = registry.get_available_sites()
        
        formatter.print_info("Available torrent sites:")
        for site in sites:
            click.echo(f"  - {site}")
    
    if show_config:
        import yaml
        formatter.print_info("Current configuration:")
        click.echo(yaml.dump(CONFIG, default_flow_style=False))


@cli.command()
@click.argument('result_number', type=int)
@click.argument('query', type=str)
@click.option('--sites', '-s', multiple=True)
def details(result_number, query, sites):
    """
    Show detailed information for a specific search result
    
    Example:
        torrent-cli details 1 "ubuntu"
    """
    formatter = OutputFormatter()
    
    # Determine sites
    search_sites = list(sites) if sites else CONFIG.get('sites', ['piratebay', '1337x', 'yts'])
    
    # Search
    filters = SearchFilters(max_results=50)
    cache = CacheManager(enabled=True)
    
    try:
        with Orchestrator(cache) as orch:
            results = orch.search(query, search_sites, filters)
        
        if not results:
            formatter.print_warning("No results found")
            return
        
        if result_number < 1 or result_number > len(results):
            formatter.print_error(f"Invalid result number. Range: 1-{len(results)}")
            return
        
        result = results[result_number - 1]
        formatter.print_detailed(result, result_number)
        
    except Exception as e:
        formatter.print_error(str(e))
        sys.exit(1)
    finally:
        cache.close()


if __name__ == '__main__':
    cli()