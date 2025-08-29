#!/usr/bin/env python3
"""
Test script for Economic Times Scraper
This script tests the basic functionality without actually scraping the website
"""

import sys
import json
from datetime import datetime, timedelta
from economic_times_scraper_bs4 import EconomicTimesScraperBS4

def test_date_parsing():
    """Test date parsing functionality"""
    print("Testing date parsing...")
    
    scraper = EconomicTimesScraperBS4()
    
    # Test various date formats
    test_dates = [
        "2025-08-09",
        "09/08/2025", 
        "09-08-2025",
        "2025/08/09"
    ]
    
    for date_str in test_dates:
        try:
            parsed_date = scraper.parse_date(date_str)
            print(f"✓ Successfully parsed: {date_str} -> {parsed_date}")
        except Exception as e:
            print(f"✗ Failed to parse: {date_str} -> {e}")
    
    print()

def test_json_output():
    """Test JSON output functionality"""
    print("Testing JSON output...")
    
    scraper = EconomicTimesScraperBS4()
    
    # Create sample articles
    sample_articles = [
        {
            "title": "Sample Article 1",
            "link": "https://economictimes.indiatimes.com/sample1",
            "publication_time": "Aug 09, 2025, 11:55:00 PM",
            "author": "Sample Author 1"
        },
        {
            "title": "Sample Article 2", 
            "link": "https://economictimes.indiatimes.com/sample2",
            "publication_time": "Aug 09, 2025, 10:30:00 AM",
            "author": "Sample Author 2"
        }
    ]
    
    try:
        scraper.save_to_json(sample_articles, "test_output.json")
        print("✓ Successfully saved test articles to test_output.json")
        
        # Verify the file was created and is valid JSON
        with open("test_output.json", "r") as f:
            data = json.load(f)
            print(f"✓ JSON file contains {data['total_articles']} articles")
            
    except Exception as e:
        print(f"✗ Failed to save JSON: {e}")
    
    print()

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import requests
        print(f"✓ Requests version: {requests.__version__}")
    except ImportError as e:
        print(f"✗ Requests import failed: {e}")
    
    try:
        import bs4
        print(f"✓ BeautifulSoup version: {bs4.__version__}")
    except ImportError as e:
        print(f"✗ BeautifulSoup import failed: {e}")
    
    try:
        import html5lib
        print(f"✓ html5lib available")
    except ImportError as e:
        print(f"✗ html5lib import failed: {e}")
    
    print()

def main():
    """Run all tests"""
    print("Economic Times Scraper - Test Suite")
    print("=" * 40)
    
    test_imports()
    test_date_parsing()
    test_json_output()
    
    print("Test suite completed!")

if __name__ == "__main__":
    main()
