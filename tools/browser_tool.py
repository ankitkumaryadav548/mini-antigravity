from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import re

def scrape_url(url, headless=True):
    """
    Opens a URL using Playwright (Chromium) and extracts text content and links.
    Can be run headlessly or with a visible browser.
    """
    try:
        with sync_playwright() as p:
            # Launch chromium browser
            browser = p.chromium.launch(headless=headless)
            page = browser.new_page()
            
            # Set user agent to avoid bot detection
            page.set_extra_http_headers({
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            })
            
            # Navigate to URL
            page.goto(url, timeout=20000, wait_until="load")
            
            # Extract page content
            content = page.content()
            title = page.title()
            
            # Scrape details
            soup = BeautifulSoup(content, 'html.parser')
            
            # Decompose headers, footers, scripts, styles to get core article text
            for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
                element.decompose()
                
            text_raw = soup.get_text(separator='\n')
            
            # Clean up whitespace
            lines = [line.strip() for line in text_raw.splitlines() if line.strip()]
            cleaned_text = '\n'.join(lines)
            
            # Keep first 12000 characters to prevent context window explosion
            trimmed_text = cleaned_text[:12000]
            
            # Collect high-quality links (absolute URLs)
            links = []
            for a in soup.find_all('a', href=True):
                href = a['href']
                text = a.get_text().strip()
                if href.startswith('http') and len(text) > 2:
                    links.append({"text": text, "url": href})
                    if len(links) >= 15:
                        break
            
            browser.close()
            return {
                "title": title,
                "text": trimmed_text,
                "links": links
            }
    except Exception as e:
        return {
            "title": "Error",
            "text": f"Playwright Scraping Error: {str(e)}",
            "links": []
        }
