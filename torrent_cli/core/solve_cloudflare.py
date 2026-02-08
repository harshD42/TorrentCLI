#!/usr/bin/env python3
"""
Manual Cloudflare challenge solver
Opens a browser window where YOU solve the challenge, then saves cookies
"""

import sys
import time
from playwright.sync_api import sync_playwright
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from torrent_cli.core.cookie_manager import CookieManager


def solve_cloudflare_for_site(site_name: str, url: str):
    """
    Opens browser for manual Cloudflare solving
    """
    print("="*70)
    print(f"MANUAL CLOUDFLARE SOLVER - {site_name.upper()}")
    print("="*70)
    print()
    print("A browser window will open.")
    print("YOU need to:")
    print("  1. Complete the Cloudflare challenge (checkbox/puzzle)")
    print("  2. Wait until you see the search page")
    print("  3. Come back here and press Enter")
    print()
    print("The cookies will be saved and reused automatically.")
    print()
    input("Press Enter to open browser...")
    
    cookie_manager = CookieManager()
    
    with sync_playwright() as p:
        # Launch VISIBLE browser
        browser = p.chromium.launch(
            headless=False,  # Must be visible for manual solving
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        page = context.new_page()
        
        print(f"\nNavigating to: {url}")
        page.goto(url, wait_until='domcontentloaded', timeout=60000)
        
        print("\n" + "="*70)
        print("SOLVE THE CHALLENGE IN THE BROWSER WINDOW")
        print("="*70)
        print()
        print("Instructions:")
        print("  1. Look at the browser window that just opened")
        print("  2. Complete any Cloudflare challenge (checkbox/puzzle)")
        print("  3. Wait until you see actual content (search results)")
        print("  4. Come back here and press Enter")
        print()
        print("Take your time - the browser will stay open.")
        print()
        
        # Wait for user to solve
        input("Press Enter after completing the challenge...")
        
        # Give a moment for final page load
        time.sleep(20)
        
        # Check if successful
        current_url = page.url
        content = page.content().lower()
        
        if 'cloudflare' in content and ('challenge' in content or 'verify' in content):
            print("\n⚠ Warning: Still on Cloudflare challenge page!")
            print("Make sure the challenge is completed and page has loaded.")
            retry = input("\nTry again? (y/n): ")
            if retry.lower() == 'y':
                input("\nPress Enter after challenge is complete...")
                time.sleep(2)
                content = page.content().lower()
        
        # Save cookies
        print("\nSaving cookies...")
        cookies = context.cookies()
        
        if cookies:
            cookie_manager.save_cookies(site_name, cookies)
            print(f"✓ Saved {len(cookies)} cookies for {site_name}")
            
            # Verify cookies work
            print("\nVerifying cookies work...")
            
            # Close and reopen with cookies
            page.close()
            context.close()
            
            # Test with cookies
            test_context = browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            test_context.add_cookies(cookies)
            test_page = test_context.new_page()
            test_page.goto(url, wait_until='domcontentloaded', timeout=30000)
            time.sleep(2)
            
            test_content = test_page.content().lower()
            if 'cloudflare' in test_content and 'challenge' in test_content:
                print("✗ Cookies didn't work - may need to try again")
            else:
                print("✓ Cookies verified! They work!")
            
            test_page.close()
            test_context.close()
        else:
            print("✗ No cookies found!")
        
        browser.close()
        
        print("\n" + "="*70)
        print("DONE")
        print("="*70)
        print()
        if cookies:
            print("✓ Cookies saved successfully!")
            print(f"  Location: {cookie_manager.get_cookie_file(site_name)}")
            print()
            print("These cookies will be used automatically by the CLI.")
            print("If they expire, just run this script again.")
            print()
            print("Test it:")
            print(f"  torrent-cli search 'ubuntu' --sites {site_name}")
        else:
            print("✗ Failed to save cookies")
            print("Try running the script again")


def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║         MANUAL CLOUDFLARE CHALLENGE SOLVER                   ║
╚══════════════════════════════════════════════════════════════╝

This opens a real browser window where YOU complete the Cloudflare
challenge manually. The cookies are then saved and reused automatically.

You only need to do this once per site (or when cookies expire).
    """)
    
    print("\nWhich site do you want to solve for?")
    print("  1. 1337x")
    print("  2. YTS")
    print("  3. PirateBay")
    print()
    
    choice = input("Enter number (1-3): ").strip()
    
    sites = {
        '1': ('1337x', 'https://1337x.to/search/ubuntu/1/'),
        '2': ('yts', 'https://yts.mx/browse-movies/ubuntu/all/all/0/latest/0/all'),
        '3': ('piratebay', 'https://thepiratebay.org/search.php?q=ubuntu'),
    }
    
    if choice in sites:
        site_name, url = sites[choice]
        solve_cloudflare_for_site(site_name, url)
    else:
        print("Invalid choice")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nCancelled by user")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()