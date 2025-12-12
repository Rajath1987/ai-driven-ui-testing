"""Web page crawler to discover all pages on a website."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin, urlparse
import time
from bs4 import BeautifulSoup
import requests

class PageCrawler:
    """Crawls website to discover all pages."""
    
    def __init__(self, driver, base_url, max_pages=50):
        """Initialize the crawler."""
        self.driver = driver
        self.base_url = base_url.rstrip('/')
        self.max_pages = max_pages
        self.visited_urls = set()
        self.discovered_urls = set()
        self.domain = urlparse(base_url).netloc
    
    def is_valid_url(self, url):
        """Check if URL is valid and belongs to the same domain."""
        parsed = urlparse(url)
        return (
            parsed.scheme in ['http', 'https'] and
            parsed.netloc == self.domain and
            not any(ext in url.lower() for ext in ['.pdf', '.jpg', '.png', '.gif', '.zip', '.exe', '.doc'])
        )
    
    def extract_links(self, url):
        """Extract all links from a page."""
        links = set()
        try:
            self.driver.get(url)
            time.sleep(2)  # Wait for dynamic content
            
            # Get all anchor tags
            elements = self.driver.find_elements(By.TAG_NAME, 'a')
            
            for element in elements:
                try:
                    href = element.get_attribute('href')
                    if href:
                        absolute_url = urljoin(url, href)
                        # Remove fragments and query params for deduplication
                        clean_url = absolute_url.split('#')[0].split('?')[0]
                        
                        if self.is_valid_url(clean_url):
                            links.add(clean_url)
                except Exception as e:
                    continue
            
            return links
        except Exception as e:
            print(f"Error extracting links from {url}: {e}")
            return links
    
    def crawl(self):
        """Crawl the website and discover all pages."""
        print(f"Starting crawl of {self.base_url}")
        to_visit = {self.base_url}
        
        while to_visit and len(self.visited_urls) < self.max_pages:
            url = to_visit.pop()
            
            if url in self.visited_urls:
                continue
            
            print(f"Crawling ({len(self.visited_urls) + 1}/{self.max_pages}): {url}")
            self.visited_urls.add(url)
            self.discovered_urls.add(url)
            
            # Extract links from this page
            links = self.extract_links(url)
            
            # Add new links to visit
            for link in links:
                if link not in self.visited_urls:
                    to_visit.add(link)
        
        print(f"Crawl complete. Discovered {len(self.discovered_urls)} pages.")
        return sorted(list(self.discovered_urls))
    
    def get_common_pages(self):
        """Get common pages that likely exist on most websites."""
        common_paths = [
            '/',
            '/about',
            '/about-us',
            '/contact',
            '/contact-us',
            '/products',
            '/services',
            '/pricing',
            '/faq',
            '/help',
            '/support',
            '/blog',
            '/news',
            '/careers',
            '/team',
            '/privacy',
            '/terms',
            '/login',
            '/register',
            '/signup',
        ]
        
        urls = []
        for path in common_paths:
            url = urljoin(self.base_url, path)
            try:
                response = requests.head(url, timeout=5, allow_redirects=True)
                if response.status_code == 200:
                    urls.append(url)
            except:
                pass
        
        return urls
