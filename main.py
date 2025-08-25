from typing import Set, List
from urllib.parse import urljoin, urlparse
import re
import requests
from bs4 import BeautifulSoup


class WebCrawler:
    """A web crawler that searches for pages containing references to cats."""
    
    def __init__(self, start_url: str, base_url: str):
        """Initialize the crawler with starting and base URLs.
        
        Args:
            start_url: The URL to start crawling from
            base_url: The base URL for resolving relative links
        """
        self.start_url = start_url
        self.base_url = base_url
        self.cat_pages: Set[str] = set()
        self.seen_pages: Set[str] = {start_url}
        self.cat_pattern = re.compile(r"\bcat(?:s)?\b", re.IGNORECASE)
    
    def crawl(self) -> Set[str]:
        """Start crawling from the initial URL and return pages containing cats.
        
        Returns:
            Set of URLs that contain references to cats
        """
        urls_to_visit = [self.start_url]
        
        while urls_to_visit:
            current_url = urls_to_visit.pop(0)
            print(f"Visiting: {current_url}")
            
            try:
                soup = self._fetch_page(current_url)
                if soup:
                    self._find_cat_references(soup, current_url)
                    new_urls = self._extract_urls(soup)
                    urls_to_visit.extend(new_urls)
            except (requests.RequestException, ValueError, ConnectionError) as e:
                print(f"Error processing {current_url}: {e}")
                continue
        
        return self.cat_pages
    
    def _fetch_page(self, url: str) -> BeautifulSoup:
        """Fetch and parse a web page.
        
        Args:
            url: The URL to fetch
            
        Returns:
            BeautifulSoup object of the parsed page
            
        Raises:
            requests.RequestException: If the HTTP request fails
        """
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return BeautifulSoup(response.text, 'html.parser')
    
    def _find_cat_references(self, soup: BeautifulSoup, url: str) -> None:
        """Check if the page contains cat references and add to cat_pages if found.
        
        Args:
            soup: BeautifulSoup object of the page
            url: URL of the page being checked
        """
        text = soup.get_text()
        if self.cat_pattern.search(text):
            self.cat_pages.add(url)
    
    def _extract_urls(self, soup: BeautifulSoup) -> List[str]:
        """Extract new URLs from the page that haven't been seen before.
        
        Args:
            soup: BeautifulSoup object of the page
            
        Returns:
            List of new URLs to visit
        """
        new_urls = []
        
        for link in soup.find_all('a', href=True):
            href = link.get('href')
            if not href:
                continue
                
            # Resolve relative URLs properly
            full_url = urljoin(self.base_url, href)
            
            # Only process URLs from the same domain and that we haven't seen
            if (self._is_same_domain(full_url) and 
                full_url not in self.seen_pages):
                new_urls.append(full_url)
                self.seen_pages.add(full_url)
        
        return new_urls
    
    def _is_same_domain(self, url: str) -> bool:
        """Check if the URL is from the same domain as the base URL.
        
        Args:
            url: URL to check
            
        Returns:
            True if same domain, False otherwise
        """
        try:
            base_domain = urlparse(self.base_url).netloc
            url_domain = urlparse(url).netloc
            return base_domain == url_domain
        except (ValueError, AttributeError):
            return False


def main():
    """Main function to run the web crawler."""
    START_URL = "https://morepablo.com/no_robots/crawler/start.html"
    BASE_URL = "https://morepablo.com"
    
    crawler = WebCrawler(START_URL, BASE_URL)
    cat_pages = crawler.crawl()
    
    print(f"\nFound {len(cat_pages)} pages with cat references:")
    for page in sorted(cat_pages):
        print(f"  - {page}")


if __name__ == "__main__":
    main()
