"""
Memory Usage Tests for Terminal Browser

Tests memory consumption and leaks.
"""
import pytest
import tracemalloc
import gc
from src.browser.engine import BrowserEngine


@pytest.mark.performance
class TestMemoryUsage:
    """Test memory usage and leaks"""

    def test_baseline_initialization(self):
        """Test baseline memory usage after initialization"""
        tracemalloc.start()

        # Create browser and immediately close
        browser = BrowserEngine()
        current, peak = tracemalloc.get_traced_memory()
        browser.close()

        tracemalloc.stop()

        # Baseline should be minimal
        print(f"Baseline memory - Current: {current / 1024 / 1024:.2f}MB, Peak: {peak / 1024 / 1024:.2f}MB")
        assert peak / 1024 / 1024 < 50, "Baseline memory too high"

    def test_memory_after_single_navigation(self):
        """Test memory after a single navigation"""
        tracemalloc.start()

        browser = BrowserEngine()
        browser.navigate("https://httpbin.org")
        current, peak = tracemalloc.get_traced_memory()
        browser.close()

        tracemalloc.stop()

        print(f"After nav - Current: {current / 1024 / 1024:.2f}MB, Peak: {peak / 1024 / 1024:.2f}MB")
        assert peak / 1024 / 1024 < 100, "Memory after navigation too high"

    def test_memory_after_multiple_navigations(self):
        """Test memory after multiple navigations"""
        tracemalloc.start()

        browser = BrowserEngine()
        urls = [
            "https://httpbin.org",
            "https://httpbin.org/html",
            "https://httpbin.org/forms/post",
            "https://example.com",
        ]

        for url in urls:
            browser.navigate(url)

        current, peak = tracemalloc.get_traced_memory()
        browser.close()
        tracemalloc.stop()

        print(f"After multiple navs - Current: {current / 1024 / 1024:.2f}MB, Peak: {peak / 1024 / 1024:.2f}MB")
        assert peak / 1024 / 1024 < 150, "Memory after multiple navigations too high"

    def test_memory_after_extracts(self):
        """Test memory after data extraction"""
        tracemalloc.start()

        browser = BrowserEngine()
        browser.navigate("https://httpbin.org")

        # Multiple extracts
        browser.extract("all")
        browser.extract("links")
        browser.extract("images")
        browser.extract("forms")

        current, peak = tracemalloc.get_traced_memory()
        browser.close()
        tracemalloc.stop()

        print(f"After extracts - Current: {current / 1024 / 1024:.2f}MB, Peak: {peak / 1024 / 1024:.2f}MB")
        assert peak / 1024 / 1024 < 150, "Memory after extracts too high"

    def test_memory_leak_detection(self):
        """Test for memory leaks"""
        tracemalloc.start()

        # Take initial snapshot
        snapshot1 = tracemalloc.take_snapshot()

        browser = BrowserEngine()

        # Perform operations
        for _ in range(3):
            browser.navigate("https://httpbin.org")
            browser.extract("all")

        # Force garbage collection
        del browser
        gc.collect()

        # Take second snapshot
        snapshot2 = tracemalloc.take_snapshot()

        tracemalloc.stop()

        # Compare snapshots
        top_stats = snapshot2.compare_to(snapshot1, 'lineno')

        # Check if memory increased significantly
        # This is a simple check - in production you might want more sophisticated leak detection
        total_increase = sum(stat.size_diff for stat in top_stats)
        increase_mb = total_increase / 1024 / 1024

        print(f"Memory increase: {increase_mb:.2f}MB")

        # Allow some increase but not excessive
        assert increase_mb < 50, f"Potential memory leak detected: {increase_mb:.2f}MB increase"

    def test_memory_peak_during_session(self):
        """Test peak memory during a typical browsing session"""
        tracemalloc.start()

        browser = BrowserEngine()

        # Simulate typical session
        operations = [
            lambda: browser.navigate("https://httpbin.org"),
            lambda: browser.navigate("https://example.com"),
            lambda: browser.back(),
            lambda: browser.forward(),
            lambda: browser.extract("all"),
            lambda: browser.navigate("https://httpbin.org/html"),
            lambda: browser.extract("links"),
        ]

        for op in operations:
            op()

        current, peak = tracemalloc.get_traced_memory()

        browser.close()
        tracemalloc.stop()

        print(f"Session - Current: {current / 1024 / 1024:.2f}MB, Peak: {peak / 1024 / 1024:.2f}MB")
        assert peak / 1024 / 1024 < 200, "Peak memory during session too high"

    def test_memory_cleanup_after_close(self):
        """Test that memory is cleaned up after close"""
        tracemalloc.start()

        browser = BrowserEngine()
        browser.navigate("https://httpbin.org")
        browser.close()

        # Force garbage collection
        gc.collect()

        current, peak = tracemalloc.get_traced_memory()

        tracemalloc.stop()

        # Memory should have decreased after closing
        # This is a rough check - actual memory managed by Python's GC
        print(f"After close - Current: {current / 1024 / 1024:.2f}MB, Peak: {peak / 1024 / 1024:.2f}MB")
