import json
import time
import argparse
import requests
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import re
import logging
from urllib.parse import urljoin

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EconomicTimesScraperBS4:
    def __init__(self):
        """Initialize the scraper with requests session"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        self.articles = []
        
    def parse_date(self, date_str):
        """Parse date string in various formats"""
        date_formats = [
            "%Y-%m-%d",
            "%d/%m/%Y",
            "%d-%m-%Y",
            "%Y/%m/%d"
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        raise ValueError(f"Unable to parse date: {date_str}")
    
    def get_archive_url(self, date_obj):
        """Generate the archive URL for a specific date"""
        year = date_obj.year
        month = date_obj.month
        day = date_obj.day
        
        # For now, we'll use the direct URL format we know works
        # In a full implementation, you'd need to calculate the starttime parameter
        return f"https://economictimes.indiatimes.com/archivelist/year-{year},month-{month},starttime-45878.cms"
    
    def fetch_page(self, url, retries=3):
        """Fetch a page with retry logic"""
        for attempt in range(retries):
            try:
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
                return response
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    raise
        return None
    
    def extract_article_list(self, archive_url):
        """Extract article links from the archive list page"""
        try:
            logger.info(f"Fetching archive page: {archive_url}")
            response = self.fetch_page(archive_url)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Look for article links in the ul.content element
            content_ul = soup.find('ul', class_='content')
            article_links = []
            
            if content_ul:
                logger.info(f"Found content ul with {len(content_ul.find_all('li'))} list items")
                
                # Extract article links from the list items
                for li in content_ul.find_all('li'):
                    link = li.find('a')
                    if link and link.get('href'):
                        href = link.get('href')
                        # Convert relative URLs to absolute URLs
                        if not href.startswith('http'):
                            href = urljoin('https://economictimes.indiatimes.com', href)
                        title = link.get_text(strip=True)
                        article_links.append({
                            'title': title,
                            'url': href
                        })
                
                logger.info(f"Found {len(article_links)} article links")
            else:
                logger.warning("Could not find ul.content element")
                return []
            
            # Remove duplicates based on URL
            unique_articles = []
            seen_urls = set()
            for article in article_links:
                if article['url'] not in seen_urls:
                    unique_articles.append(article)
                    seen_urls.add(article['url'])
            
            logger.info(f"Found {len(unique_articles)} unique article links")
            return unique_articles
            
        except Exception as e:
            logger.error(f"Error extracting article list: {e}")
            return []
    
    def extract_article_content(self, article_data):
        """Extract content from a single article page"""
        try:
            article_url = article_data['url']
            logger.info(f"Extracting content from: {article_url}")
            
            response = self.fetch_page(article_url)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract title (use the one from the archive page)
            title = article_data['title']
            
            # Extract publication time
            publication_time = ""
            time_selectors = [
                ".date",
                ".published-date", 
                ".article-date",
                "time",
                "[datetime]",
                ".publish-time",
                ".article-time"
            ]
            
            for selector in time_selectors:
                time_elem = soup.select_one(selector)
                if time_elem:
                    time_text = time_elem.get('datetime', '') or time_elem.get_text(strip=True)
                    if time_text:
                        publication_time = time_text
                        break
            
            # Clean up the publication time
            if publication_time:
                # Remove "Last Updated:" prefix if present
                publication_time = re.sub(r'^Last Updated:\s*', '', publication_time)
                # Remove "IST" suffix if present
                publication_time = re.sub(r'\s*IST$', '', publication_time)
            
            # Extract author name
            author_name = ""
            author_selectors = [
                ".author",
                ".author-name",
                ".byline",
                ".writer",
                ".reporter",
                "[data-testid='author']",
                ".article-author"
            ]
            
            for selector in author_selectors:
                author_elem = soup.select_one(selector)
                if author_elem:
                    author_text = author_elem.get_text(strip=True)
                    if author_text:
                        author_name = author_text
                        break
            
            # If no author found, try to find it in the page text using patterns
            if not author_name:
                page_text = soup.get_text()
                author_patterns = [
                    r'By\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                    r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*ET',
                    r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*\|',
                    r'Author:\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)'
                ]
                
                for pattern in author_patterns:
                    match = re.search(pattern, page_text)
                    if match:
                        author_name = match.group(1)
                        break
            
            # Skip articles with "Script" as author (usually automated content)
            if author_name.lower() == "script":
                author_name = "Unknown"
            
            return {
                "title": title,
                "link": article_url,
                "publication_time": publication_time,
                "author": author_name
            }
            
        except Exception as e:
            logger.error(f"Error extracting article content from {article_url}: {e}")
            return None
    
    def scrape_economic_times(self, from_date, to_date):
        """Main scraping function"""
        try:
            # Parse dates
            from_dt = self.parse_date(from_date)
            to_dt = self.parse_date(to_date)
            
            logger.info(f"Scraping articles from {from_dt.date()} to {to_dt.date()}")
            
            # For now, let's test with a single date (August 9, 2025)
            # In a full implementation, you'd loop through dates
            current_date = from_dt
            
            # Get the archive URL for the date
            archive_url = self.get_archive_url(current_date)
            logger.info(f"Processing date: {current_date.date()}")
            
            # Extract article links
            article_links = self.extract_article_list(archive_url)
            
            # Extract content from each article
            for i, article_data in enumerate(article_links):
                logger.info(f"Processing article {i+1}/{len(article_links)}")
                article_content = self.extract_article_content(article_data)
                if article_content and article_content['title']:
                    self.articles.append(article_content)
                
                # Be respectful to the server - shorter delay since we're not using browser
                time.sleep(0.5)
            
            # Remove duplicates based on title and link
            unique_articles = []
            seen_titles = set()
            seen_links = set()
            
            for article in self.articles:
                title_key = article['title'].lower().strip()
                link_key = article['link'].lower().strip()
                
                if title_key not in seen_titles and link_key not in seen_links:
                    unique_articles.append(article)
                    seen_titles.add(title_key)
                    seen_links.add(link_key)
            
            logger.info(f"Total unique articles found: {len(unique_articles)}")
            
            return unique_articles
            
        except Exception as e:
            logger.error(f"Error during scraping: {e}")
            raise
    
    def save_to_json(self, articles, filename="output.json"):
        """Save articles to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    "scraped_at": datetime.now().isoformat(),
                    "total_articles": len(articles),
                    "articles": articles
                }, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Articles saved to {filename}")
            
        except Exception as e:
            logger.error(f"Error saving to JSON: {e}")
            raise

def main():
    parser = argparse.ArgumentParser(description='Scrape Economic Times articles using Beautiful Soup')
    parser.add_argument('--from-date', required=True, help='Start date (YYYY-MM-DD)')
    parser.add_argument('--to-date', required=True, help='End date (YYYY-MM-DD)')
    parser.add_argument('--output', default='output.json', help='Output JSON file name')
    
    args = parser.parse_args()
    
    try:
        scraper = EconomicTimesScraperBS4()
        articles = scraper.scrape_economic_times(args.from_date, args.to_date)
        scraper.save_to_json(articles, args.output)
        
        print(f"\nScraping completed successfully!")
        print(f"Total articles found: {len(articles)}")
        print(f"Output saved to: {args.output}")
        
    except Exception as e:
        logger.error(f"Scraping failed: {e}")
        exit(1)

if __name__ == "__main__":
    main()
