#!/usr/bin/env python3
"""
Basic Browsing Example for Terminal Browser

This example demonstrates basic navigation, extraction, and data retrieval
using the Terminal Browser.
"""
from src.browser.engine import BrowserEngine


def main():
    """Demonstrate basic browsing functionality"""
    print("=" * 60)
    print("Terminal Browser - Basic Browsing Example")
    print("=" * 60)
    print()

    # Create a browser instance
    print("1. Creating browser instance...")
    browser = BrowserEngine()
    print("   ✓ Browser created")
    print()

    # Navigate to a website
    print("2. Navigating to example.com...")
    result = browser.navigate("https://example.com")
    if result["status"] == "success":
        print(f"   ✓ Navigated to: {result['currentUrl']}")
    print()

    # Get the page title
    print("3. Getting page text (includes title)...")
    text_result = browser.getText()
    if text_result["status"] == "success":
        lines = text_result["text"].split('\n')
        title = lines[0] if lines else "No title"
        print(f"   ✓ Page text: {title[:100]}...")
    print()

    # Extract all links
    print("4. Extracting links...")
    links_result = browser.extract("links")
    if links_result["status"] == "success":
        links = links_result["data"]
        print(f"   ✓ Found {len(links)} link(s):")
        for i, link in enumerate(links[:3], 1):
            href = link.get("href", "")
            text = link.get("text", "")
            print(f"   [{i}] {text}: {href}")
        if len(links) > 3:
            print(f"   ... and {len(links) - 3} more links")
    print()

    # Get page HTML
    print("5. Getting page HTML...")
    html_result = browser.getHtml()
    if html_result["status"] == "success":
        html = html_result["html"]
        print(f"   ✓ Retrieved {len(html)} characters of HTML")
        print(f"   First 150 chars: {html[:150]}...")
    print()

    # Navigate to another site
    print("6. Navigating to httpbin.org...")
    result = browser.navigate("https://httpbin.org")
    if result["status"] == "success":
        print(f"   ✓ Navigated to: {result['currentUrl']}")
    print()

    # Extract forms
    print("7. Extracting forms...")
    forms_result = browser.extract("forms")
    if forms_result["status"] == "success":
        forms = forms_result["data"]
        print(f"   ✓ Found {len(forms)} form(s)")
        for i, form in enumerate(forms, 1):
            action = form.get("action", "")
            method = form.get("method", "")
            print(f"   [{i}] {method} -> {action}")
    print()

    # Get current state
    print("8. Getting current browser state...")
    state = browser.getState()
    if state["status"] == "success":
        browser_state = state["state"]
        print(f"   ✓ Current URL: {browser_state['currentUrl']}")
        print(f"   ✓ Viewport: {browser_state['viewport']['width']}x{browser_state['viewport']['height']}")
        print(f"   ✓ Has content: {browser_state['currentUrl'] != 'about:blank'}")
    print()

    # Get browsing history
    print("9. Getting browsing history...")
    history = browser.getHistory()
    if history["status"] == "success":
        print(f"   ✓ History length: {len(history['history'])}")
        for i, entry in enumerate(history['history'][-3:], 1):
            print(f"   [{i}] {entry}")
    print()

    # Test back navigation
    print("10. Testing back navigation...")
    back_result = browser.back()
    if back_result["status"] == "success":
        print(f"    ✓ Navigated back to: {back_result['currentUrl']}")
    print()

    # Test forward navigation
    print("11. Testing forward navigation...")
    forward_result = browser.forward()
    if forward_result["status"] == "success":
        print(f"    ✓ Navigated forward to: {forward_result['currentUrl']}")
    print()

    # Test reload
    print("12. Testing page reload...")
    reload_result = browser.reload()
    if reload_result["status"] == "success":
        print("    ✓ Page reloaded successfully")
    print()

    # Close the browser
    print("13. Closing browser...")
    browser.close()
    print("   ✓ Browser closed")
    print()

    print("=" * 60)
    print("Example completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
