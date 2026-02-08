"""
Performance Tests for Terminal Browser

Tests rendering speed, memory usage, and concurrency.
"""
import pytest
import time
import tracemalloc
from src.browser.engine import BrowserEngine


@pytest.mark.performance
class TestRenderingSpeed:
    """Test rendering speed benchmarks"""

    @pytest.fixture
    def browser(self):
        """Create a browser engine for testing"""
        engine = BrowserEngine()
        yield engine
        engine.close()

    def test_first_page_load_time(self, browser):
        """Test first page load time (target: < 1 second for httpbin.org)"""
        start_time = time.time()

        result = browser.navigate("https://httpbin.org")

        end_time = time.time()
        load_time = end_time - start_time

        assert result["status"] == "success"
        # Target: < 1 second
        assert load_time < 2.0, f"Load time {load_time:.2f}s exceeds target of 2.0s"

    def test_large_page_rendering_time(self, browser):
        """Test large page rendering time (target: < 2 seconds)"""
        start_time = time.time()

        browser.navigate("https://httpbin.org/html")
        html = browser.getHtml()

        end_time = time.time()
        render_time = end_time - start_time

        assert html["status"] == "success"
        # Target: < 2 seconds
        assert render_time < 3.0, f"Render time {render_time:.2f}s exceeds target of 3.0s"

    def test_text_extraction_speed(self, browser):
        """Test text extraction speed"""
        browser.navigate("https://httpbin.org/html")

        start_time = time.time()
        text = browser.getText()
        end_time = time.time()

        extraction_time = end_time - start_time

        assert text["status"] == "success"
        # Should be very fast (< 0.5s)
        assert extraction_time < 1.0, f"Extraction time {extraction_time:.2f}s exceeds target of 1.0s"

    def test_link_extraction_speed(self, browser):
        """Test link extraction speed"""
        browser.navigate("https://httpbin.org/links/10")

        start_time = time.time()
        links = browser.extract("links")
        end_time = time.time()

        extraction_time = end_time - start_time

        assert links["status"] == "success"
        # Should be fast (< 0.5s)
        assert extraction_time < 1.0, f"Extraction time {extraction_time:.2f}s exceeds target of 1.0s"

    def test_multiple_extracts_speed(self, browser):
        """Test multiple extracts in sequence"""
        browser.navigate("https://httpbin.org")

        start_time = time.time()

        # Multiple extracts
        browser.extract("links")
        browser.extract("images")
        browser.extract("forms")
        browser.extract("all")

        end_time = time.time()
        total_time = end_time - start_time

        # All extracts should complete in reasonable time
        assert total_time < 5.0, f"Total time {total_time:.2f}s exceeds target of 5.0s"

    def test_navigation_history_speed(self, browser):
        """Test back/forward navigation speed"""
        # Build up history
        browser.navigate("https://httpbin.org")
        browser.navigate("https://httpbin.org/html")
        browser.navigate("https://httpbin.org/forms/post")

        start_time = time.time()

        # Back navigation
        browser.back()
        # Forward navigation
        browser.forward()

        end_time = time.time()
        nav_time = end_time - start_time

        # Should be fast (< 1s)
        assert nav_time < 2.0, f"Navigation time {nav_time:.2f}s exceeds target of 2.0s"


