# Torrent CLI

A professional command-line tool for searching and downloading torrents from multiple popular torrent sites.

## Features

- **Multi-Site Search**: Search across The Pirate Bay, 1337x, and YTS simultaneously
- **Smart Caching**: Built-in caching system to reduce redundant requests
- **Multiple Output Formats**: Table, JSON, CSV, or plain magnet links
- **Torrent Client Integration**: Direct integration with Transmission, qBittorrent, and Deluge
- **Advanced Filtering**: Filter by seeders, size, category, and more
- **Headless Browser**: Bypasses Cloudflare and anti-bot protection
- **Beautiful CLI**: Rich terminal output with colors and progress bars

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Install from Source

```bash
# Clone the repository
git clone <repository-url>
cd torrent-cli

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Install the package
pip install -e .
```

## Quick Start

### Basic Search

```bash
# Search across all sites
torrent-cli search "ubuntu iso"

# Search specific site
torrent-cli search "movies" --sites piratebay

# Search multiple sites
torrent-cli search "music" -s piratebay -s 1337x

# Search with filters
torrent-cli search "games" --min-seeds 50 --limit 10
```

### Download Torrents

```bash
# Download top result
torrent-cli download "ubuntu iso" --top 1

# Download specific result by index
torrent-cli download "movies" --index 3

# Save magnet links to file
torrent-cli download "series" --top 5 --save-magnets magnets.txt

# Use specific torrent client
torrent-cli download "music" --top 1 --client transmission
```

### Advanced Options

```bash
# Output as JSON
torrent-cli search "python" --format json --output results.json

# Output as CSV
torrent-cli search "books" --format csv --output books.csv

# Just get magnet links
torrent-cli search "data" --format magnet

# Disable cache for fresh results
torrent-cli search "news" --no-cache

# Verbose output with progress
torrent-cli search "software" --verbose
```

### View Details

```bash
# Show detailed info for result #5
torrent-cli details 5 "movies"
```

### Configuration

```bash
# Show available sites
torrent-cli config --show-sites

# Show current configuration
torrent-cli config --show-config

# Clear cache
torrent-cli config --clear-cache
```

## Command Reference

### `search` Command

Search for torrents across multiple sites.

**Options:**
- `--sites, -s`: Specify sites to search (can be used multiple times)
- `--all-sites, -a`: Search all available sites
- `--limit, -l`: Maximum results to display (default: 20, max: 100)
- `--min-seeds, -m`: Minimum number of seeders (default: 0)
- `--sort-by, -S`: Sort by field (seeders, leechers, size, date)
- `--order, -o`: Sort order (asc, desc)
- `--format, -f`: Output format (table, json, csv, magnet)
- `--output, -O`: Save output to file
- `--no-cache`: Disable cache
- `--verbose, -v`: Show detailed progress

### `download` Command

Search and download torrents directly.

**Options:**
- `--sites, -s`: Specify sites to search
- `--all-sites, -a`: Search all sites
- `--index, -i`: Download specific result by index
- `--top, -t`: Download top N results
- `--min-seeds, -m`: Minimum seeders (default: 10)
- `--client, -c`: Torrent client (default, transmission, qbittorrent, deluge)
- `--save-magnets`: Save magnet links to file
- `--verbose, -v`: Verbose output

### `details` Command

Show detailed information for a specific search result.

**Usage:**
```bash
torrent-cli details <result_number> <query> [--sites SITES]
```

### `config` Command

Configuration and maintenance.

**Options:**
- `--clear-cache`: Clear all cached results
- `--show-sites`: List available sites
- `--show-config`: Display current configuration

## Configuration File

Edit `config/settings.yaml` to customize default behavior:

```yaml
browser:
  headless: true
  timeout: 30000

cache:
  enabled: true
  ttl: 3600

search:
  default_limit: 20
  request_delay: 2

output:
  default_format: "table"
  color_enabled: true

sites:
  - piratebay
  - 1337x
  - yts
```

## Supported Sites

- **The Pirate Bay** (piratebay)
- **1337x** (1337x)
- **YTS** (yts) - Movies only

## Examples

### Search for Ubuntu ISO

```bash
torrent-cli search "ubuntu 22.04" --sites piratebay --limit 5
```

### Download Top 3 Movies

```bash
torrent-cli download "action movies 2024" --sites yts --top 3 --min-seeds 100
```

### Export Search Results

```bash
torrent-cli search "documentaries" --all-sites --format json --output docs.json
```

### Get Magnet Links Only

```bash
torrent-cli search "linux" --format magnet --output magnets.txt
```

## Legal Disclaimer

This tool is for educational purposes only. Users are responsible for ensuring they comply with their local laws regarding torrent downloads. Only download content you have the legal right to access. The developers assume no liability for misuse.

## Troubleshooting

**Browser Installation Issues:**
```bash
playwright install chromium
```

**Cache Issues:**
```bash
torrent-cli config --clear-cache
```

**Module Not Found:**
```bash
pip install -e .
```

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.