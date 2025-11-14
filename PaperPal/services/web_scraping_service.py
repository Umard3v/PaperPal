"""
Web scraping service for digital libraries using BeautifulSoup and Selenium
"""

import os
import time
import logging
import requests
from typing import List, Dict, Optional
from urllib.parse import urljoin, quote_plus
import re

# Try to import web scraping libraries
SCRAPING_LIBRARIES = []

try:
    from bs4 import BeautifulSoup
    import lxml
    SCRAPING_LIBRARIES.append('BeautifulSoup')
except ImportError:
    BeautifulSoup = None

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    SCRAPING_LIBRARIES.append('Selenium')
except ImportError:
    webdriver = None

logger = logging.getLogger(__name__)

if not SCRAPING_LIBRARIES:
    logger.warning("No web scraping libraries available. Install BeautifulSoup4 and Selenium for web scraping.")
else:
    logger.info(f"Available scraping libraries: {', '.join(SCRAPING_LIBRARIES)}")


class WebScrapingService:
    """Service for scraping research papers from digital libraries"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.rate_limit_delay = 2.0  # seconds between requests
        self.last_request_time = 0
    
    def _rate_limit(self):
        """Implement rate limiting to be respectful to websites"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - elapsed)
        self.last_request_time = time.time()
    
    def scrape_acm_digital_library(self, query: str, max_results: int = 10) -> List[Dict]:
        """Scrape ACM Digital Library using BeautifulSoup"""
        if 'BeautifulSoup' not in SCRAPING_LIBRARIES:
            logger.error("BeautifulSoup not available for ACM scraping")
            return []
        
        self._rate_limit()
        
        search_url = "https://dl.acm.org/action/doSearch"
        params = {
            'AllField': query,
            'pageSize': min(max_results, 50),
            'startPage': 0
        }
        
        try:
            response = self.session.get(search_url, params=params, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            papers = []
            
            # Find article containers
            article_containers = soup.find_all('div', class_='issue-item')
            
            for article in article_containers[:max_results]:
                paper = self._extract_acm_paper_data(article)
                if paper:
                    papers.append(paper)
            
            logger.info(f"Scraped {len(papers)} papers from ACM Digital Library")
            return papers
            
        except requests.RequestException as e:
            logger.error(f"Error scraping ACM Digital Library: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error in ACM scraping: {e}")
            return []
    
    def _extract_acm_paper_data(self, article_element) -> Optional[Dict]:
        """Extract paper data from ACM article element"""
        try:
            # Extract title
            title_elem = article_element.find('h5', class_='issue-item__title')
            if not title_elem:
                return None
            
            title = title_elem.get_text(strip=True)
            
            # Extract authors
            authors = []
            author_elements = article_element.find_all('a', href=re.compile(r'/profile/'))
            for author_elem in author_elements:
                author_name = author_elem.get_text(strip=True)
                if author_name:
                    authors.append(author_name)
            
            # Extract DOI and URL
            doi = ""
            url = ""
            doi_elem = article_element.find('a', href=re.compile(r'doi.org'))
            if doi_elem:
                href = doi_elem.get('href', '')
                if 'doi.org' in href:
                    doi = href.split('doi.org/')[-1]
                    url = href
            
            # Extract abstract/snippet
            abstract = ""
            abstract_elem = article_element.find('div', class_='issue-item__abstract')
            if abstract_elem:
                abstract = abstract_elem.get_text(strip=True)
            
            # Extract publication info
            pub_info = {}
            pub_elem = article_element.find('div', class_='issue-item__detail')
            if pub_elem:
                pub_text = pub_elem.get_text(strip=True)
                # Try to extract year
                year_match = re.search(r'\\b(19|20)\\d{2}\\b', pub_text)
                if year_match:
                    pub_info['year'] = int(year_match.group())
                
                # Extract journal/conference
                pub_info['venue'] = pub_text
            
            return {
                'title': title,
                'authors': authors,
                'abstract': abstract,
                'doi': doi,
                'url': url,
                'publication_year': pub_info.get('year'),
                'journal': pub_info.get('venue', ''),
                'source_library': 'ACM Digital Library',
                'keywords': []
            }
            
        except Exception as e:
            logger.error(f"Error extracting ACM paper data: {e}")
            return None
    
    def scrape_springer_link(self, query: str, max_results: int = 10) -> List[Dict]:
        """Scrape SpringerLink using BeautifulSoup"""
        if 'BeautifulSoup' not in SCRAPING_LIBRARIES:
            logger.error("BeautifulSoup not available for Springer scraping")
            return []
        
        self._rate_limit()
        
        search_url = "https://link.springer.com/search"
        params = {
            'query': query,
            'facet-content-type': 'Article',
            'showAll': 'false'
        }
        
        try:
            response = self.session.get(search_url, params=params, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            papers = []
            
            # Find article containers
            article_containers = soup.find_all('article', class_='c-card')
            
            for article in article_containers[:max_results]:
                paper = self._extract_springer_paper_data(article)
                if paper:
                    papers.append(paper)
            
            logger.info(f"Scraped {len(papers)} papers from SpringerLink")
            return papers
            
        except requests.RequestException as e:
            logger.error(f"Error scraping SpringerLink: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error in Springer scraping: {e}")
            return []
    
    def _extract_springer_paper_data(self, article_element) -> Optional[Dict]:
        """Extract paper data from Springer article element"""
        try:
            # Extract title
            title_elem = article_element.find('h3', class_='c-card__title')
            if not title_elem:
                return None
            
            title_link = title_elem.find('a')
            title = title_link.get_text(strip=True) if title_link else title_elem.get_text(strip=True)
            
            # Extract URL
            url = ""
            if title_link:
                href = title_link.get('href', '')
                if href:
                    url = urljoin('https://link.springer.com', href)
            
            # Extract authors
            authors = []
            author_elem = article_element.find('p', class_='c-card__authors')
            if author_elem:
                author_text = author_elem.get_text(strip=True)
                # Split authors by common separators
                authors = [a.strip() for a in re.split(r'[,;&]', author_text) if a.strip()]
            
            # Extract abstract
            abstract = ""
            abstract_elem = article_element.find('p', class_='c-card__summary')
            if abstract_elem:
                abstract = abstract_elem.get_text(strip=True)
            
            # Extract publication info
            pub_info = {}
            pub_elem = article_element.find('p', class_='c-card__meta')
            if pub_elem:
                pub_text = pub_elem.get_text(strip=True)
                # Try to extract year
                year_match = re.search(r'\\b(19|20)\\d{2}\\b', pub_text)
                if year_match:
                    pub_info['year'] = int(year_match.group())
                
                pub_info['venue'] = pub_text
            
            return {
                'title': title,
                'authors': authors,
                'abstract': abstract,
                'doi': '',  # Would need additional parsing
                'url': url,
                'publication_year': pub_info.get('year'),
                'journal': pub_info.get('venue', ''),
                'source_library': 'SpringerLink',
                'keywords': []
            }
            
        except Exception as e:
            logger.error(f"Error extracting Springer paper data: {e}")
            return None
    
    def scrape_with_selenium(self, url: str, search_query: str = None) -> List[Dict]:
        """Scrape dynamic content using Selenium (for JavaScript-heavy sites)"""
        if 'Selenium' not in SCRAPING_LIBRARIES:
            logger.error("Selenium not available for dynamic scraping")
            return []
        
        # Configure Chrome options
        chrome_options = Options()
        chrome_options.add_argument('--headless')  # Run in background
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        
        driver = None
        try:
            # Initialize webdriver
            driver = webdriver.Chrome(options=chrome_options)
            driver.implicitly_wait(10)
            
            # Navigate to the URL
            driver.get(url)
            
            # Wait for the page to load
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # If search query provided, perform search
            if search_query:
                self._perform_search_with_selenium(driver, search_query)
            
            # Extract data from the loaded page
            papers = self._extract_papers_from_selenium_page(driver)
            
            logger.info(f"Scraped {len(papers)} papers using Selenium")
            return papers
            
        except TimeoutException:
            logger.error("Timeout waiting for page to load")
            return []
        except Exception as e:
            logger.error(f"Error in Selenium scraping: {e}")
            return []
        finally:
            if driver:
                driver.quit()
    
    def _perform_search_with_selenium(self, driver, search_query: str):
        """Perform search using Selenium"""
        try:
            # Look for common search input selectors
            search_selectors = [
                'input[type="search"]',
                'input[name*="search"]',
                'input[id*="search"]',
                'input[placeholder*="search"]',
                '.search-input',
                '#search-input'
            ]
            
            search_input = None
            for selector in search_selectors:
                try:
                    search_input = driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if search_input:
                search_input.clear()
                search_input.send_keys(search_query)
                
                # Look for search button
                search_button_selectors = [
                    'button[type="submit"]',
                    'input[type="submit"]',
                    '.search-button',
                    '#search-button',
                    'button:contains("Search")'
                ]
                
                for selector in search_button_selectors:
                    try:
                        search_button = driver.find_element(By.CSS_SELECTOR, selector)
                        search_button.click()
                        break
                    except NoSuchElementException:
                        continue
                
                # Wait for results to load
                time.sleep(3)
                
        except Exception as e:
            logger.error(f"Error performing search with Selenium: {e}")
    
    def _extract_papers_from_selenium_page(self, driver) -> List[Dict]:
        """Extract paper data from Selenium-loaded page"""
        papers = []
        
        try:
            # Get page source and parse with BeautifulSoup
            if BeautifulSoup:
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                
                # Generic extraction - this would need to be customized per site
                # Look for common paper container patterns
                paper_selectors = [
                    '.search-result',
                    '.paper-item',
                    '.article-item',
                    '.result-item',
                    'article',
                    '.content-item'
                ]
                
                for selector in paper_selectors:
                    elements = soup.select(selector)
                    if elements:
                        for element in elements[:10]:  # Limit results
                            paper = self._extract_generic_paper_data(element)
                            if paper:
                                papers.append(paper)
                        break
                        
        except Exception as e:
            logger.error(f"Error extracting papers from Selenium page: {e}")
        
        return papers
    
    def _extract_generic_paper_data(self, element) -> Optional[Dict]:
        """Generic paper data extraction for unknown sites"""
        try:
            # Try to find title
            title = ""
            title_selectors = ['h1', 'h2', 'h3', '.title', '[class*="title"]']
            for selector in title_selectors:
                title_elem = element.select_one(selector)
                if title_elem and title_elem.get_text(strip=True):
                    title = title_elem.get_text(strip=True)
                    break
            
            if not title:
                return None
            
            # Try to find authors
            authors = []
            author_selectors = ['.author', '[class*="author"]', '.contributor']
            for selector in author_selectors:
                author_elems = element.select(selector)
                for elem in author_elems:
                    author_text = elem.get_text(strip=True)
                    if author_text:
                        authors.append(author_text)
            
            # Try to find abstract
            abstract = ""
            abstract_selectors = ['.abstract', '[class*="abstract"]', '.summary', '.description']
            for selector in abstract_selectors:
                abstract_elem = element.select_one(selector)
                if abstract_elem:
                    abstract = abstract_elem.get_text(strip=True)
                    break
            
            # Try to find URL
            url = ""
            link_elem = element.select_one('a[href]')
            if link_elem:
                url = link_elem.get('href', '')
            
            return {
                'title': title,
                'authors': authors,
                'abstract': abstract,
                'doi': '',
                'url': url,
                'publication_year': None,
                'journal': '',
                'source_library': 'Web Scraping',
                'keywords': []
            }
            
        except Exception as e:
            logger.error(f"Error in generic paper extraction: {e}")
            return None


class ScrapingManager:
    """Manager for coordinating different scraping services"""
    
    def __init__(self):
        self.scraper = WebScrapingService()
        
        # Define available scrapers
        self.scrapers = {
            'acm': self.scraper.scrape_acm_digital_library,
            'springer': self.scraper.scrape_springer_link,
            'selenium': self.scraper.scrape_with_selenium
        }
    
    def get_available_scrapers(self) -> Dict[str, str]:
        """Get available scraping services"""
        available = {}
        
        if 'BeautifulSoup' in SCRAPING_LIBRARIES:
            available.update({
                'acm': 'ACM Digital Library',
                'springer': 'SpringerLink'
            })
        
        if 'Selenium' in SCRAPING_LIBRARIES:
            available['selenium'] = 'Dynamic Content Scraping'
        
        return available
    
    def scrape_multiple_sources(self, query: str, sources: List[str], max_results_per_source: int = 10) -> List[Dict]:
        """Scrape papers from multiple sources"""
        all_papers = []
        
        for source in sources:
            if source in self.scrapers:
                try:
                    logger.info(f"Scraping {source} for query: {query}")
                    
                    if source == 'selenium':
                        # For Selenium, we'd need specific URLs
                        continue
                    else:
                        papers = self.scrapers[source](query, max_results_per_source)
                        all_papers.extend(papers)
                        
                except Exception as e:
                    logger.error(f"Error scraping {source}: {e}")
                    continue
            else:
                logger.warning(f"Scraper {source} not available")
        
        # Remove duplicates based on title
        seen_titles = set()
        unique_papers = []
        
        for paper in all_papers:
            title_lower = paper['title'].lower().strip()
            if title_lower not in seen_titles:
                seen_titles.add(title_lower)
                unique_papers.append(paper)
        
        logger.info(f"Scraped {len(unique_papers)} unique papers from {len(sources)} sources")
        return unique_papers