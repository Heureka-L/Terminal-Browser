"""
Unit Tests for HTTP Client
"""

import pytest
from src.browser.client import HTTPClient, RequestOptions, BrowserHistoryEntry
from src.protocol.messages import NetworkError


class TestRequestOptions:
    """Test RequestOptions dataclass"""

    def test_default_options(self):
        """Test default request options"""
        options = RequestOptions()

        assert options.user_agent == "TerminalBrowser/1.0"
        assert options.timeout == 30.0
        assert options.follow_redirects is True
        assert options.verify_ssl is True

    def test_to_dict(self):
        """Test converting options to dict"""
        options = RequestOptions(
            user_agent="Custom/1.0",
            timeout=10.0,
            headers={"X-Custom": "value"}
        )

        result = options.to_dict()

        assert result["headers"]["User-Agent"] == "Custom/1.0"
        assert result["headers"]["X-Custom"] == "value"
        assert result["timeout"] == 10.0


class TestBrowserHistoryEntry:
    """Test BrowserHistoryEntry dataclass"""

    def test_create_entry(self):
        """Test creating a history entry"""
        entry = BrowserHistoryEntry(
            url="https://example.com",
            method="GET",
            status_code=200
        )

        assert entry.url == "https://example.com"
        assert entry.method == "GET"
        assert entry.status_code == 200
        assert entry.timestamp is not None


