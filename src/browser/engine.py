"""
Browser Engine Module
Core browser engine that integrates HTTP client and HTML parser,
providing a unified browsing interface with complete page state management.
"""

from typing import Optional, Dict, Any, List, Literal
from dataclasses import dataclass, field
from urllib.parse import urljoin, urlparse

from .client import HTTPClient, RequestOptions, BrowserHistoryEntry
from .parser import HTMLParser, BeautifulSoup, Tag


@dataclass
class BrowserState:
    """Browser state tracking"""
    current_url: Optional[str] = None
    current_html: Optional[str] = None
    current_dom: Optional[BeautifulSoup] = None
    title: Optional[str] = None
    status_code: Optional[int] = None

    # Viewport settings
    viewport_width: int = 1280
    viewport_height: int = 720

    # Search query
    search_query: Optional[str] = None
    search_results: List[Dict[str, Any]] = field(default_factory=list)


class BrowserEngine:
    """
    Core browser engine integrating HTTP client and HTML parser.

    This class provides a unified API for browser-like operations including
    navigation, interaction, data extraction, and state management.
    """

    def __init__(
        self,
        base_options: Optional[RequestOptions] = None,
        proxy: Optional[str] = None,
        parser_type: str = "lxml"
    ):
        """
        Initialize browser engine

        Args:
            base_options: Default request options
            proxy: Proxy URL (e.g., "http://127.0.0.1:7897")
            parser_type: HTML parser type ('lxml', 'html.parser', 'html5lib')
        """
        self._http_client = HTTPClient(base_options=base_options, proxy=proxy)
        self._html_parser = HTMLParser(parser=parser_type)
        self._state = BrowserState()

    async def __aenter__(self):
        """Async context manager entry"""
        await self._http_client.ensure_client()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self._http_client.close()

    # ========== High Priority Methods ==========

    async def navigate(self, url: str) -> Dict[str, Any]:
        """
        Navigate to a URL

        Args:
            url: Target URL

        Returns:
            Dictionary with url, status, html, and title

        Raises:
            Exception: If navigation fails
        """
        try:
            # Fetch the page
            response = await self._http_client.get(url)
            html = response.text

            # Parse HTML
            soup = self._html_parser.parse(html)
            title = self._html_parser.extract_title(soup)

            # Update state
            self._state.current_url = str(response.url)  # Use final URL after redirects
            self._state.current_html = html
            self._state.current_dom = soup
            self._state.title = title
            self._state.status_code = response.status_code

            # Clear search state
            self._state.search_query = None
            self._state.search_results = []

            return {
                "url": self._state.current_url,
                "status": self._state.status_code,
                "html": html,
                "title": title
            }
        except Exception as e:
            raise Exception(f"Navigation failed: {str(e)}")

    async def back(self) -> Optional[Dict[str, Any]]:
        """
        Go back in history

        Returns:
            Dictionary with navigation result, or None if no previous page
        """
        entry = self._http_client.back()

        if entry:
            # Skip history recording for back navigation
            self._http_client._set_skip_history(True)
            try:
                response = await self._http_client.get(entry["url"])
                html = response.text

                # Parse HTML
                soup = self._html_parser.parse(html)
                title = self._html_parser.extract_title(soup)

                # Update state
                self._state.current_url = str(response.url)
                self._state.current_html = html
                self._state.current_dom = soup
                self._state.title = title
                self._state.status_code = response.status_code
            finally:
                # Re-enable history recording
                self._http_client._set_skip_history(False)

            return {
                "url": self._state.current_url,
                "status": self._state.status_code,
                "html": html,
                "title": title
            }

        return None

    async def forward(self) -> Optional[Dict[str, Any]]:
        """
        Go forward in history

        Returns:
            Dictionary with navigation result, or None if no next page
        """
        entry = self._http_client.forward()

        if entry:
            # Skip history recording for forward navigation
            self._http_client._set_skip_history(True)
            try:
                response = await self._http_client.get(entry["url"])
                html = response.text

                # Parse HTML
                soup = self._html_parser.parse(html)
                title = self._html_parser.extract_title(soup)

                # Update state
                self._state.current_url = str(response.url)
                self._state.current_html = html
                self._state.current_dom = soup
                self._state.title = title
                self._state.status_code = response.status_code
            finally:
                # Re-enable history recording
                self._http_client._set_skip_history(False)

            return {
                "url": self._state.current_url,
                "status": self._state.status_code,
                "html": html,
                "title": title
            }

        return None

    async def reload(self) -> Dict[str, Any]:
        """
        Reload current page

        Returns:
            Dictionary with reload result

        Raises:
            Exception: If no page is loaded
        """
        if not self._state.current_url:
            raise Exception("No page loaded to reload")

        return await self.navigate(self._state.current_url)

    async def extract(self, mode: str) -> Dict[str, Any]:
        """
        Extract data from current page with different modes

        Args:
            mode: Extraction mode ('all', 'links', 'images', 'forms', 'text')

        Returns:
            Dictionary with extracted data

        Raises:
            Exception: If no page is loaded or invalid mode
        """
        if not self._state.current_dom:
            raise Exception("No page loaded")

        mode_lower = mode.lower()
        result = {}

        if mode_lower == "all":
            # Extract everything
            result["title"] = self._state.title
            result["text"] = self._html_parser.extract_text(self._state.current_dom)
            result["links"] = self._html_parser.extract_links(
                self._state.current_dom,
                base_url=self._state.current_url
            )
            result["images"] = self._html_parser.extract_images(
                self._state.current_dom,
                base_url=self._state.current_url
            )
            result["forms"] = self._html_parser.extract_forms(
                self._state.current_dom,
                base_url=self._state.current_url
            )
            result["meta"] = self._html_parser.extract_meta(self._state.current_dom)

        elif mode_lower == "links":
            result["links"] = self._html_parser.extract_links(
                self._state.current_dom,
                base_url=self._state.current_url
            )

        elif mode_lower == "images":
            result["images"] = self._html_parser.extract_images(
                self._state.current_dom,
                base_url=self._state.current_url
            )

        elif mode_lower == "forms":
            result["forms"] = self._html_parser.extract_forms(
                self._state.current_dom,
                base_url=self._state.current_url
            )

        elif mode_lower == "text":
            result["title"] = self._state.title
            result["text"] = self._html_parser.extract_text(self._state.current_dom)
            result["meta"] = self._html_parser.extract_meta(self._state.current_dom)

        else:
            raise Exception(f"Invalid extraction mode: {mode}. "
                          f"Valid modes: all, links, images, forms, text")

        return result

    def getHtml(self) -> str:
        """
        Get current page HTML

        Returns:
            HTML string

        Raises:
            Exception: If no page is loaded
        """
        if not self._state.current_html:
            raise Exception("No page loaded")

        return self._state.current_html

    def getText(self) -> str:
        """
        Get current page text content

        Returns:
            Plain text string

        Raises:
            Exception: If no page is loaded
        """
        if not self._state.current_dom:
            raise Exception("No page loaded")

        return self._html_parser.extract_text(self._state.current_dom)

    # ========== Medium Priority Methods ==========

    def click(self, selector: str, selector_type: str = "css") -> Dict[str, Any]:
        """
        Simulate clicking an element (extracts link URL)

        Args:
            selector: CSS selector or XPath expression
            selector_type: 'css' or 'xpath'

        Returns:
            Dictionary with element info (href, text, etc.)

        Raises:
            Exception: If element not found or no page loaded
        """
        if not self._state.current_dom:
            raise Exception("No page loaded")

        element = self._html_parser.find_element(
            self._state.current_dom,
            selector,
            selector_type
        )

        if not element:
            raise Exception(f"Element not found: {selector}")

        # Extract element info
        attributes = self._html_parser.get_attributes(element)
        text = element.get_text(strip=True)

        result = {
            "selector": selector,
            "type": element.name,
            "text": text,
            "attributes": attributes
        }

        # For links, also return href
        if element.name == "a" and "href" in attributes:
            href = attributes["href"]
            if self._state.current_url:
                # Convert to absolute URL
                href = urljoin(self._state.current_url, href)
            result["href"] = href

        return result

    def input(self, selector: str, value: str, selector_type: str = "css") -> Dict[str, Any]:
        """
        Set input field value (simulated - updates internal state)

        Args:
            selector: CSS selector or XPath expression
            value: Value to set
            selector_type: 'css' or 'xpath'

        Returns:
            Dictionary with field info and new value

        Raises:
            Exception: If element not found or no page loaded
        """
        if not self._state.current_dom:
            raise Exception("No page loaded")

        element = self._html_parser.find_element(
            self._state.current_dom,
            selector,
            selector_type
        )

        if not element:
            raise Exception(f"Element not found: {selector}")

        # Check if it's an input element
        if element.name not in ("input", "textarea"):
            raise Exception(f"Element is not an input field: {selector}")

        # Get element info
        attributes = self._html_parser.get_attributes(element)

        result = {
            "selector": selector,
            "type": element.name,
            "value": value,
            "attributes": attributes
        }

        # Note: This is a simulated operation. In a real browser,
        # we would update the DOM state here.
        return result

    def getLinks(self) -> List[Dict[str, str]]:
        """
        Get all links from current page

        Returns:
            List of link dictionaries

        Raises:
            Exception: If no page loaded
        """
        if not self._state.current_dom:
            raise Exception("No page loaded")

        return self._html_parser.extract_links(
            self._state.current_dom,
            base_url=self._state.current_url
        )

    def getForms(self) -> List[Dict[str, Any]]:
        """
        Get all forms from current page

        Returns:
            List of form dictionaries

        Raises:
            Exception: If no page loaded
        """
        if not self._state.current_dom:
            raise Exception("No page loaded")

        return self._html_parser.extract_forms(
            self._state.current_dom,
            base_url=self._state.current_url
        )

    def getImages(self) -> List[Dict[str, Any]]:
        """
        Get all images from current page

        Returns:
            List of image dictionaries

        Raises:
            Exception: If no page loaded
        """
        if not self._state.current_dom:
            raise Exception("No page loaded")

        return self._html_parser.extract_images(
            self._state.current_dom,
            base_url=self._state.current_url
        )

    # ========== Low Priority Methods ==========

    async def submit(
        self,
        form_selector: str,
        data: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Submit a form

        Args:
            form_selector: CSS selector for the form
            data: Form data to override default values

        Returns:
            Dictionary with submission result

        Raises:
            Exception: If form not found or no page loaded
        """
        if not self._state.current_dom:
            raise Exception("No page loaded")

        element = self._html_parser.find_element(
            self._state.current_dom,
            form_selector,
            "css"
        )

        if not element:
            raise Exception(f"Form not found: {form_selector}")

        if element.name != "form":
            raise Exception(f"Element is not a form: {form_selector}")

        # Get form info by extracting from the element directly
        action = element.get('action', '')
        method = element.get('method', 'GET').upper()

        # Resolve action URL
        if action and self._state.current_url:
            from urllib.parse import urljoin
            action = urljoin(self._state.current_url, action)

        if not action:
            action = self._state.current_url

        # Extract fields from the form element
        fields = []
        for input_tag in element.find_all('input'):
            field_info = {
                'name': input_tag.get('name', ''),
                'type': input_tag.get('type', 'text'),
                'value': input_tag.get('value', ''),
            }
            if field_info['name']:
                fields.append(field_info)

        for select_tag in element.find_all('select'):
            field_info = {
                'name': select_tag.get('name', ''),
                'type': 'select',
                'value': '',
            }
            if field_info['name']:
                fields.append(field_info)

        for textarea_tag in element.find_all('textarea'):
            field_info = {
                'name': textarea_tag.get('name', ''),
                'type': 'textarea',
                'value': textarea_tag.get_text(strip=True),
            }
            if field_info['name']:
                fields.append(field_info)

        target_form = {
            'action': action,
            'method': method,
            'fields': fields,
        }

        # Build form data
        form_data = {}
        for field in target_form["fields"]:
            field_name = field["name"]
            field_value = field["value"]

            # Override with provided data
            if data and field_name in data:
                field_value = data[field_name]

            if field_name and field_value:
                form_data[field_name] = field_value

        # Get action URL
        action = target_form["action"]
        if not action:
            action = self._state.current_url

        # Submit based on method
        method = target_form["method"].lower()

        if method == "post":
            response = await self._http_client.post(action, data=form_data)
        else:  # GET
            # Add query parameters to URL
            from urllib.parse import urlencode, urlparse, ParseResult
            parsed = urlparse(action)
            query = urlencode(form_data)
            new_query = f"{parsed.query}&{query}" if parsed.query else query
            action = ParseResult(
                parsed.scheme, parsed.netloc, parsed.path,
                parsed.params, new_query, parsed.fragment
            ).geturl()

            response = await self._http_client.get(action)

        # Return response
        html = response.text
        soup = self._html_parser.parse(html)
        title = self._html_parser.extract_title(soup)

        self._state.current_url = str(response.url)
        self._state.current_html = html
        self._state.current_dom = soup
        self._state.title = title
        self._state.status_code = response.status_code

        return {
            "url": self._state.current_url,
            "status": response.status_code,
            "html": html,
            "title": title
        }

    def scroll(
        self,
        direction: Literal["up", "down", "left", "right"],
        amount: int = 100
    ) -> Dict[str, Any]:
        """
        Simulate page scrolling (informational only in terminal browser)

        Args:
            direction: Scroll direction ('up', 'down', 'left', 'right')
            amount: Scroll amount in pixels

        Returns:
            Dictionary with scroll info

        Raises:
            Exception: If invalid direction
        """
        if direction not in ("up", "down", "left", "right"):
            raise Exception(f"Invalid direction: {direction}")

        # Note: Terminal browser doesn't actually scroll, but we
        # track scroll position for reference
        return {
            "direction": direction,
            "amount": amount,
            "viewport": {
                "width": self._state.viewport_width,
                "height": self._state.viewport_height
            }
        }

    def setViewport(self, width: int, height: int) -> Dict[str, Any]:
        """
        Set viewport dimensions

        Args:
            width: Viewport width in pixels
            height: Viewport height in pixels

        Returns:
            Dictionary with new viewport settings
        """
        self._state.viewport_width = width
        self._state.viewport_height = height

        return {
            "width": width,
            "height": height
        }

    def searchInPage(self, query: str) -> List[Dict[str, Any]]:
        """
        Search for text in current page

        Args:
            query: Search query string

        Returns:
            List of search results with context

        Raises:
            Exception: If no page loaded
        """
        if not self._state.current_dom:
            raise Exception("No page loaded")

        query_lower = query.lower()
        results = []

        # Search in text nodes
        for element in self._state.current_dom.find_all(string=True):
            text = str(element).strip()
            if query_lower in text.lower():
                # Get surrounding context (parent element)
                parent = element.parent
                if parent:
                    context = parent.get_text(strip=True)
                    # Limit context length
                    if len(context) > 200:
                        # Find query position in context
                        pos = context.lower().find(query_lower)
                        start = max(0, pos - 50)
                        end = min(len(context), pos + len(query) + 50)
                        context = "..." + context[start:end] + "..."

                    results.append({
                        "text": text,
                        "context": context,
                        "tag": parent.name if parent else None
                    })

        self._state.search_query = query
        self._state.search_results = results

        return results

    # ========== Management Methods ==========

    def setCookies(self, cookies: Dict[str, str]) -> Dict[str, str]:
        """
        Set cookies for subsequent requests

        Args:
            cookies: Dictionary of cookie name-value pairs

        Returns:
            Updated cookies dictionary
        """
        self._http_client.set_cookies(cookies)
        return self._http_client.get_cookies()

    def getCookies(self) -> Dict[str, str]:
        """
        Get all stored cookies

        Returns:
            Dictionary of cookie name-value pairs
        """
        return self._http_client.get_cookies()

    def getHistory(self) -> List[Dict[str, Any]]:
        """
        Get full navigation history

        Returns:
            List of history entries
        """
        return self._http_client.get_history()

    async def close(self):
        """Close browser and cleanup resources"""
        await self._http_client.close()

        # Reset state
        self._state = BrowserState()

    # ========== Convenience Methods ==========

    def getState(self) -> Dict[str, Any]:
        """
        Get current browser state

        Returns:
            Dictionary with current state
        """
        return {
            "url": self._state.current_url,
            "title": self._state.title,
            "status": self._state.status_code,
            "viewport": {
                "width": self._state.viewport_width,
                "height": self._state.viewport_height
            },
            "html_loaded": self._state.current_html is not None,
            "history_count": len(self.getHistory()),
            "cookies_count": len(self.getCookies())
        }
