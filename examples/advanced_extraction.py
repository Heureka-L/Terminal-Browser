#!/usr/bin/env python3
"""
Advanced Data Extraction Example for Terminal Browser

This example demonstrates advanced data extraction capabilities including:
- Extracting links, images, and forms
- Searching within pages
- Working with structured data
- Handling multiple pages
"""
import json
from src.browser.engine import BrowserEngine


def extract_all_metadata():
    """Extract all metadata from a page"""
    print("=" * 60)
    print("Advanced Data Extraction - Metadata Example")
    print("=" * 60)
    print()

    browser = BrowserEngine()

    # Navigate to a rich page
    print("1. Navigating to httpbin.org...")
    browser.navigate("https://httpbin.org")
    print("   ✓ Loaded page")
    print()

    # Extract all structured data
    print("2. Extracting all structured data...")
    result = browser.extract("all")
    if result["status"] == "success":
        data = result["data"]
        print("   ✓ Extract structure:")
        print(f"   - Links: {len(data.get('links', []))}")
        print(f"   - Images: {len(data.get('images', []))}")
        print(f"   - Forms: {len(data.get('forms', []))}")
        print(f"   - Headings: {len(data.get('headings', []))}")
    print()

    # detailed link extraction
    print("3. Detailed link extraction...")
    links = browser.extract("links")
    if links["status"] == "success":
        link_list = links["data"]
        print(f"   ✓ Found {len(link_list)} links")
        for i, link in enumerate(link_list[:5], 1):
            href = link.get("href", "")
            text = link.get("text", "").strip()
            print(f"   [{i}] ({text[:30]}) -> {href}")
    print()

    # Image extraction
    print("4. Image extraction...")
    images = browser.extract("images")
    if images["status"] == "success":
        image_list = images["data"]
        print(f"   ✓ Found {len(image_list)} images")
        for i, img in enumerate(image_list[:5], 1):
            src = img.get("src", "")
            alt = img.get("alt", "")
            print(f"   [{i}] alt='{alt}' -> {src}")
    print()

    browser.close()


def search_and_extract_workflow():
    """Demonstrate searching and extracting workflow"""
    print("=" * 60)
    print("Advanced Data Extraction - Search Workflow")
    print("=" * 60)
    print()

    browser = BrowserEngine()

    # Navigate to HTML page
    print("1. Navigating to httpbin.org/html...")
    browser.navigate("https://httpbin.org/html")
    print("   ✓ Loaded page")
    print()

    # Search for content
    print("2. Searching for 'Herman Melville'...")
    search_result = browser.searchInPage("Herman Melville")
    if search_result["status"] == "success":
        results = search_result["results"]
        print(f"   ✓ Found {len(results)} match(es)")
        for i, match in enumerate(results[:3], 1):
            text = match.get("text", "")
            pos = match.get("position", "")
            print(f"   [{i}] at {pos}: {text[:50]}...")
    print()

    # Extract and search for headings
    print("3. Searching for headings...")
    search_result = browser.searchInPage("h1")
    if search_result["status"] == "success":
        results = search_result["results"]
        print(f"   ✓ Found {len(results)} heading 1 reference(s)")
    print()

    browser.close()


def form_data_extraction():
    """Demonstrate form data extraction"""
    print("=" * 60)
    print("Advanced Data Extraction - Form Data")
    print("=" * 60)
    print()

    browser = BrowserEngine()

    # Navigate to forms page
    print("1. Navigating to httpbin.org/forms/post...")
    browser.navigate("https://httpbin.org/forms/post")
    print("   ✓ Loaded forms page")
    print()

    # Extract forms
    print("2. Extracting form structure...")
    forms = browser.getForms()
    if forms["status"] == "success":
        form_list = forms["forms"]
        print(f"   ✓ Found {len(form_list)} form(s)")

        for i, form in enumerate(form_list, 1):
            print(f"\n   Form {i}:")
            print(f"   - Action: {form.get('action', '')}")
            print(f"   - Method: {form.get('method', '')}")
            print(f"   - Fields: {len(form.get('fields', []))}")

            for j, field in enumerate(form.get('fields', [])[:5], 1):
                name = field.get('name', '')
                field_type = field.get('type', '')
                print(f"     [{j}] {name} ({field_type})")
    print()

    browser.close()


def multi_page_scraping():
    """Demonstrate scraping multiple pages"""
    print("=" * 60)
    print("Advanced Data Extraction - Multi-Page Scraping")
    print("=" * 60)
    print()

    browser = BrowserEngine()

    # Define pages to scrape
    pages = [
        "https://httpbin.org",
        "https://httpbin.org/html",
        "https://httpbin.org/headers",
    ]

    scraped_data = {}

    for i, url in enumerate(pages, 1):
        print(f"{i}. Scraping {url}...")
        browser.navigate(url)
        browserState = browser.browserState

        # Extract basic info
        page_data = {
            "url": browserState.currentUrl,
            "title": browserState.getText().split('\n')[0] if browserState.getText() else "No title",
            "link_count": len(browser.extract("links").get("data", [])),
            "image_count": len(browser.extract("images").get("data", [])),
        }

        scraped_data[url] = page_data
        print(f"   ✓ Scraped: {page_data['link_count']} links, {page_data['image_count']} images")
        print()

    # Print summary
    print("Scraping Summary:")
    print("-" * 60)
    for url, data in scraped_data.items():
        print(f"\nURL: {url}")
        print(f"  Title: {data['title'][:50]}...")
        print(f"  Links: {data['link_count']}")
        print(f"  Images: {data['image_count']}")

    browser.close()


def json_export_example():
    """Demonstrate exporting extracted data as JSON"""
    print("=" * 60)
    print("Advanced Data Extraction - JSON Export")
    print("=" * 60)
    print()

    browser = BrowserEngine()

    # Navigate and extract
    print("1. Extracting data from httpbin.org...")
    browser.navigate("https://httpbin.org")

    all_data = browser.extract("all")
    if all_data["status"] == "success":
        data = all_data["data"]

        # Add metadata
        export_data = {
            "metadata": {
                "url": browser.browserState.currentUrl,
                "extracted_at": "now",  # In production, use real timestamp
                "total_links": len(data.get("links", [])),
                "total_images": len(data.get("images", [])),
                "total_forms": len(data.get("forms", [])),
            },
            "data": data
        }

        # Export as pretty JSON
        json_str = json.dumps(export_data, indent=2)
        print("   ✓ Prepared JSON export")
        print("\n   First 500 chars of JSON:")
        print("   " + "-" * 50)
        print("   " + json_str[:500] + "...")
        print("   " + "-" * 50)
    print()

    browser.close()


def main():
    """Run all extraction examples"""
    print("\n")
    print("*" * 60)
    print("Terminal Browser - Advanced Data Extraction Examples")
    print("*" * 60)
    print("\n")

    # Run each example
    extract_all_metadata()
    print("\n" + "—" * 60 + "\n")

    search_and_extract_workflow()
    print("\n" + "—" * 60 + "\n")

    form_data_extraction()
    print("\n" + "—" * 60 + "\n")

    multi_page_scraping()
    print("\n" + "—" * 60 + "\n")

    json_export_example()

    print("\n")
    print("*" * 60)
    print("All examples completed successfully!")
    print("*" * 60)
    print("\n")


if __name__ == "__main__":
    main()
