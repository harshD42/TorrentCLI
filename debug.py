#!/usr/bin/env python3
"""
Headless debug for 1337x (WSL-safe)
"""

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from pathlib import Path
import json
import time

def debug_1337x():
    print("="*70)
    print("DEBUGGING 1337x (HEADLESS)")
    print("="*70)
    
    url = "https://1337xx.to/search/ubuntu/1/"
    
    print(f"\n1. Testing URL: {url}")
    print("-"*70)
    
    with sync_playwright() as p:
        print("Launching headless browser...")
        browser = p.chromium.launch(headless=True)
        
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        page = context.new_page()
        
        print("Navigating to 1337x...")
        try:
            response = page.goto(url, wait_until='domcontentloaded', timeout=30000)
            print(f"✓ Response status: {response.status}")
        except Exception as e:
            print(f"✗ Navigation failed: {e}")
            browser.close()
            return
        
        # Wait for content
        print("Waiting for page to load...")
        page.wait_for_timeout(3000)
        
        # Get content
        content = page.content()
        
        # Save HTML
        html_file = "debug_1337x_headless.html"
        Path(html_file).write_text(content, encoding='utf-8')
        print(f"✓ Saved HTML to: {html_file}")
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(content, 'lxml')
        
        print("\n2. Checking for blocking...")
        print("-"*70)
        
        content_lower = content.lower()
        issues = []
        
        if 'cloudflare' in content_lower:
            issues.append("Cloudflare detected")
        if 'captcha' in content_lower:
            issues.append("CAPTCHA detected")
        if '503' in content or 'service unavailable' in content_lower:
            issues.append("503 Service Unavailable")
        if 'access denied' in content_lower:
            issues.append("Access Denied")
        
        if issues:
            print("✗ Issues found:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("✓ No blocking detected")
        
        print("\n3. Testing selectors...")
        print("-"*70)
        
        # Test all possible selectors
        selectors = {
            'table.table-list tbody tr': soup.select('table.table-list tbody tr'),
            'table.table-list tr': soup.select('table.table-list tr'),
            'table tbody tr': soup.select('table tbody tr'),
            'table tr': soup.select('table tr'),
            'div.table-list': soup.select('div.table-list'),
            'div.table-list-wrap': soup.select('div.table-list-wrap'),
            'tbody tr': soup.select('tbody tr'),
            'tr': soup.select('tr'),
        }
        
        working_selectors = {}
        for selector, elements in selectors.items():
            count = len(elements)
            if count > 0:
                print(f"  {selector}: {count} elements")
                working_selectors[selector] = count
        
        if not working_selectors:
            print("✗ No elements found with any selector!")
        else:
            best_selector = max(working_selectors, key=working_selectors.get)
            print(f"\n✓ Best selector: {best_selector} ({working_selectors[best_selector]} elements)")
        
        print("\n4. Looking for magnet links...")
        print("-"*70)
        
        magnets = soup.select('a[href^="magnet:"]')
        print(f"  Direct magnet links: {len(magnets)}")
        
        # Check for torrent detail links
        detail_links = soup.select('a[href*="/torrent/"]')
        print(f"  Detail page links: {len(detail_links)}")
        
        if len(magnets) > 0:
            print(f"✓ Found {len(magnets)} magnet links directly")
            print(f"  Sample: {magnets[0].get('href', '')[:80]}...")
        elif len(detail_links) > 0:
            print(f"⚠ No direct magnets, but {len(detail_links)} detail links found")
            print("  Site requires visiting detail pages for magnets")
        else:
            print("✗ No magnet links or detail links found")
        
        print("\n5. Analyzing table structure...")
        print("-"*70)
        
        # Get the best selector results
        if working_selectors:
            rows = soup.select(best_selector)
            if rows and len(rows) > 0:
                # Analyze first real row (skip header if exists)
                sample_row = rows[1] if len(rows) > 1 and rows[0].find('th') else rows[0]
                
                print("First row structure:")
                print(f"  Tag: {sample_row.name}")
                print(f"  Classes: {sample_row.get('class', [])}")
                
                # Find all cells
                cells = sample_row.find_all(['td', 'th'])
                print(f"  Cells: {len(cells)}")
                
                for i, cell in enumerate(cells):
                    text = cell.text.strip()[:50]
                    classes = cell.get('class', [])
                    print(f"    Cell {i}: {text}")
                    if classes:
                        print(f"      Classes: {' '.join(classes)}")
                    
                    # Check for links in this cell
                    links = cell.find_all('a')
                    if links:
                        for link in links:
                            href = link.get('href', '')
                            link_text = link.text.strip()[:30]
                            print(f"      Link: {link_text} -> {href[:50]}")
                
                # Save row HTML
                Path("debug_1337x_sample_row.html").write_text(str(sample_row), encoding='utf-8')
                print("\n✓ Saved sample row HTML to: debug_1337x_sample_row.html")
        
        print("\n6. Looking for specific field patterns...")
        print("-"*70)
        
        # Look for seeders/leechers patterns
        field_selectors = {
            'seeds (coll-2)': soup.select('td.coll-2'),
            'leeches (coll-3)': soup.select('td.coll-3'),
            'size (coll-4)': soup.select('td.coll-4'),
            'date (coll-date)': soup.select('td.coll-date'),
            'name (coll-1)': soup.select('td.coll-1'),
            'name (name)': soup.select('td.name'),
        }
        
        found_fields = {}
        for field_name, elements in field_selectors.items():
            if elements:
                sample = elements[0].text.strip()[:30]
                print(f"  {field_name}: {len(elements)} found")
                print(f"    Sample: {sample}")
                found_fields[field_name] = elements
        
        print("\n7. Extracting sample data...")
        print("-"*70)
        
        if working_selectors and found_fields:
            rows = soup.select(best_selector)
            sample_results = []
            
            for row in rows[:3]:  # First 3 results
                try:
                    # Try to extract title
                    title_elem = (row.select_one('td.coll-1 a:nth-of-type(2)') or
                                 row.select_one('td.name a') or
                                 row.select_one('a[href*="/torrent/"]'))
                    
                    if not title_elem:
                        continue
                    
                    title = title_elem.text.strip()
                    info_url = title_elem.get('href', '')
                    
                    # Seeds
                    seed_elem = row.select_one('td.coll-2')
                    seeds = seed_elem.text.strip() if seed_elem else "0"
                    
                    # Leeches
                    leech_elem = row.select_one('td.coll-3')
                    leeches = leech_elem.text.strip() if leech_elem else "0"
                    
                    # Size
                    size_elem = row.select_one('td.coll-4')
                    size = size_elem.text.strip() if size_elem else "Unknown"
                    
                    sample_results.append({
                        'title': title,
                        'seeds': seeds,
                        'leeches': leeches,
                        'size': size,
                        'info_url': info_url
                    })
                    
                except Exception as e:
                    continue
            
            if sample_results:
                print("✓ Successfully extracted sample results:")
                for i, result in enumerate(sample_results, 1):
                    print(f"\n  Result {i}:")
                    print(f"    Title: {result['title'][:60]}")
                    print(f"    Seeds: {result['seeds']} | Leeches: {result['leeches']}")
                    print(f"    Size: {result['size']}")
                    print(f"    Info URL: {result['info_url'][:60]}")
                
                # Save results
                Path("debug_1337x_results.json").write_text(
                    json.dumps(sample_results, indent=2),
                    encoding='utf-8'
                )
                print("\n✓ Saved results to: debug_1337x_results.json")
            else:
                print("✗ Could not extract any results")
        
        browser.close()
        
        print("\n" + "="*70)
        print("DIAGNOSIS SUMMARY")
        print("="*70)
        
        if not issues and working_selectors and found_fields:
            print("\n✓ 1337x appears to be working!")
            print(f"\nRecommended selector: {best_selector}")
            print("\nExtraction pattern:")
            print("  - Title: td.coll-1 a:nth-of-type(2)")
            print("  - Seeds: td.coll-2")
            print("  - Leeches: td.coll-3")
            print("  - Size: td.coll-4")
            print("\nNote: Magnet links require visiting detail pages")
        elif issues:
            print("\n✗ Site is being blocked")
            print("Issues:", ', '.join(issues))
        elif not working_selectors:
            print("\n✗ Could not find any results")
            print("Check debug_1337x_headless.html for page content")
        else:
            print("\n⚠ Partial success - some elements found but extraction failed")
            print("Check saved files for more details")
        
        print("\n" + "="*70)

if __name__ == "__main__":
    debug_1337x()