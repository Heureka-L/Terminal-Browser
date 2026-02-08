"""
Browser Window Module
Main terminal browser window that integrates all renderer components.
"""

import asyncio
import sys
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field

from .text_renderer import TextRenderer, RenderConfig
from .interactive import (
    InteractiveRenderer,
    Link,
    FormField,
    Button,
    SearchMatch,
    InteractionMode
)
from .ascii_art import AsciiArtConverter, AsciiArtConfig, Charset, BytesImageSource
from .tui import (
    TUIFramework,
    TUIState,
    TUIInputMode
)

# Import BrowserEngine - make it optional
BrowserEngine = None
try:
    from ..browser.engine import BrowserEngine as _BrowserEngine
    BrowserEngine = _BrowserEngine
    BROWSER_AVAILABLE = True
except ImportError:
    BrowserEngine = None
    BROWSER_AVAILABLE = False


class BrowserWindow:
    """
    Main browser window for terminal-based web browsing.

    Integrates text rendering, interactive controls, ASCII art,
    and the TUI framework with the browser engine.
    """

    def __init__(
        self,
        browser_engine: Optional[BrowserEngine] = None,
        width: int = 80,
        height: int = 24,
        enable_colors: bool = True
    ):
        """
        Initialize browser window

        Args:
            browser_engine: BrowserEngine instance (optional)
            width: Terminal width
            height: Terminal height
            enable_colors: Enable color output
        """
        # Browser engine
        self._browser = browser_engine

        # Renderers
        self._text_renderer = TextRenderer(
            RenderConfig(
                enable_colors=enable_colors,
                width=width,
                height=height
            )
        )
        self._interactive = InteractiveRenderer(width=width)

        # ASCII art converter
        self._ascii_converter = AsciiArtConverter(
            AsciiArtConfig(
                terminal_width=width,
                colored=enable_colors
            )
        )

        # TUI framework
        self._tui = TUIFramework()
        self._tui.set_render_callback(self._render_page_content)

        # Bind keys
        self._bind_keys()

        # State
        self._current_html: Optional[str] = None
        self._rendered_content: List[str] = []
        self._last_rendered_url: Optional[str] = None
        self._images_shown: set = set()

        # Page state
        self._page_content: List[str] = []

    # ========== Lifecycle ==========

    async def start(self):
        """Start browser window"""
        # Initialize browser engine if provided
        if self._browser:
            try:
                await self._browser.__aenter__()
            except Exception:
                pass

        # Start TUI
        self._tui.start()

    async def stop(self):
        """Stop browser window"""
        self._tui.stop()

        # Close browser engine if provided
        if self._browser:
            try:
                await self._browser.close()
            except Exception:
                pass

    # ========== Navigation ==========

    async def navigate(self, url: str):
        """
        Navigate to a URL

        Args:
            url: Target URL
        """
        if not self._browser:
            self._show_error("No browser engine available")
            return

        try:
            # Update status
            self._tui.state.status_message = f"Loading {url}..."
            self._tui.state.status_type = "info"
            self._render()

            # Navigate
            result = await self._browser.navigate(url)

            # Update state
            self._tui.state.current_url = result["url"]
            self._tui.state.page_title = result.get("title", "Untitled")
            self._current_html = result.get("html", "")

            # Clear interactive elements
            self._interactive.clear_all()
            self._images_shown.clear()

            # Parse and render page
            await self._parse_and_render_page()

            # Update status
            self._tui.state.status_message = ""
            self._tui.state.status_type = "info"

            # Reset scroll
            self._tui.state.scroll_position = 0

        except Exception as e:
            error_msg = f"Failed to load {url}: {str(e)}"
            self._show_error(error_msg)

    async def back(self):
        """Go back in history"""
        if not self._browser:
            return

        try:
            result = await self._browser.back()
            if result:
                await self._update_page_state(result)
        except Exception as e:
            self._show_error(f"Failed to go back: {str(e)}")

    async def forward(self):
        """Go forward in history"""
        if not self._browser:
            return

        try:
            result = await self._browser.forward()
            if result:
                await self._update_page_state(result)
        except Exception as e:
            self._show_error(f"Failed to go forward: {str(e)}")

    async def reload(self):
        """Reload current page"""
        if not self._browser or not self._tui.state.current_url:
            return

        try:
            self._tui.state.status_message = "Reloading..."
            self._tui.state.status_type = "info"
            self._render()

            url = self._tui.state.current_url
            result = await self._browser.reload()
            await self._update_page_state(result)

            self._tui.state.status_message = ""
            self._tui.state.status_type = "info"

        except Exception as e:
            self._show_error(f"Failed to reload: {str(e)}")

    async def _update_page_state(self, result: Dict[str, Any]):
        """
        Update page state from navigation result

        Args:
            result: Navigation result dict
        """
        self._tui.state.current_url = result["url"]
        self._tui.state.page_title = result.get("title", "Untitled")
        self._current_html = result.get("html", "")

        # Clear interactive elements
        self._interactive.clear_all()
        self._images_shown.clear()

        # Parse and render page
        await self._parse_and_render_page()

        # Reset scroll
        self._tui.state.scroll_position = 0

    # ========== Page parsing and rendering ==========

    async def _parse_and_render_page(self):
        """Parse HTML and render page content"""
        if not self._current_html:
            self._page_content = [self._text_renderer.render_info("No content to display")]
            return

        from bs4 import BeautifulSoup

        try:
            # Parse HTML
            soup = BeautifulSoup(self._current_html, 'lxml')

            # Build content lines
            content = []
            self._render_soup(soup, content)

            self._page_content = content

            # Calculate max scroll
            region = self._tui.get_region("content")
            content_height = len(content)
            viewport_height = region.height if region else 20
            self._tui.state.max_scroll = max(0, content_height - viewport_height)

        except Exception as e:
            error_msg = f"Error parsing page: {str(e)}"
            self._page_content = [self._text_renderer.render_error(error_msg)]

    def _render_soup(self, soup, content: List[str], indent: int = 0):
        """
        Render BeautifulSoup object to content lines

        Args:
            soup: BeautifulSoup object or element
            content: Content lines list to append to
            indent: Indentation level
        """
        indent_str = " " * indent

        # Handle different types
        if hasattr(soup, 'name') and soup.name:
            # Tag
            tag_name = soup.name.lower()

            # Block tags
            if tag_name in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
                text = soup.get_text(strip=True)
                level = int(tag_name[1])
                content.append(indent_str + self._text_renderer.render_header(text, level))

            elif tag_name == 'p':
                text = soup.get_text(strip=True)
                if text:
                    wrapped = self._text_renderer.wrap_text(text)
                    for line in wrapped:
                        content.append(indent_str + line)
                    content.append("")

            elif tag_name in ('ul', 'ol'):
                ordered = tag_name == 'ol'
                items = []
                for li in soup.find_all('li', recursive=False):
                    items.append(li.get_text(strip=True))
                content.append(indent_str + self._text_renderer.render_list(
                    items, ordered, indent=indent
                ))

            elif tag_name == 'a':
                text = soup.get_text(strip=True)
                href = soup.get('href', '')

                if text and href:
                    # Add to interactive renderer
                    line_num = len(content)
                    self._interactive.add_link(text, href, line=line_num, col=indent + 3)

                    # Render link
                    link = self._interactive.get_link_by_index(self._interactive.get_all_links()[-1].id)
                    content.append(indent_str + self._interactive.render_link(link))

            elif tag_name == 'strong' or tag_name == 'b':
                text = soup.get_text(strip=True)
                styled = self._text_renderer.apply_style(text, self._text_renderer.Style.BOLD)
                content.append(indent_str + styled)

            elif tag_name == 'em' or tag_name == 'i':
                text = soup.get_text(strip=True)
                styled = self._text_renderer.apply_style(text, self._text_renderer.Style.ITALIC)
                content.append(indent_str + styled)

            elif tag_name == 'code':
                text = soup.get_text(strip=True)
                styled = self._text_renderer.apply_color(text, self._text_renderer.config.code_color)
                content.append(indent_str + styled)

            elif tag_name == 'pre':
                text = soup.get_text()
                content.append(indent_str + self._text_renderer.render_code(text))

            elif tag_name == 'blockquote':
                text = soup.get_text(strip=True)
                quoted = self._text_renderer.render_quote(text)
                content.append(indent_str + quoted)

            elif tag_name == 'hr':
                content.append(indent_str + "─" * min(80, self._text_renderer.config.width))

            elif tag_name == 'img':
                src = soup.get('src', '')
                alt = soup.get('alt', '[Image]')

                if src:
                    content.append(indent_str + f"[{alt}]")
                    content.append(indent_str + f"  Image: {src[:60]}...")

                    # Try to convert to ASCII art if it's a small image
                    # (Only attempt for data URIs to avoid network requests)
                    if src.startswith('data:image') and len(src) < 50000:  # Limit size
                        try:
                            parts = src.split(',', 1)
                            if len(parts) == 2:
                                base64_data = parts[1]
                                ascii_art = self._ascii_converter.convert_base64(
                                    base64_data,
                                    width=40
                                )
                                art_lines = ascii_art.split('\n')
                                content.append(indent_str + "┌" + "─" * 40 + "┐")
                                for line in art_lines:
                                    content.append(indent_str + "│" + line.ljust(40) + "│")
                                content.append(indent_str + "└" + "─" * 40 + "┘")
                        except Exception:
                            pass
                else:
                    content.append(indent_str + f"[{alt}]")

            elif tag_name in ('div', 'section', 'article', 'nav', 'main'):
                # Container tags - render children
                for child in soup.children:
                    self._render_soup(child, content, indent)

            elif tag_name in ('span', 'small'):
                # Inline tags - render children
                for child in soup.children:
                    self._render_soup(child, content, indent)

            elif tag_name == 'form':
                # Form tag - add interactive form fields
                for input_elem in soup.find_all(['input', 'textarea', 'select', 'button']):
                    input_type = input_elem.get('type', 'text')
                    name = input_elem.get('name', '')
                    value = input_elem.get('value', '')
                    placeholder = input_elem.get('placeholder', 'Enter value')

                    if name and input_type != 'submit':
                        field = self._interactive.add_form_field(
                            name=name,
                            field_type=input_type,
                            value=value,
                            placeholder=placeholder
                        )
                        line_num = len(content)
                        content.append(indent_str + self._interactive.render_form_field(field))

            # Render children
            children_processed = False
            for child in soup.contents:
                if hasattr(child, 'name'):
                    self._render_soup(child, content, indent)
                    children_processed = True

            # For leaf tags with direct text content
            if not children_processed:
                text = soup.get_text(strip=True)
                if text and soup.parent.name not in ['p', 'div', 'span', 'strong', 'em', 'code', 'a']:
                    content.append(indent_str + text)

        elif hasattr(soup, '__iter__') and not isinstance(soup, str):
            # Iterable (NavigableString children)
            for child in soup:
                self._render_soup(child, content, indent)

        elif isinstance(soup, str):
            # Text node
            text = soup.strip()
            if text:
                content.append(indent_str + text)

    # ========== Rendering ==========

    def _render_page_content(self, state: TUIState) -> str:
        """
        Render page content (callback for TUI)

        Args:
            state: Current TUI state

        Returns:
            Rendered content string
        """
        # Add link index
        lines = []
        for i, line in enumerate(self._page_content):
            lines.append(line)

        return "\n".join(lines)

    def _render(self):
        """Render the browser window"""
        self._tui.render()

    # ========== Key bindings ==========

    def _bind_keys(self):
        """Bind keyboard keys to actions"""
        from .interactive import Key

        # Navigation
        self._tui.bind_key("j", self._scroll_down)
        self._tui.bind_key("k", self._scroll_up)
        self._tui.bind_key(" ", self._scroll_page_down)

        # Link navigation
        self._tui.bind_key("\t", self._next_link)
        self._tui.bind_key("\x1b[Z", self._prev_link)  # Shift+Tab

        # Search
        self._tui.bind_key("n", self._next_search_match)
        self._tui.bind_key("N", self._prev_search_match)

        # Numbers for link selection (1-9)
        for i in range(1, 10):
            self._tui.bind_key(str(i), lambda n=i: self._open_link_by_number(n))

        # Enter
        self._tui.bind_key("\r", self._enter_key)

        # Escape
        self._tui.bind_key("\x1b", self._escape_key)

    def _scroll_down(self):
        """Scroll down one line"""
        self._tui._scroll_down(1)

    def _scroll_up(self):
        """Scroll up one line"""
        self._tui._scroll_up(1)

    def _scroll_page_down(self):
        """Scroll down one page"""
        self._tui._scroll_page_down()

    def _next_link(self):
        """Select next link"""
        link = self._interactive.select_next_link()
        if link:
            self._tui.state.status_message = f"Link: {link.text[:50]}"
            self._tui.state.status_type = "info"

    def _prev_link(self):
        """Select previous link"""
        link = self._interactive.select_prev_link()
        if link:
            self._tui.state.status_message = f"Link: {link.text[:50]}"
            self._tui.state.status_type = "info"

    def _open_link_by_number(self, link_num: int):
        """Open link by number (1-9)"""
        link = self._interactive.get_link_by_index(link_num)
        if link:
            asyncio.create_task(self._open_link(link))

    async def _open_link(self, link: Link):
        """
        Open a link

        Args:
            link: Link to open
        """
        # Mark as visited
        link.visited = True

        # Navigate to URL
        await self.navigate(link.url)

    def _next_search_match(self):
        """Go to next search match"""
        match = self._interactive.next_match()
        if match:
            self._tui.state.current_match_index = self._tui.state.current_match_index + 1
            # Scroll to match location
            region = self._tui.get_region("content")
            if region:
                target_line = match.line
                current_line = self._tui.state.scroll_position
                if target_line < current_line or target_line >= current_line + region.height:
                    self._tui.state.scroll_position = max(0, target_line - region.height // 2)

    def _prev_search_match(self):
        """Go to previous search match"""
        match = self._interactive.prev_match()
        if match:
            self._tui.state.current_match_index = self._tui.state.current_match_index - 1
            # Scroll to match location
            region = self._tui.get_region("content")
            if region:
                target_line = match.line
                current_line = self._tui.state.scroll_position
                if target_line < current_line or target_line >= current_line + region.height:
                    self._tui.state.scroll_position = max(0, target_line - region.height // 2)

    def _enter_key(self):
        """Handle Enter key"""
        mode = self._tui.state.input_mode

        if mode == TUIInputMode.NORMAL:
            # Open selected link
            link = self._interactive.get_link_by_index(self._interactive._selected_link_id)
            if link:
                asyncio.create_task(self._open_link(link))
        elif mode == TUIInputMode.SEARCH:
            self._tui._handle_search_key("\r")

    def _escape_key(self):
        """Handle Escape key"""
        mode = self._tui.state.input_mode

        if mode == TUIInputMode.SEARCH:
            # Cancel search
            self._tui.state.input_mode = TUIInputMode.NORMAL
            self._interactive.clear_search_matches()

    # ========== Search ==========

    async def search_in_page(self, query: str):
        """
        Search for text in current page

        Args:
            query: Search query
        """
        if not self._browser:
            return

        try:
            # Clear previous matches
            self._interactive.clear_search_matches()

            # Use browser engine's search
            results = self._browser.searchInPage(query)

            # Add matches to interactive renderer
            for result in results:
                self._interactive.add_search_match(
                    text=result["text"],
                    line=0,  # Would need proper line tracking
                    start_col=0,
                    end_col=len(result["text"]),
                    context=result.get("context", "")
                )

            # Update state
            self._tui.state.search_query = query
            self._tui.state.current_match_index = 0
            self._tui.state.total_matches = len(results)

            if results:
                self._tui.state.status_message = f"Found {len(results)} matches for '{query}'"
                self._tui.state.status_type = "success"
            else:
                self._tui.state.status_message = f"No matches found for '{query}'"
                self._tui.state.status_type = "warning"

        except Exception as e:
            self._show_error(f"Search failed: {str(e)}")

    # ========== Helpers ==========

    def _show_error(self, message: str):
        """
        Show error message

        Args:
            message: Error message
        """
        self._tui.state.status_message = message
        self._tui.state.status_type = "error"
        self._tui.state.scroll_position = 0


# ========== Convenience functions ==========

async def run_browser(
    initial_url: Optional[str] = None,
    width: int = 80,
    height: int = 24,
    proxy: Optional[str] = None
):
    """
    Convenience function to run the browser

    Args:
        initial_url: Initial URL to load (optional)
        width: Terminal width
        height: Terminal height
        proxy: Proxy URL
    """
    # Create browser engine
    engine = BrowserEngine(proxy=proxy)

    # Create browser window
    window = BrowserWindow(
        browser_engine=engine,
        width=width,
        height=height,
        enable_colors=True
    )

    try:
        # Start
        await window.start()

        # Load initial URL if provided
        if initial_url:
            await window.navigate(initial_url)

        # Keep running (TUI handles the loop)
        # The window will stop when user presses 'q'

    finally:
        await window.stop()
