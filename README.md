# Economic Times Scraper

A Python script that scrapes articles from the Economic Times of India website within a specified date range using Beautiful Soup and requests.

## Features

- **Fast scraping** using Beautiful Soup and requests (no browser overhead)
- Scrapes articles from archive pages for specific dates
- Extracts article title, URL, publication time, and author name
- Removes duplicate articles
- Saves results to JSON format
- Handles various article layouts and date formats
- Respectful scraping with delays between requests
- Retry logic with exponential backoff

## Prerequisites

1. **Python 3.7+**
2. **Required packages** (see requirements.txt)

## Installation

1. Clone or download this repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

```bash
python economic_times_scraper_bs4.py --from-date 2025-08-09 --to-date 2025-08-09
```

### Advanced Usage

```bash
# Specify custom output file
python economic_times_scraper_bs4.py --from-date 2025-08-09 --to-date 2025-08-09 --output my_articles.json

# Scrape a date range
python economic_times_scraper_bs4.py --from-date 2025-08-01 --to-date 2025-08-10 --output august_2025.json
```

### Date Formats Supported

- YYYY-MM-DD (recommended)
- DD/MM/YYYY
- DD-MM-YYYY
- YYYY/MM/DD

## Testing

Run the test suite to verify everything is working:

```bash
python test_scraper.py
```

This will test:
- Module imports
- Date parsing functionality
- JSON output functionality

## Output Format

The script generates a JSON file with the following structure:

```json
{
  "scraped_at": "2025-08-29T23:12:31",
  "total_articles": 405,
  "articles": [
    {
      "title": "Article Title",
      "link": "https://economictimes.indiatimes.com/article/...",
      "publication_time": "Aug 09, 2025, 11:55:00 PM",
      "author": "Author Name"
    }
  ]
}
```

## How It Works

1. **Archive Page Access**: The scraper navigates to the Economic Times archive page for the specified date
2. **Article Link Extraction**: Finds all article links in the `<ul class="content">` element
3. **Individual Article Processing**: Visits each article page to extract:
   - Publication time (from various selectors)
   - Author name (using CSS selectors and regex patterns)
4. **Data Cleaning**: Removes duplicates and cleans up the data
5. **JSON Export**: Saves all articles to a structured JSON file

## Performance

- **Speed**: ~2-3 minutes for 405 articles (much faster than browser-based scraping)
- **Resource Usage**: Low memory and CPU usage
- **Reliability**: Built-in retry logic and error handling

## Files

- `economic_times_scraper_bs4.py` - Main scraper using Beautiful Soup (recommended)
- `economic_times_scraper.py` - Original Selenium-based scraper (legacy)
- `test_scraper.py` - Test suite
- `requirements.txt` - Python dependencies

## Notes

- The script includes delays between requests to be respectful to the server
- Duplicate articles are automatically removed based on URL
- Articles with "Script" authors are marked as "Unknown"
- The scraper handles various article layouts and date formats
- Built-in retry logic for failed requests

## Troubleshooting

1. **No articles found**: The website structure might have changed. Check the selectors in the script
2. **Date parsing errors**: Use the recommended YYYY-MM-DD format
3. **Permission errors**: Ensure you have write permissions in the current directory
4. **Network errors**: The script includes retry logic, but check your internet connection

## Legal Notice

This script is for educational purposes only. Please respect the website's robots.txt and terms of service. Consider implementing rate limiting and checking the website's terms of use before scraping.

## License

This project is open source and available under the MIT License.