class TestHTTPClient:
    """Test HTTP client functionality"""

    @pytest.fixture
    def client(self):
        return HTTPClient()

    def test_initialization(self):
        """Test client initialization"""
        client = HTTPClient()

        assert client._client is None
        assert client._cookies == {}
        assert client._history == []
        assert client._history_index == -1

    def test_initialization_with_options(self):
        """Test initialization with custom options"""
        options = RequestOptions(
            user_agent="Custom/1.0",
            timeout=10.0
        )
        client = HTTPClient(base_options=options)

        assert client.base_options.user_agent == "Custom/1.0"
        assert client.base_options.timeout == 10.0

    def test_set_cookies(self, client):
        """Test setting cookies"""
        client.set_cookies({"session": "abc123"})
        assert client._cookies["session"] == "abc123"

    def test_get_cookies(self, client):
        """Test getting cookies"""
        client.set_cookies({"session": "abc123"})
        cookies = client.get_cookies()

        assert cookies["session"] == "abc123"

    def test_clear_cookies(self, client):
        """Test clearing cookies"""
        client.set_cookies({"session": "abc123"})
        client.clear_cookies()
        assert len(client._cookies) == 0

    def test_set_proxy(self, client):
        """Test setting proxy"""
        client.set_proxy("http://127.0.0.1:7897")
        assert client.proxy == "http://127.0.0.1:7897"

    def test_clear_proxy(self, client):
        """Test clearing proxy"""
        client.set_proxy("http://127.0.0.1:7897")
        client.clear_proxy()
        assert client.proxy is None

    def test_add_history_entry(self, client):
        """Test adding history entry"""
        client._add_history_entry("https://example.com", "GET", 200)

        assert len(client._history) == 1
        assert client._history[0].url == "https://example.com"
        assert client._history[0].status_code == 200
        assert client._history_index == 0

    def test_history_truncation_on_new_navigation(self, client):
        """Test that history is truncated when navigating from middle"""
        # Add 3 entries
        client._add_history_entry("https://a.com", "GET", 200)
        client._add_history_entry("https://b.com", "GET", 200)
        client._add_history_entry("https://c.com", "GET", 200)

        # Go back
        client.back()

        # Add new entry (should truncate)
        client._add_history_entry("https://d.com", "GET", 200)

        assert len(client._history) == 2  # a.com and d.com
        assert client._history[-1].url == "https://d.com"

    def test_back_navigation(self, client):
        """Test going back in history"""
        client._add_history_entry("https://a.com", "GET", 200)
        client._add_history_entry("https://b.com", "GET", 200)

        result = client.back()

        assert result["url"] == "https://a.com"
        assert client._history_index == 0

    def test_back_no_previous(self, client):
        """Test going back when at start of history"""
        client._add_history_entry("https://a.com", "GET", 200)

        result = client.back()
        assert result is None

    def test_forward_navigation(self, client):
        """Test going forward in history"""
        client._add_history_entry("https://a.com", "GET", 200)
        client._add_history_entry("https://b.com", "GET", 200)
        client.back()

        result = client.forward()

        assert result["url"] == "https://b.com"
        assert client._history_index == 1

    def test_forward_no_future(self, client):
        """Test going forward when at end of history"""
        client._add_history_entry("https://a.com", "GET", 200)

        result = client.forward()
        assert result is None

    def test_current_history(self, client):
        """Test getting current history position"""
        client._add_history_entry("https://a.com", "GET", 200)

        result = client.current_history()

        assert result["url"] == "https://a.com"
        assert result["status_code"] == 200

    def test_get_full_history(self, client):
        """Test getting full history"""
        client._add_history_entry("https://a.com", "GET", 200)
        client._add_history_entry("https://b.com", "GET", 200)

        history = client.get_history()

        assert len(history) == 2
        assert history[0]["url"] == "https://a.com"
        assert history[1]["url"] == "https://b.com"

    @pytest.mark.asyncio
    async def test_context_manager(self, client):
        """Test async context manager"""
        async with client:
            assert client._client is not None

        # After exit, client should be closed
        assert client._client is None

    @pytest.mark.asyncio
    async def test_get_request(self, client):
        """Test GET request"""
        async with client:
            response = await client.get("https://httpbin.org/get")

            assert response.status_code == 200
            assert "args" in response.json()

    @pytest.mark.asyncio
    async def test_post_request(self, client):
        """Test POST request"""
        async with client:
            data = {"key": "value"}
            response = await client.post(
                "https://httpbin.org/post",
                json=data
            )

            assert response.status_code == 200
            assert response.json()["json"] == data

    @pytest.mark.asyncio
    async def test_custom_headers(self, client):
        """Test custom headers"""
        async with client:
            headers = {"X-Custom": "test"}
            response = await client.get(
                "https://httpbin.org/headers",
                headers=headers
            )

            assert response.status_code == 200
            assert response.json()["headers"]["X-Custom"] == "test"

    @pytest.mark.asyncio
    async def test_cookies_persist(self, client):
        """Test that cookies persist across requests"""
        async with client:
            # Set cookies
            client.set_cookies({"session": "abc123"})

            # Check cookies are sent
            response = await client.get("https://httpbin.org/cookies")

            assert response.json()["cookies"]["session"] == "abc123"

    @pytest.mark.asyncio
    async def test_cookies_from_response(self, client):
        """Test that cookies from response are stored"""
        async with client:
            # Request that sets cookies
            await client.get("https://httpbin.org/cookies/set?test=value")

            # Check that cookie was stored
            assert "test" in client._cookies

    @pytest.mark.asyncio
    async def test_redirect_handling(self, client):
        """Test redirect handling"""
        async with client:
            response = await client.get("https://httpbin.org/redirect/1")

            assert response.status_code == 200
            assert len(response.history) > 0

    @pytest.mark.asyncio
    async def test_timeout(self, client):
        """Test request timeout"""
        async with client:
            from httpx import TimeoutException
            with pytest.raises(TimeoutException):
                await client.get(
                    "https://httpbin.org/delay/5",
                    timeout=1
                )

    @pytest.mark.asyncio
    async def test_ssl_verification(self, client):
        """Test SSL certificate verification"""
        async with client:
            response = await client.get("https://httpbin.org/get")

            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_put_request(self, client):
        """Test PUT request"""
        async with client:
            data = {"key": "updated"}
            response = await client.put(
                "https://httpbin.org/put",
                json=data
            )

            assert response.status_code == 200
            assert response.json()["json"] == data

    @pytest.mark.asyncio
    async def test_delete_request(self, client):
        """Test DELETE request"""
        async with client:
            response = await client.delete("https://httpbin.org/delete")

            assert response.status_code == 200


@pytest.mark.asyncio
async def test_convenience_request_function():
    """Test the convenience request() function"""
    from src.browser.client import request

    response = await request("GET", "https://httpbin.org/get")

    assert response.status_code == 200
