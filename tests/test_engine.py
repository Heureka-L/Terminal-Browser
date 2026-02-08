"""
Unit Tests for Browser Engine
"""

import pytest
from src.browser.engine import BrowserEngine, BrowserState


class TestBrowserState:
    """Test BrowserState dataclass"""

    def test_default_state(self):
        """Test default browser state"""
        state = BrowserState()

        assert state.current_url is None
        assert state.current_html is None
        assert state.current_dom is None
        assert state.title is None
        assert state.status_code is None
        assert state.viewport_width == 1280
        assert state.viewport_height == 720
        assert state.search_query is None
        assert state.search_results == []

    def test_custom_state(self):
        """Test custom browser state"""
        state = BrowserState(
            current_url="https://example.com",
            title="Example"
        )

        assert state.current_url == "https://example.com"
        assert state.title == "Example"


class TestBrowserEngine:
    """Test BrowserEngine functionality"""

    @pytest.fixture
    def engine(self):
        return BrowserEngine()

    def test_initialization(self):
        """Test engine initialization"""
        engine = BrowserEngine()

        assert engine._http_client is not None
        assert engine._html_parser is not None
        assert engine._state.current_url is None

    def test_initialization_with_options(self):
        """Test initialization with custom options"""
        from src.browser.client import RequestOptions

        options = RequestOptions(user_agent="Custom/1.0", timeout=10.0)
        engine = BrowserEngine(base_options=options, proxy="http://test.com")

        assert engine._http_client.base_options.user_agent == "Custom/1.0"
        assert engine._http_client.proxy == "http://test.com"

    def test_initialization_with_parser_type(self):
        """Test initialization with custom parser"""
        engine = BrowserEngine(parser_type="html.parser")

        assert engine._html_parser.parser == "html.parser"

    @pytest.mark.asyncio
    async def test_context_manager(self, engine):
        """Test async context manager"""
        async with engine:
            assert engine is not None

    def test_get_state_empty(self, engine):
        """Test getting state when empty"""
        state = engine.getState()

        assert state["url"] is None
        assert state["html_loaded"] is False
        assert state["history_count"] == 0
        assert state["cookies_count"] == 0

    # ========== High Priority Methods Tests ==========

    @pytest.mark.asyncio
    async def test_navigate(self, engine):
        """Test navigation to a URL"""
        result = await engine.navigate("https://httpbin.org/html")

        assert result["status"] == 200
        assert "html" in result
        assert result["url"] is not None
        assert engine._state.current_url is not None
        assert engine._state.current_html is not None
        assert engine._state.current_dom is not None

    @pytest.mark.asyncio
    async def test_navigate_redirect(self, engine):
        """Test navigation with redirect"""
        result = await engine.navigate("https://httpbin.org/relative-redirect/1")

        assert result["status"] == 200
        assert result["url"] is not None

    @pytest.mark.asyncio
    async def test_navigate_preserves_cookies(self, engine):
        """Test that cookies are preserved across navigation"""
        engine.setCookies({"session": "test123"})

        await engine.navigate("https://httpbin.org/cookies")

        assert "session" in engine.getCookies()

    @pytest.mark.asyncio
    async def test_back_navigation(self, engine):
        """Test going back in history"""
        await engine.navigate("https://httpbin.org/html")
        await engine.navigate("https://httpbin.org/links/10")

        current_url = engine._state.current_url

        result = await engine.back()

        assert result is not None
        # URL should be from previous navigation
        assert result["url"] != current_url

    @pytest.mark.asyncio
    async def test_back_no_history(self, engine):
        """Test going back when no history"""
        await engine.navigate("https://httpbin.org/html")

        result = await engine.back()
        assert result is None

    @pytest.mark.asyncio
    async def test_forward_navigation(self, engine):
        """Test going forward in history"""
        await engine.navigate("https://httpbin.org/html")
        await engine.navigate("https://httpbin.org/links/10")
        await engine.back()

        result = await engine.forward()

        assert result is not None
        assert result["url"] is not None

    @pytest.mark.asyncio
    async def test_forward_no_future(self, engine):
        """Test going forward when at end of history"""
        await engine.navigate("https://httpbin.org/html")

        result = await engine.forward()
        assert result is None

    @pytest.mark.asyncio
    async def test_reload(self, engine):
        """Test reloading current page"""
        await engine.navigate("https://httpbin.org/html")

        first_url = engine._state.current_url
        result = await engine.reload()

        assert result["status"] == 200
        assert result["url"] == first_url

    @pytest.mark.asyncio
    async def test_reload_no_page(self, engine):
        """Test reloading when no page loaded"""
        with pytest.raises(Exception, match="No page loaded"):
            await engine.reload()

    # ========== Extract Tests ==========

    @pytest.mark.asyncio
    async def test_extract_all(self, engine):
        """Test extract mode 'all'"""
        await engine.navigate("https://httpbin.org/html")

        result = await engine.extract("all")

        assert "title" in result
        assert "text" in result
        assert "links" in result
        assert "images" in result
        assert "forms" in result
        assert "meta" in result

    @pytest.mark.asyncio
    async def test_extract_links(self, engine):
        """Test extract mode 'links'"""
        await engine.navigate("https://httpbin.org/links/10")

        result = await engine.extract("links")

        assert "links" in result
        assert isinstance(result["links"], list)

    @pytest.mark.asyncio
    async def test_extract_images(self, engine):
        """Test extract mode 'images'"""
        await engine.navigate("https://httpbin.org/html")

        result = await engine.extract("images")

        assert "images" in result
        assert isinstance(result["images"], list)

    @pytest.mark.asyncio
    async def test_extract_forms(self, engine):
        """Test extract mode 'forms'"""
        await engine.navigate("https://httpbin.org/forms/post")

        result = await engine.extract("forms")

        assert "forms" in result
        assert isinstance(result["forms"], list)

    @pytest.mark.asyncio
    async def test_extract_text(self, engine):
        """Test extract mode 'text'"""
        await engine.navigate("https://httpbin.org/html")

        result = await engine.extract("text")

        assert "title" in result
        assert "text" in result
        assert "meta" in result

    @pytest.mark.asyncio
    async def test_extract_invalid_mode(self, engine):
        """Test extract with invalid mode"""
        await engine.navigate("https://httpbin.org/html")

        with pytest.raises(Exception, match="Invalid extraction mode"):
            await engine.extract("invalid")

    @pytest.mark.asyncio
    async def test_extract_no_page(self, engine):
        """Test extract when no page loaded"""
        with pytest.raises(Exception, match="No page loaded"):
            await engine.extract("all")

    # ========== GetHtml and getText Tests ==========

    @pytest.mark.asyncio
    async def test_getHtml(self, engine):
        """Test getting HTML"""
        await engine.navigate("https://httpbin.org/html")

        html = engine.getHtml()

        assert isinstance(html, str)
        assert "<html" in html

    @pytest.mark.asyncio
    async def test_getHtml_no_page(self, engine):
        """Test getting HTML when no page loaded"""
        with pytest.raises(Exception, match="No page loaded"):
            engine.getHtml()

    @pytest.mark.asyncio
    async def test_getText(self, engine):
        """Test getting text"""
        await engine.navigate("https://httpbin.org/html")

        text = engine.getText()

        assert isinstance(text, str)
        assert len(text) > 0

    @pytest.mark.asyncio
    async def test_getText_no_page(self, engine):
        """Test getting text when no page loaded"""
        with pytest.raises(Exception, match="No page loaded"):
            engine.getText()

    # ========== Medium Priority Methods Tests ==========

    @pytest.mark.asyncio
    async def test_click_link(self, engine):
        """Test clicking a link"""
        await engine.navigate("https://httpbin.org/links/10")

        result = engine.click("a:nth-child(1)")

        assert result["type"] == "a"
        assert "href" in result
        assert "text" in result
        assert "attributes" in result

    @pytest.mark.asyncio
    async def test_click_no_element(self, engine):
        """Test clicking non-existent element"""
        await engine.navigate("https://httpbin.org/html")

        with pytest.raises(Exception, match="Element not found"):
            engine.click("#nonexistent")

    @pytest.mark.asyncio
    async def test_click_no_page(self, engine):
        """Test clicking when no page loaded"""
        with pytest.raises(Exception, match="No page loaded"):
            engine.click("#test")

    @pytest.mark.asyncio
    async def test_input_field(self, engine):
        """Test setting input field value"""
        await engine.navigate("https://httpbin.org/forms/post")

        result = engine.input("input[name='custname']", "John Doe")

        assert result["type"] == "input"
        assert result["value"] == "John Doe"
        assert "attributes" in result

    @pytest.mark.asyncio
    async def test_input_no_element(self, engine):
        """Test input on non-existent element"""
        await engine.navigate("https://httpbin.org/forms/post")

        with pytest.raises(Exception, match="Element not found"):
            engine.input("#nonexistent", "value")

    @pytest.mark.asyncio
    async def test_input_non_input_element(self, engine):
        """Test input on non-input element"""
        await engine.navigate("https://httpbin.org/html")

        with pytest.raises(Exception, match="Element is not an input field"):
            engine.input("h1", "value")

    @pytest.mark.asyncio
    async def test_input_no_page(self, engine):
        """Test input when no page loaded"""
        with pytest.raises(Exception, match="No page loaded"):
            engine.input("#test", "value")

    @pytest.mark.asyncio
    async def test_getLinks(self, engine):
        """Test getting all links"""
        await engine.navigate("https://httpbin.org/links/10")

        links = engine.getLinks()

        assert isinstance(links, list)
        assert len(links) > 0
        assert "url" in links[0]
        assert "text" in links[0]

    @pytest.mark.asyncio
    async def test_getLinks_no_page(self, engine):
        """Test getting links when no page loaded"""
        with pytest.raises(Exception, match="No page loaded"):
            engine.getLinks()

    @pytest.mark.asyncio
    async def test_getForms(self, engine):
        """Test getting all forms"""
        await engine.navigate("https://httpbin.org/forms/post")

        forms = engine.getForms()

        assert isinstance(forms, list)
        assert len(forms) > 0
        assert "action" in forms[0]
        assert "method" in forms[0]
        assert "fields" in forms[0]

    @pytest.mark.asyncio
    async def test_getForms_no_page(self, engine):
        """Test getting forms when no page loaded"""
        with pytest.raises(Exception, match="No page loaded"):
            engine.getForms()

    @pytest.mark.asyncio
    async def test_getImages(self, engine):
        """Test getting all images"""
        await engine.navigate("https://httpbin.org/html")

        images = engine.getImages()

        assert isinstance(images, list)

    @pytest.mark.asyncio
    async def test_getImages_no_page(self, engine):
        """Test getting images when no page loaded"""
        with pytest.raises(Exception, match="No page loaded"):
            engine.getImages()

    # ========== Low Priority Methods Tests ==========

    @pytest.mark.asyncio
    async def test_submit_form(self, engine):
        """Test submitting a form"""
        await engine.navigate("https://httpbin.org/forms/post")

        result = await engine.submit("form", {"custname": "Test User"})

        assert result["status"] == 200
        assert result["url"] is not None
        assert "html" in result

    @pytest.mark.asyncio
    async def test_submit_no_form(self, engine):
        """Test submitting non-existent form"""
        await engine.navigate("https://httpbin.org/html")

        with pytest.raises(Exception, match="Form not found"):
            await engine.submit("#nonexistent")

    @pytest.mark.asyncio
    async def test_submit_no_page(self, engine):
        """Test submitting when no page loaded"""
        with pytest.raises(Exception, match="No page loaded"):
            await engine.submit("form")

    def test_scroll_down(self, engine):
        """Test scrolling down"""
        result = engine.scroll("down", 100)

        assert result["direction"] == "down"
        assert result["amount"] == 100
        assert "viewport" in result

    def test_scroll_up(self, engine):
        """Test scrolling up"""
        result = engine.scroll("up", 50)

        assert result["direction"] == "up"
        assert result["amount"] == 50

    def test_scroll_invalid_direction(self, engine):
        """Test scroll with invalid direction"""
        with pytest.raises(Exception, match="Invalid direction"):
            engine.scroll("diagonal", 100)

    def test_setViewport(self, engine):
        """Test setting viewport"""
        result = engine.setViewport(1920, 1080)

        assert result["width"] == 1920
        assert result["height"] == 1080
        assert engine._state.viewport_width == 1920
        assert engine._state.viewport_height == 1080

    @pytest.mark.asyncio
    async def test_searchInPage(self, engine):
        """Test searching in page"""
        await engine.navigate("https://httpbin.org/html")

        results = engine.searchInPage("Herman")

        assert isinstance(results, list)
        if results:
            assert "text" in results[0]
            assert "context" in results[0]

    @pytest.mark.asyncio
    async def test_searchInPage_no_results(self, engine):
        """Test searching with no results"""
        await engine.navigate("https://httpbin.org/html")

        results = engine.searchInPage("random_nonexistent_text")

        assert isinstance(results, list)
        assert len(results) == 0

    @pytest.mark.asyncio
    async def test_searchInPage_no_page(self, engine):
        """Test searching when no page loaded"""
        with pytest.raises(Exception, match="No page loaded"):
            engine.searchInPage("test")

    # ========== Management Methods Tests ==========

    def test_setCookies(self, engine):
        """Test setting cookies"""
        result = engine.setCookies({"session": "abc123"})

        assert result["session"] == "abc123"

    def test_setCookies_multiple(self, engine):
        """Test setting multiple cookies"""
        engine.setCookies({"session": "abc123"})
        result = engine.setCookies({"user": "john"})

        assert result["session"] == "abc123"
        assert result["user"] == "john"

    def test_getCookies(self, engine):
        """Test getting cookies"""
        engine.setCookies({"session": "abc123"})

        cookies = engine.getCookies()

        assert cookies["session"] == "abc123"

    def test_getCookies_empty(self, engine):
        """Test getting cookies when empty"""
        cookies = engine.getCookies()

        assert len(cookies) == 0

    @pytest.mark.asyncio
    async def test_getHistory(self, engine):
        """Test getting history"""
        await engine.navigate("https://httpbin.org/html")
        await engine.navigate("https://httpbin.org/links/10")

        history = engine.getHistory()

        assert isinstance(history, list)
        assert len(history) >= 2
        assert "url" in history[0]
        assert "timestamp" in history[0]

    @pytest.mark.asyncio
    async def test_getHistory_empty(self, engine):
        """Test getting history when empty"""
        history = engine.getHistory()

        assert isinstance(history, list)
        assert len(history) == 0

    @pytest.mark.asyncio
    async def test_close(self, engine):
        """Test closing browser"""
        await engine.navigate("https://httpbin.org/html")

        await engine.close()

        assert engine._state.current_url is None
        assert engine._state.current_html is None

    @pytest.mark.asyncio
    async def test_getState_after_navigation(self, engine):
        """Test getting state after navigation"""
        await engine.navigate("https://httpbin.org/html")

        state = engine.getState()

        assert state["url"] is not None
        assert state["status"] == 200
        assert state["html_loaded"] is True
        assert state["history_count"] >= 1

    @pytest.mark.asyncio
    async def test_getState_with_cookies(self, engine):
        """Test getting state with cookies"""
        engine.setCookies({"test": "value"})
        await engine.navigate("https://httpbin.org/html")

        state = engine.getState()

        assert state["cookies_count"] == 1

    @pytest.mark.asyncio
    async def test_getState_with_viewport(self, engine):
        """Test getting state with custom viewport"""
        engine.setViewport(1920, 1080)
        await engine.navigate("https://httpbin.org/html")

        state = engine.getState()

        assert state["viewport"]["width"] == 1920
        assert state["viewport"]["height"] == 1080

    # ========== Integration Tests ==========

    @pytest.mark.asyncio
    async def test_browsing_workflow(self, engine):
        """Test complete browsing workflow"""
        # Navigate to page
        result1 = await engine.navigate("https://httpbin.org/html")
        assert result1["status"] == 200

        # Extract data
        data = await engine.extract("all")
        assert "title" in data

        # Navigate to another page
        result2 = await engine.navigate("https://httpbin.org/links/10")
        assert result2["status"] == 200

        # Go back
        result3 = await engine.back()
        assert result3 is not None

        # Go forward
        result4 = await engine.forward()
        assert result4 is not None

        # Get links
        links = engine.getLinks()
        assert len(links) > 0

        # Reload
        result5 = await engine.reload()
        assert result5["status"] == 200

        # Close
        await engine.close()

    @pytest.mark.asyncio
    async def test_form_submission_workflow(self, engine):
        """Test complete form submission workflow"""
        # Navigate to form
        await engine.navigate("https://httpbin.org/forms/post")

        # Fill form (simulated)
        engine.input("input[name='custname']", "John Doe")
        engine.input("input[name='custtel']", "555-1234")

        # Submit form
        result = await engine.submit("form", {
            "custname": "Jane Doe",
            "custtel": "555-5678"
        })

        assert result["status"] == 200
        assert result["url"] is not None

    @pytest.mark.asyncio
    async def test_cookie_persistence_workflow(self, engine):
        """Test cookie persistence across requests"""
        # Set cookies
        engine.setCookies({"session": "test123", "user": "john"})

        # Navigate with cookies
        await engine.navigate("https://httpbin.org/cookies")

        # Check cookies persist
        cookies = engine.getCookies()
        assert "session" in cookies
        assert "user" in cookies

    @pytest.mark.asyncio
    async def test_search_workflow(self, engine):
        """Test search workflow"""
        # Navigate to page
        await engine.navigate("https://httpbin.org/html")

        # Search for content
        results = engine.searchInPage("Herman")

        # Verify search state
        assert engine._state.search_query == "Herman"
        assert isinstance(engine._state.search_results, list)

        # Get state includes search info
        state = engine.getState()
        assert state["html_loaded"] is True

    @pytest.mark.asyncio
    async def test_click_and_navigate_workflow(self, engine):
        """Test clicking link and navigating"""
        # Navigate to page with links
        await engine.navigate("https://httpbin.org/links/10")

        # Click on link
        result = engine.click("a:nth-child(1)")

        # Get href
        href = result.get("href")
        assert href is not None

        # Navigate to clicked link
        await engine.navigate(href)

        assert engine._state.status_code == 200

    @pytest.mark.asyncio
    async def test_data_extraction_workflow(self, engine):
        """Test complete data extraction workflow"""
        # Navigate
        await engine.navigate("https://httpbin.org/html")

        # Get HTML
        html = engine.getHtml()
        assert "<html" in html

        # Get text
        text = engine.getText()
        assert len(text) > 0

        # Get links
        links = engine.getLinks()
        assert isinstance(links, list)

        # Get images
        images = engine.getImages()
        assert isinstance(images, list)

        # Get forms
        forms = engine.getForms()
        assert isinstance(forms, list)

        # Extract all at once
        all_data = await engine.extract("all")
        assert "title" in all_data
        assert "links" in all_data
        assert "images" in all_data

    @pytest.mark.asyncio
    async def test_error_handling_no_page_loaded(self, engine):
        """Test error handling when no page loaded"""
        # All these should raise exceptions
        with pytest.raises(Exception, match="No page loaded"):
            engine.getHtml()

        with pytest.raises(Exception, match="No page loaded"):
            engine.getText()

        with pytest.raises(Exception, match="No page loaded"):
            engine.getLinks()

        with pytest.raises(Exception, match="No page loaded"):
            engine.getForms()

        with pytest.raises(Exception, match="No page loaded"):
            engine.getImages()

        with pytest.raises(Exception, match="No page loaded"):
            engine.click("#test")

        with pytest.raises(Exception, match="No page loaded"):
            engine.input("#test", "value")

        with pytest.raises(Exception, match="No page loaded"):
            await engine.extract("all")

        with pytest.raises(Exception, match="No page loaded"):
            engine.searchInPage("test")

        with pytest.raises(Exception, match="No page loaded"):
            await engine.submit("form")