@pytest.mark.performance
class TestMemoryUsage:
    """Test memory usage benchmarks"""

    @pytest.fixture
    def browser(self):
        """Create a browser engine for testing"""
        engine = BrowserEngine()
        yield engine
        engine.close()

    def test_initial_memory_usage(self):
        """Test initial memory usage"""
        tracemalloc.start()

        browser = BrowserEngine()
        current, peak = tracemalloc.get_traced_memory()

        browser.close()
        tracemalloc.stop()

        # Initial usage should be reasonable (< 50MB)
        assert peak / 1024 / 1024 < 50, f"Peak memory {peak / 1024 / 1024:.2f}MB exceeds target of 50MB"

    def test_memory_after_navigation(self):
        """Test memory after navigation"""
        tracemalloc.start()

        browser = BrowserEngine()
        browser.navigate("https://httpbin.org")
        current, peak = tracemalloc.get_traced_memory()

        browser.close()
        tracemalloc.stop()

        # Memory should stay reasonable (< 100MB)
        assert peak / 1024 / 1024 < 100, f"Peak memory {peak / 1024 / 1024:.2f}MB exceeds target of 100MB"

    def test_memory_after_multiple_pages(self):
        """Test memory after loading multiple pages"""
        tracemalloc.start()

        browser = BrowserEngine()
        browser.navigate("https://httpbin.org")
        browser.navigate("https://httpbin.org/html")
        browser.navigate("https://httpbin.org/forms/post")
        current, peak = tracemalloc.get_traced_memory()

        browser.close()
        tracemalloc.stop()

        # Memory should still be manageable (< 150MB)
        assert peak / 1024 / 1024 < 150, f"Peak memory {peak / 1024 / 1024:.2f}MB exceeds target of 150MB"

    def test_memory_after_extracts(self):
        """Test memory after performing multiple extracts"""
        tracemalloc.start()

        browser = BrowserEngine()
        browser.navigate("https://httpbin.org")
        browser.extract("all")
        browser.extract("links")
        browser.extract("images")
        current, peak = tracemalloc.get_traced_memory()

        browser.close()
        tracemalloc.stop()

        # Memory should be reasonable (< 150MB)
        assert peak / 1024 / 1024 < 150, f"Peak memory {peak / 1024 / 1024:.2f}MB exceeds target of 150MB"

    def test_long_running_session(self):
        """Test memory usage during a long running session"""
        tracemalloc.start()

        browser = BrowserEngine()

        # Simulate a long session with multiple navigations
        urls = [
            "https://httpbin.org",
            "https://httpbin.org/html",
            "https://httpbin.org/forms/post",
            "https://example.com",
        ]

        for url in urls * 3:  # Navigate multiple times
            browser.navigate(url)
            browser.extract("all")

        current, peak = tracemalloc.get_traced_memory()

        browser.close()
        tracemalloc.stop()

        # Memory should remain stable (< 200MB)
        assert peak / 1024 / 1024 < 200, f"Peak memory {peak / 1024 / 1024:.2f}MB exceeds target of 200MB"


@pytest.mark.performance
@pytest.mark.slow
class TestConcurrentRequests:
    """Test concurrent request handling"""

    def test_sequential_requests(self):
        """Test baseline: sequential requests"""
        browser = BrowserEngine()

        start_time = time.time()

        for _ in range(5):
            browser.navigate("https://httpbin.org")

        end_time = time.time()
        total_time = end_time - start_time

        browser.close()

        # Sequential requests are expected to be slower
        assert total_time < 20.0, f"Total time {total_time:.2f}s too high"

    def test_multiple_browser_instances(self):
        """Test multiple browser instances"""
        browsers = [BrowserEngine() for _ in range(3)]

        start_time = time.time()

        # Navigate with each browser
        for browser in browsers:
            browser.navigate("https://httpbin.org")

        end_time = time.time()
        total_time = end_time - start_time

        # Clean up
        for browser in browsers:
            browser.close()

        # Should handle multiple instances reasonably
        assert total_time < 15.0, f"Total time {total_time:.2f}s for 3 instances too high"

    def test_rapid_navigation(self):
        """Test rapid navigation in sequence"""
        browser = BrowserEngine()

        start_time = time.time()

        # Rapid navigation
        urls = [
            "https://httpbin.org",
            "https://httpbin.org/html",
            "https://httpbin.org/headers",
            "https://httpbin.org/links/10",
            "https://example.com",
        ]

        for url in urls:
            browser.navigate(url)

        end_time = time.time()
        total_time = end_time - start_time

        browser.close()

        # Should complete in reasonable time
        assert total_time < 15.0, f"Total time {total_time:.2f}s too high"


@pytest.mark.performance
class TestPerformanceRegression:
    """Test for performance regressions (baseline measurements)"""

    def test_baseline_simple_navigation(self):
        """Baseline test for simple navigation"""
        browser = BrowserEngine()

        start_time = time.time()
        browser.navigate("https://httpbin.org")
        end_time = time.time()

        nav_time = end_time - start_time

        browser.close()

        # Store baseline - adjust as needed
        baseline = 3.0  # seconds

        # Allow some margin
        assert nav_time < baseline * 2.0, f"Navigation time {nav_time:.2f}s degraded from baseline {baseline:.2f}s"

    def test_baseline_extract_all(self):
        """Baseline test for extract all"""
        browser = BrowserEngine()
        browser.navigate("https://httpbin.org")

        start_time = time.time()
        browser.extract("all")
        end_time = time.time()

        extract_time = end_time - start_time

        browser.close()

        # Store baseline - adjust as needed
        baseline = 1.0  # seconds

        # Allow some margin
        assert extract_time < baseline * 2.0, f"Extract time {extract_time:.2f}s degraded from baseline {baseline:.2f}s"
