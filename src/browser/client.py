"""
HTTP Client Module
Asynchronous HTTP client using httpx with support for:
- GET/POST requests
- Cookie management
- Custom headers
- Redirects, timeouts, and proxies
"""

import asyncio
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from httpx import Timeout

import httpx
from httpx import Response, AsyncClient


@dataclass
class RequestOptions:
    """Options for HTTP requests"""
    user_agent: str = "TerminalBrowser/1.0"
    headers: Dict[str, str] = field(default_factory=dict)
    timeout: float = 30.0
    follow_redirects: bool = True
    verify_ssl: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert to httpx-compatible dict"""
        headers = {"User-Agent": self.user_agent}
        headers.update(self.headers)

        return {
            "headers": headers,
            "timeout": self.timeout,
            "follow_redirects": self.follow_redirects,
            "verify": self.verify_ssl,
        }


@dataclass
class BrowserHistoryEntry:
    """Entry in browser history"""
    url: str
    timestamp: datetime = field(default_factory=datetime.now)
    method: str = "GET"
    status_code: Optional[int] = None


class HTTPClient:
    """
    Asynchronous HTTP client with cookie management and history tracking
    """

    def __init__(
        self,
        base_options: Optional[RequestOptions] = None,
        proxy: Optional[str] = None
    ):
        """
        Initialize HTTP client

        Args:
            base_options: Default request options
            proxy: Proxy URL (e.g., "http://127.0.0.1:7897")
        """
        self.base_options = base_options or RequestOptions()
        self.proxy = proxy

        # HTTPX client (created lazily)
        self._client: Optional[AsyncClient] = None

        # Cookie storage
        self._cookies: Dict[str, str] = {}

        # Browser history
        self._history: List[BrowserHistoryEntry] = []
        self._history_index: int = -1

        # Flag to skip history recording (for back/forward navigation)
        self._skip_history: bool = False

    def _set_skip_history(self, skip: bool):
        """
        Set flag to skip history recording

        Args:
            skip: If True, skip adding to history
        """
        self._skip_history = skip

    async def __aenter__(self):
        """Async context manager entry"""
        await self.ensure_client()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()

    async def ensure_client(self) -> AsyncClient:
        """
        Ensure HTTPX client is created and return it

        Returns:
            The HTTPX AsyncClient instance
        """
        if self._client is None:
            kwargs = {
                "timeout": Timeout(self.base_options.timeout),
                "follow_redirects": self.base_options.follow_redirects,
                "verify": self.base_options.verify_ssl,
            }

            if self.proxy:
                kwargs["proxies"] = {"all://": self.proxy}

            self._client = AsyncClient(**kwargs)

        return self._client

    async def close(self):
        """Close the HTTP client"""
        if self._client:
            await self._client.aclose()
            self._client = None

    # ========== Cookie Management ==========

    def set_cookies(self, cookies: Dict[str, str]):
        """
        Set cookies for subsequent requests

        Args:
            cookies: Dictionary of cookie name-value pairs
        """
        self._cookies.update(cookies)

    def get_cookies(self) -> Dict[str, str]:
        """
        Get all stored cookies

        Returns:
            Dictionary of cookie name-value pairs
        """
        return self._cookies.copy()

    def clear_cookies(self):
        """Clear all stored cookies"""
        self._cookies.clear()

    # ========== Proxy Management ==========

    def set_proxy(self, proxy: str):
        """
        Set proxy for all requests

        Args:
            proxy: Proxy URL (e.g., "http://127.0.0.1:7897")
        """
        self.proxy = proxy
        # Reset client to apply proxy
        if self._client:
            asyncio.create_task(self.close())

    def clear_proxy(self):
        """Clear proxy setting"""
        self.proxy = None
        if self._client:
            asyncio.create_task(self.close())

    # ========== History Management ==========

    def _add_history_entry(
        self,
        url: str,
        method: str = "GET",
        status_code: Optional[int] = None
    ):
        """
        Add entry to browser history

        Args:
            url: Request URL
            method: HTTP method
            status_code: Response status code
        """
        # Skip adding to history if flag is set
        if self._skip_history:
            return

        entry = BrowserHistoryEntry(
            url=url,
            timestamp=datetime.now(),
            method=method,
            status_code=status_code
        )

        # If we're not at the end of history, truncate from current position
        if self._history_index < len(self._history) - 1:
            self._history = self._history[:self._history_index]

        self._history.append(entry)
        self._history_index = len(self._history) - 1

    def get_history(self) -> List[Dict[str, Any]]:
        """
        Get full browser history

        Returns:
            List of history entries with URL, timestamp, method, and status
        """
        return [
            {
                "url": entry.url,
                "timestamp": entry.timestamp.isoformat(),
                "method": entry.method,
                "status_code": entry.status_code,
            }
            for entry in self._history
        ]

    def back(self) -> Optional[Dict[str, Any]]:
        """
        Go back in history

        Returns:
            Previous history entry, or None if at start
        """
        if self._history_index > 0:
            self._history_index -= 1
            entry = self._history[self._history_index]
            return {
                "url": entry.url,
                "timestamp": entry.timestamp.isoformat(),
                "method": entry.method,
                "status_code": entry.status_code,
            }
        return None

    def forward(self) -> Optional[Dict[str, Any]]:
        """
        Go forward in history

        Returns:
            Next history entry, or None if at end
        """
        if self._history_index < len(self._history) - 1:
            self._history_index += 1
            entry = self._history[self._history_index]
            return {
                "url": entry.url,
                "timestamp": entry.timestamp.isoformat(),
                "method": entry.method,
                "status_code": entry.status_code,
            }
        return None

    def current_history(self) -> Optional[Dict[str, Any]]:
        """
        Get current history position

        Returns:
            Current history entry, or None if empty
        """
        if self._history and 0 <= self._history_index < len(self._history):
            entry = self._history[self._history_index]
            return {
                "url": entry.url,
                "timestamp": entry.timestamp.isoformat(),
                "method": entry.method,
                "status_code": entry.status_code,
            }
        return None

    # ========== HTTP Methods ==========

    async def get(
        self,
        url: str,
        options: Optional[RequestOptions] = None,
        **kwargs
    ) -> Response:
        """
        Perform GET request

        Args:
            url: Target URL
            options: Request options (overrides base options)
            **kwargs: Additional httpx.request parameters

        Returns:
            httpx.Response object
        """
        client = await self.ensure_client()
        opts = options or self.base_options

        # Merge options
        headers = {"User-Agent": opts.user_agent}
        headers.update(opts.headers)
        headers.update(kwargs.pop("headers", {}))

        # Apply cookies
        cookies = {**self._cookies, **kwargs.pop("cookies", {})}

        # Handle timeout - allow override via kwargs
        timeout = kwargs.pop("timeout", Timeout(opts.timeout))

        response = await client.get(
            url,
            headers=headers,
            timeout=timeout,
            follow_redirects=opts.follow_redirects,
            cookies=cookies,
            **kwargs
        )

        # Update cookies from response (including from redirect history)
        self._cookies.update(dict(response.cookies))
        if hasattr(response, 'history'):
            for historical_response in response.history:
                self._cookies.update(dict(historical_response.cookies))

        # Add to history
        self._add_history_entry(url, "GET", response.status_code)

        return response

    async def post(
        self,
        url: str,
        data: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
        options: Optional[RequestOptions] = None,
        **kwargs
    ) -> Response:
        """
        Perform POST request

        Args:
            url: Target URL
            data: Form data to send
            json: JSON data to send
            options: Request options (overrides base options)
            **kwargs: Additional httpx.request parameters

        Returns:
            httpx.Response object
        """
        client = await self.ensure_client()
        opts = options or self.base_options

        # Merge options
        headers = {"User-Agent": opts.user_agent}
        headers.update(opts.headers)
        headers.update(kwargs.pop("headers", {}))

        # Apply cookies
        cookies = {**self._cookies, **kwargs.pop("cookies", {})}

        # Handle timeout - allow override via kwargs
        timeout = kwargs.pop("timeout", Timeout(opts.timeout))

        response = await client.post(
            url,
            headers=headers,
            data=data,
            json=json,
            timeout=timeout,
            follow_redirects=opts.follow_redirects,
            cookies=cookies,
            **kwargs
        )

        # Update cookies from response (including from redirect history)
        self._cookies.update(dict(response.cookies))
        if hasattr(response, 'history'):
            for historical_response in response.history:
                self._cookies.update(dict(historical_response.cookies))

        # Add to history
        self._add_history_entry(url, "POST", response.status_code)

        return response

    async def put(
        self,
        url: str,
        data: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
        options: Optional[RequestOptions] = None,
        **kwargs
    ) -> Response:
        """
        Perform PUT request

        Args:
            url: Target URL
            data: Form data to send
            json: JSON data to send
            options: Request options (overrides base options)
            **kwargs: Additional httpx.request parameters

        Returns:
            httpx.Response object
        """
        client = await self.ensure_client()
        opts = options or self.base_options

        headers = {"User-Agent": opts.user_agent}
        headers.update(opts.headers)
        headers.update(kwargs.pop("headers", {}))

        cookies = {**self._cookies, **kwargs.pop("cookies", {})}

        # Handle timeout - allow override via kwargs
        timeout = kwargs.pop("timeout", Timeout(opts.timeout))

        response = await client.put(
            url,
            headers=headers,
            data=data,
            json=json,
            timeout=timeout,
            follow_redirects=opts.follow_redirects,
            cookies=cookies,
            **kwargs
        )

        # Update cookies from response (including from redirect history)
        self._cookies.update(dict(response.cookies))
        if hasattr(response, 'history'):
            for historical_response in response.history:
                self._cookies.update(dict(historical_response.cookies))

        self._add_history_entry(url, "PUT", response.status_code)

        return response

    async def delete(
        self,
        url: str,
        options: Optional[RequestOptions] = None,
        **kwargs
    ) -> Response:
        """
        Perform DELETE request

        Args:
            url: Target URL
            options: Request options (overrides base options)
            **kwargs: Additional httpx.request parameters

        Returns:
            httpx.Response object
        """
        client = await self.ensure_client()
        opts = options or self.base_options

        headers = {"User-Agent": opts.user_agent}
        headers.update(opts.headers)
        headers.update(kwargs.pop("headers", {}))

        cookies = {**self._cookies, **kwargs.pop("cookies", {})}

        # Handle timeout - allow override via kwargs
        timeout = kwargs.pop("timeout", Timeout(opts.timeout))

        response = await client.delete(
            url,
            headers=headers,
            timeout=timeout,
            follow_redirects=opts.follow_redirects,
            cookies=cookies,
            **kwargs
        )

        # Update cookies from response (including from redirect history)
        self._cookies.update(dict(response.cookies))
        if hasattr(response, 'history'):
            for historical_response in response.history:
                self._cookies.update(dict(historical_response.cookies))

        self._add_history_entry(url, "DELETE", response.status_code)

        return response


# Convenience function for one-off requests
async def request(
    method: str,
    url: str,
    **kwargs
) -> Response:
    """
    Perform a single HTTP request

    Args:
        method: HTTP method (GET, POST, PUT, DELETE, etc.)
        url: Target URL
        **kwargs: Additional parameters

    Returns:
        httpx.Response object
    """
    client = HTTPClient()
    async with client:
        if method.upper() == "GET":
            return await client.get(url, **kwargs)
        elif method.upper() == "POST":
            return await client.post(url, **kwargs)
        elif method.upper() == "PUT":
            return await client.put(url, **kwargs)
        elif method.upper() == "DELETE":
            return await client.delete(url, **kwargs)
        else:
            raise ValueError(f"Unsupported method: {method}")
