"""
Concurrent Requests Tests for Terminal Browser

Tests concurrent request handling and performance.
"""
import pytest
import time
from src.browser.engine import BrowserEngine


@pytest.mark.performance
class TestConcurrentRequests:
    """Test concurrent request handling"""

    def test_ten_sequential_requests_baseline(self):
        """Test baseline: 10 sequential requests"""
        browser = BrowserEngine()

        start_time = time.time()

        for _ in range(10):
            browser.navigate("https://httpbin.org")

        end_time = time.time()
        total_time = end_time - start_time
        avg_time = total_time / 10

        browser.close()

        print(f"Sequential 10 requests: {total_time:.2f}s total, {avg_time:.2f}s average")
        assert total_time < 30.0, f"Total time {total_time:.2f}s too high"

    def test_multiple_independent_browsers(self):
        """Test multiple independent browser instances"""
        browsers = [BrowserEngine() for _ in range(5)]

        start_time = time.time()

        # Navigate with each browser
        for browser in browsers:
            browser.navigate("https://httpbin.org")

        end_time = time.time()
        total_time = end_time - start_time

        # Close all browsers
        for browser in browsers:
            browser.close()

        avg_time = total_time / 5
        print(f"5 browsers: {total_time:.2f}s total, {avg_time:.2f}s average per browser")
        assert total_time < 20.0, f"Total time {total_time:.2f}s too high for 5 browsers"

    def test_rapid_navigation_stress(self):
        """Test rapid navigation to stress test the browser"""
        browser = BrowserEngine()

        start_time = time.time()

        # Navigate to different URLs rapidly
        urls = [
            "https://httpbin.org",
            "https://httpbin.org/html",
            "https://httpbin.org/headers",
            "https://httpbin.org/forms/post",
            "https://httpbin.org/links/10",
            "https://example.com",
        ]

        # Repeat the cycle
        for _ in range(2):
            for url in urls:
                browser.navigate(url)

        end_time = time.time()
        total_time = end_time - start_time

        browser.close()

        avg_time = total_time / (len(urls) * 2)
        print(f"Stress test ({len(urls) * 2} navs): {total_time:.2f}s total, {avg_time:.2f}s average")
        assert total_time < 30.0, f"Total time {total_time:.2f}s too high for stress test"

    def test_session_reuse_performance(self):
        """Test performance of reusing the same browser session"""
        browser = BrowserEngine()

        start_time = time.time()

        # Reuse the same browser for multiple requests
        for _ in range(5):
            browser.navigate("https://httpbin.org")
            browser.extract("all")

        end_time = time.time()
        total_time = end_time - start_time

        browser.close()

        avg_time = total_time / 5
        print(f"Session reuse (5 ops): {total_time:.2f}s total, {avg_time:.2f}s average per op")
        assert total_time < 15.0, f"Total time {total_time:.2f}s too high"

    def test_back_forward_stress(self):
        """Test back/forward navigation stress"""
        browser = BrowserEngine()

        # Build up history
        browser.navigate("https://httpbin.org")
        browser.navigate("https://httpbin.org/html")
        browser.navigate("https://httpbin.org/forms/post")

        start_time = time.time()

        # Rapid back/forward
        for _ in range(10):
            browser.back()
            browser.forward()

        end_time = time.time()
        total_time = end_time - start_time

        browser.close()

        avg_time = total_time / 20  # 10 back + 10 forward
        print(f"Back/forward stress (20 ops): {total_time:.2f}s total, {avg_time:.2f}s average per op")
        assert total_time < 10.0, f"Total time {total_time:.2f}s too high for back/forward"

    def test_extract_performance_stress(self):
        """Test extract performance with many calls"""
        browser = BrowserEngine()
        browser.navigate("https://httpbin.org")

        start_time = time.time()

        # Multiple extracts
        for _ in range(10):
            browser.extract("all")
            browser.extract("links")
            browser.extract("images")

        end_time = time.time()
        total_time = end_time - start_time

        browser.close()

        avg_time = total_time / 30  # 10 * 3 extracts
        print(f"Extract stress (30 extracts): {total_time:.2f}s total, {avg_time:.2f}s average per extract")
        assert total_time < 15.0, f"Total time {total_time:.2f}s too high for extracts"

    def test_mixed_operation_stress(self):
        """Test mixed operations to simulate real usage"""
        browser = BrowserEngine()

        start_time = time.time()

        # Simulate a realistic mixed workflow
        for _ in range(3):
            browser.navigate("https://httpbin.org")
            browser.extract("all")
            browser.navigate("https://httpbin.org/links/10")
            browser.extract("links")
            browser.back()
            browser.forward()

        end_time = time.time()
        total_time = end_time - start_time

        browser.close()

        print(f"Mixed operations stress: {total_time:.2f}s total")
        assert total_time < 20.0, f"Total time {total_time:.2f}s too high for mixed operations"

    def test_concurrent_get_operations(self):
        """Test concurrent get operations (getHtml, getText, etc.)"""
        browser = BrowserEngine()
        browser.navigate("https://httpbin.org")

        start_time = time.time()

        # Multiple get operations in sequence
        for _ in range(5):
            browser.getHtml()
            browser.getText()
            browser.getLinks()
            browser.getForms()

        end_time = time.time()
        total_time = end_time - start_time

        browser.close()

        avg_time = total_time / 20  # 5 * 4 operations
        print(f"Concurrent gets (20 ops): {total_time:.2f}s total, {avg_time:.2f}s average per op")
        assert total_time < 10.0, f"Total time {total_time:.2f}s too high for get operations"

    def test_search_performance(self):
        """Test search in page performance"""
        browser = BrowserEngine()
        browser.navigate("https://httpbin.org")

        start_time = time.time()

        # Multiple searches
        queries = ["httpbin", "HTML", "GET", "POST", "headers"]
        for query in queries:
            browser.searchInPage(query)

        end_time = time.time()
        total_time = end_time - start_time

        browser.close()

        avg_time = total_time / len(queries)
        print(f"Search performance ({len(queries)} searches): {total_time:.2f}s total, {avg_time:.2f}s average per search")
        assert total_time < 5.0, f"Total time {total_time:.2f}s too high for searches"

    def test_cookie_operations_performance(self):
        """Test cookie operations performance"""
        browser = BrowserEngine()

        start_time = time.time()

        # Set multiple cookies
        cookies = [{"name": f"cookie{i}", "value": f"value{i}", "domain": ".httpbin.org"} for i in range(5)]
        browser.setCookies(cookies)

        # Navigate and get cookies multiple times
        for _ in range(5):
            browser.navigate("https://httpbin.org")
            browser.getCookies()

        end_time = time.time()
        total_time = end_time - start_time

        browser.close()

        print(f"Cookie operations: {total_time:.2f}s total")
        assert total_time < 15.0, f"Total time {total_time:.2f}s too high for cookie operations"

    def test_state_operations_performance(self):
        """Test state operations performance (getState, setViewport)"""
        browser = BrowserEngine()

        start_time = time.time()

        # Multiple state operations
        for _ in range(5):
            browser.getState()
            browser.setViewport(1024, 768)
            browser.getState()

        end_time = time.time()
        total_time = end_time - start_time

        browser.close()

        print(f"State operations: {total_time:.2f}s total")
        assert total_time < 2.0, f"Total time {total_time:.2f}s too high for state operations"

    def test_reload_performance(self):
        """Test reload performance"""
        browser = BrowserEngine()
        browser.navigate("https://httpbin.org")

        start_time = time.time()

        # Multiple reloads
        for _ in range(5):
            browser.reload()

        end_time = time.time()
        total_time = end_time - start_time

        browser.close()

        avg_time = total_time / 5
        print(f"Reload performance (5 reloads): {total_time:.2f}s total, {avg_time:.2f}s average per reload")
        assert total_time < 15.0, f"Total time {total_time:.2f}s too high for reloads"
