"""
Test suite for renderer modules.
Tests text_renderer, tui, interactive, ascii_art, and browser_window.
"""

import pytest
import sys
from unittest.mock import Mock, patch, MagicMock

# Add src to path for imports
sys.path.insert(0, '/home/heureka/.openclaw/workspace/terminal-browser/src')


class TestTextRenderer:
    """Tests for TextRenderer class"""

    def test_init(self):
        """Test TextRenderer initialization"""
        from renderer.text_renderer import TextRenderer, RenderConfig

        config = RenderConfig()
        renderer = TextRenderer(config)

        assert renderer._config.enable_colors == True
        assert renderer._config.width == 80
        assert renderer._config.height == 24

    def test_render_empty_text(self):
        """Test rendering empty text"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()
        result = renderer.apply_color("", None, None)
        assert result == ""

    def test_color_codes(self):
        """Test ANSI color codes"""
        from renderer.text_renderer import TextRenderer, Color, RenderConfig

        # Disable colors for testing
        config = RenderConfig(enable_colors=False)
        renderer = TextRenderer(config)

        result = renderer.apply_color("test", Color.RED)

        # Should return plain text when colors disabled
        assert "test" in result

    def test_apply_style(self):
        """Test applying styles"""
        from renderer.text_renderer import TextRenderer, Style, RenderConfig

        renderer = TextRenderer(RenderConfig(enable_styles=False))
        result = renderer.apply_style("test", Style.BOLD)

        assert "test" in result

    def test_wrap_text(self):
        """Test text wrapping"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        text = "This is a long line of text that should be wrapped to multiple lines"
        result = renderer.wrap_text(text, width=20)

        # Should have multiple lines
        assert len(result) > 1

        # Each line should not exceed width (accounting for ANSI codes)
        for line in result:
            clean_line = renderer.strip_ansi_codes(line)
            assert len(clean_line) <= 20

    def test_wrapping_with_indent(self):
        """Test text wrapping with indent"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        text = "This is a long line of text that should be wrapped"
        result = renderer.wrap_text(text, width=20, indent=4, subsequent_indent=4)

        # First line should have indent
        assert result[0].startswith("    ")
        # Subsequent lines should have subsequent indent
        if len(result) > 1:
            assert result[1].startswith("    ")

    def test_truncate_text(self):
        """Test text truncation"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        text = "This is a very long text that needs to be truncated"
        result = renderer.truncate_text(text, max_length=20)

        # Should be <= 22 chars (20 + ellipsis)
        assert len(result) <= 22

    def test_align_text(self):
        """Test text alignment"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        text = "test"
        width = 20

        # Left align
        left = renderer.align_text(text, width, "left")
        assert left.startswith("test")

        # Center align
        center = renderer.align_text(text, width, "center")
        assert center.startswith(" ")

        # Right align
        right = renderer.align_text(text, width, "right")
        assert right.endswith("test")

    def test_render_header(self):
        """Test header rendering"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()
        result = renderer.render_header("Test Header", level=1)

        assert "Test Header" in result

    def test_render_link(self):
        """Test link rendering"""
        from renderer.text_renderer import TextRenderer, RenderConfig

        renderer = TextRenderer(RenderConfig(
            enable_colors=False,
            link_underline=False
        ))

        result = renderer.render_link("Click Here", "http://example.com", display_url=False)
        assert "Click Here" in result

    def test_render_list(self):
        """Test list rendering"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        items = ["Item 1", "Item 2", "Item 3"]
        result = renderer.render_list(items, ordered=False)

        assert "Item 1" in result
        assert "Item 2" in result
        assert "Item 3" in result

    def test_render_ordered_list(self):
        """Test ordered list rendering"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        items = ["Item 1", "Item 2"]
        result = renderer.render_list(items, ordered=True)

        assert "1." in result
        assert "2." in result

    def test_render_table(self):
        """Test table rendering"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        headers = ["Name", "Age", "City"]
        rows = [
            ["Alice", "30", "NYC"],
            ["Bob", "25", "LA"]
        ]

        result = renderer.render_table(headers, rows)

        assert "Name" in result
        assert "Alice" in result
        assert "Bob" in result

    def test_render_code(self):
        """Test code block rendering"""
        from renderer.text_renderer import TextRenderer, RenderConfig

        renderer = TextRenderer(RenderConfig(show_line_numbers=False))

        code = "print('Hello, World!')\nfor i in range(10):\n    print(i)"
        result = renderer.render_code(code)

        assert "print('Hello, World!')" in result
        assert "for i in range(10):" in result

    def test_render_code_with_line_numbers(self):
        """Test code block with line numbers"""
        from renderer.text_renderer import TextRenderer, RenderConfig

        renderer = TextRenderer(RenderConfig(show_line_numbers=True))

        code = "line1\nline2\nline3"
        result = renderer.render_code(code)

        assert "1 │" in result or "1|" in result
        assert "2 │" in result or "2|" in result

    def test_render_quote(self):
        """Test block quote rendering"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        text = "This is a quote"
        result = renderer.render_quote(text)

        assert "This is a quote" in result

    def test_render_progress_bar(self):
        """Test progress bar rendering"""
        from renderer.text_renderer import TextRenderer, RenderConfig

        renderer = TextRenderer(RenderConfig(enable_colors=False))

        result = renderer.render_progress_bar(0.5, width=20)

        assert "%" in result

    def test_render_spinner(self):
        """Test spinner rendering"""
        from renderer.text_renderer import TextRenderer, RenderConfig

        renderer = TextRenderer(RenderConfig(enable_colors=False))

        result = renderer.render_spinner(frame=0)

        assert len(result) == 1

    def test_render_error(self):
        """Test error message rendering"""
        from renderer.text_renderer import TextRenderer, RenderConfig

        renderer = TextRenderer(RenderConfig(enable_colors=False))

        result = renderer.render_error("Something went wrong")

        assert "ERROR" in result
        assert "Something went wrong" in result

    def test_render_success(self):
        """Test success message rendering"""
        from renderer.text_renderer import TextRenderer, RenderConfig

        renderer = TextRenderer(RenderConfig(enable_colors=False))

        result = renderer.render_success("Operation successful")

        assert "SUCCESS" in result

    def test_render_warning(self):
        """Test warning message rendering"""
        from renderer.text_renderer import TextRenderer, RenderConfig

        renderer = TextRenderer(RenderConfig(enable_colors=False))

        result = renderer.render_warning("Warning message")

        assert "WARNING" in result

    def test_html_to_text(self):
        """Test HTML to text conversion"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        html = "<p>Hello <strong>world</strong></p>"
        result = renderer.render_html_text(html)

        assert "<p>" not in result
        assert "<strong>" not in result
        assert "Hello" in result
        assert "world" in result

    def test_paginate(self):
        """Test content pagination"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        text = "\n".join([f"Line {i}" for i in range(1, 51)])
        result = renderer.paginate(text, page=0, page_size=10)

        assert result["total_pages"] == 5
        assert result["has_next"] == True
        assert result["has_prev"] == False
        assert "Line 1" in result["content"]

    def test_paginate_last_page(self):
        """Test last page of pagination"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        text = "\n".join([f"Line {i}" for i in range(1, 51)])
        result = renderer.paginate(text, page=4, page_size=10)

        assert result["current_page"] == 4
        assert result["has_next"] == False
        assert result["has_prev"] == True

    def test_strip_ansi_codes(self):
        """Test stripping ANSI codes"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        text_with_code = "\033[31mRed text\033[0m"
        result = renderer.strip_ansi_codes(text_with_code)

        assert "Red text" in result
        assert "\033" not in result

    def test_measure_text(self):
        """Test measuring text width"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        text = "Hello"
        result = renderer.measure_text(text)

        assert result == 5

    def test_clear_line(self):
        """Test clear line code"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()
        result = renderer.clear_line()

        assert "\r" in result

    def test_move_cursor(self):
        """Test cursor movement"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()
        result = renderer.move_cursor(5, 10)

        assert "\033[" in result

    def test_cursor_visibility(self):
        """Test cursor visibility codes"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        hide = renderer.hide_cursor()
        show = renderer.show_cursor()

        assert hide != show

    def test_clear_screen(self):
        """Test clear screen code"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()
        result = renderer.clear_screen()

        assert "\033" in result

    def test_update_config(self):
        """Test configuration update"""
        from renderer.text_renderer import TextRenderer

        renderer = TextRenderer()

        renderer.update_config(width=100, enable_colors=False)

        assert renderer._config.width == 100
        assert renderer._config.enable_colors == False


class TestInteractiveRenderer:
    """Tests for InteractiveRenderer class"""

    def test_init(self):
        """Test InteractiveRenderer initialization"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer(width=80)

        assert renderer._width == 80

    def test_add_link(self):
        """Test adding a link"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()
        link = renderer.add_link("Click me", "http://example.com")

        assert link.text == "Click me"
        assert link.url == "http://example.com"
        assert link.id == 1

    def test_render_link(self):
        """Test rendering a link"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()
        link = renderer.add_link("Click me", "http://example.com")
        result = renderer.render_link(link)

        assert "Click me" in result
        assert "[1]" in result

    def test_select_link(self):
        """Test selecting a link"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        link1 = renderer.add_link("Link 1", "http://example1.com")
        link2 = renderer.add_link("Link 2", "http://example2.com")

        selected = renderer.select_link(1)

        assert selected.id == 1
        assert selected.selected == True

    def test_select_next_link(self):
        """Test selecting next link"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        link1 = renderer.add_link("Link 1", "http://example1.com")
        link2 = renderer.add_link("Link 2", "http://example2.com")
        link3 = renderer.add_link("Link 3", "http://example3.com")

        # Select first link
        renderer.select_link(1)

        # Select next
        next_link = renderer.select_next_link()

        assert next_link.id == 2

    def test_select_prev_link(self):
        """Test selecting previous link"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        link1 = renderer.add_link("Link 1", "http://example1.com")
        link2 = renderer.add_link("Link 2", "http://example2.com")
        link3 = renderer.add_link("Link 3", "http://example3.com")

        # Select second link
        renderer.select_link(2)

        # Select prev
        prev_link = renderer.select_prev_link()

        assert prev_link.id == 1

    def test_add_form_field(self):
        """Test adding form field"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        field = renderer.add_form_field("username", "text", placeholder="Enter username")

        assert field.name == "username"
        assert field.field_type == "text"
        assert field.placeholder == "Enter username"

    def test_render_form_field_text(self):
        """Test rendering text form field"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        field = renderer.add_form_field("username", "text", placeholder="Enter username")
        result = renderer.render_form_field(field)

        assert "username" in result

    def test_render_form_field_checkbox(self):
        """Test rendering checkbox form field"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        field = renderer.add_form_field("accept", "checkbox", checked=True)
        result = renderer.render_form_field(field)

        assert "accept" in result
        assert "✓" in result or "✗" in result

    def test_get_form_data(self):
        """Test getting form data"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        field1 = renderer.add_form_field("username", "text", value="john")
        field2 = renderer.add_form_field("remember", "checkbox", checked=True)

        data = renderer.get_form_data()

        assert data["username"] == "john"
        assert data["remember"] == True

    def test_add_button(self):
        """Test adding button"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        button = renderer.add_button("Submit", "submit")

        assert button.text == "Submit"
        assert button.action == "submit"

    def test_render_button(self):
        """Test rendering button"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        button = renderer.add_button("Submit", "submit")
        result = renderer.render_button(button)

        assert "Submit" in result

    def test_add_menu(self):
        """Test adding menu"""
        from renderer.interactive import InteractiveRenderer, MenuItem

        renderer = InteractiveRenderer()

        items = [
            MenuItem("Option 1", "opt1"),
            MenuItem("Option 2", "opt2")
        ]

        menu = renderer.add_menu("main", "Main Menu", items)

        assert menu.title == "Main Menu"
        assert len(menu.items) == 2

    def test_render_menu(self):
        """Test rendering menu"""
        from renderer.interactive import InteractiveRenderer, MenuItem

        renderer = InteractiveRenderer()

        items = [
            MenuItem("Option 1", "opt1"),
            MenuItem("Option 2", "opt2")
        ]

        menu = renderer.add_menu("main", "Main Menu", items)
        result = renderer.render_menu(menu)

        assert "Main Menu" in result
        assert "Option 1" in result

    def test_add_search_match(self):
        """Test adding search match"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        match = renderer.add_search_match(
            text="search term",
            line=10,
            start_col=5,
            end_col=15,
            context="context with search term here"
        )

        assert match.text == "search term"
        assert match.line == 10

    def test_highlight_text(self):
        """Test highlighting text"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        text = "This is a test with search term in it"
        result = renderer.highlight_text(text, "search")

        assert "search" in result

    def test_next_match(self):
        """Test next search match"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        renderer.add_search_match("match1", 0, 0, 5)
        renderer.add_search_match("match2", 1, 0, 5)

        match1 = renderer.next_match()
        match2 = renderer.next_match()

        assert match1.text == "match1"
        assert match2.text == "match2"

    def test_render_scrollbar(self):
        """Test scrollbar rendering"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        result = renderer.render_scrollbar(
            content_height=100,
            viewport_height=10,
            scroll_position=20
        )

        assert result != ""

    def test_render_status_indicator(self):
        """Test status indicator"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        result = renderer.render_status_indicator("error", "Failed to load")

        assert "Failed to load" in result

    def test_clear_all(self):
        """Test clearing all elements"""
        from renderer.interactive import InteractiveRenderer

        renderer = InteractiveRenderer()

        renderer.add_link("Test", "http://example.com")
        renderer.add_form_field("name", "text")

        renderer.clear_all()

        assert len(renderer.get_all_links()) == 0
        assert len(renderer.get_all_form_fields()) == 0


class TestAsciiArtConverter:
    """Tests for ASCII Art Converter"""

    def test_init(self):
        """Test AsciiArtConverter initialization"""
        from renderer.ascii_art import AsciiArtConverter, AsciiArtConfig

        config = AsciiArtConfig()
        converter = AsciiArtConverter(config)

        assert converter._config.charset != None

    def test_charset_enum(self):
        """Test Charset enum"""
        from renderer.ascii_art import Charset

        assert Charset.SIMPLE.value is not None
        assert Charset.STANDARD.value is not None
        assert Charset.DETAILED.value is not None
        assert Charset.BLOCK.value is not None
        assert Charset.BINARY.value is not None
        assert Charset.HIGH_CONTRAST.value is not None

    def test_image_source_base_class(self):
        """Test ImageSource base class"""
        from renderer.ascii_art import ImageSource

        # Just check it exists
        assert ImageSource is not None


class TestTUIFramework:
    """Tests for TUI Framework"""

    def test_init(self):
        """Test TUIFramework initialization"""
        from renderer.tui import TUIFramework

        framework = TUIFramework()

        assert framework._running == False

    def test_tui_state_initialization(self):
        """Test TUIState initialization"""
        from renderer.tui import TUIState

        state = TUIState()

        assert state.input_mode.name == "NORMAL"
        assert state.scroll_position == 0

    def test_screen_region(self):
        """Test ScreenRegion dataclass"""
        from renderer.tui import TUIScreenRegion

        region = TUIScreenRegion(
            name="content",
            y=1,
            x=1,
            height=20,
            width=80
        )

        assert region.name == "content"
        assert region.height == 20

    def test_key_enum(self):
        """Test Key enum"""
        from renderer.interactive import Key

        assert Key.ENTER.value == "\r"
        assert Key.ESC.value == "\x1b"
        assert Key.UP.value == "\x1b[A"
        assert Key.DOWN.value == "\x1b[B"

    def test_input_mode_enum(self):
        """Test TUIInputMode enum"""
        from renderer.tui import TUIInputMode

        assert TUIInputMode.NORMAL.value == "normal"
        assert TUIInputMode.COMMAND.value == "command"
        assert TUIInputMode.SEARCH.value == "search"

    def test_get_region(self):
        """Test getting screen region"""
        from renderer.tui import TUIFramework

        framework = TUIFramework()
        framework._init_screen_regions()

        region = framework.get_region("header")

        assert region is not None
        assert region.name == "header"

    def test_bind_key(self):
        """Test key binding"""
        from renderer.tui import TUIFramework

        framework = TUIFramework()

        callback = Mock()
        framework.bind_key("a", callback)

        assert "a" in framework._key_bindings

    def test_bind_and_invoke_key(self):
        """Test key binding and invocation"""
        from renderer.tui import TUIFramework

        framework = TUIFramework()

        callback = Mock()
        framework.bind_key("x", callback)

        # Simulate key
        framework._handle_key("x")

        assert callback.called

    def test_state_access(self):
        """Test state property access"""
        from renderer.tui import TUIFramework, TUIState, TUIInputMode

        framework = TUIFramework()
        new_state = TUIState(input_mode=TUIInputMode.COMMAND)

        framework.state = new_state

        assert framework.state.input_mode == TUIInputMode.COMMAND


class TestBrowserWindow:
    """Tests for BrowserWindow"""

    def test_init(self):
        """Test BrowserWindow initialization"""
        from renderer.browser_window import BrowserWindow

        window = BrowserWindow(width=80, height=24)

        assert window._text_renderer is not None
        assert window._interactive is not None
        assert window._ascii_converter is not None
        assert window._tui is not None

    def test_init_with_none_browser(self):
        """Test BrowserWindow without browser engine"""
        from renderer.browser_window import BrowserWindow

        window = BrowserWindow(browser_engine=None)

        assert window._browser is None

    def test_show_error(self):
        """Test error display"""
        from renderer.browser_window import BrowserWindow

        window = BrowserWindow()

        window._show_error("Test error")

        assert "Test error" in window._tui.state.status_message

    def test_scroll_down(self):
        """Test scrolling down"""
        from renderer.browser_window import BrowserWindow

        window = BrowserWindow()

        # Set max_scroll so scrolling works
        window._tui.state.max_scroll = 10

        window._scroll_down()
        window._scroll_down()
        window._scroll_down()

        assert window._tui.state.scroll_position == 3

    def test_scroll_up(self):
        """Test scrolling up"""
        from renderer.browser_window import BrowserWindow

        window = BrowserWindow()

        window._tui.state.scroll_position = 5
        window._scroll_up()

        assert window._tui.state.scroll_position == 4

    def test_next_link(self):
        """Test next link navigation"""
        from renderer.browser_window import BrowserWindow

        window = BrowserWindow()

        window._interactive.add_link("Link 1", "http://example1.com")
        window._interactive.add_link("Link 2", "http://example2.com")

        # First call to next_link should select Link 2 (index moves from 0 to 1)
        window._next_link()

        link = window._interactive.get_link_by_index(
            window._interactive._selected_link_id
        )
        assert link.text == "Link 2"

        # Second call should cycle back to Link 1
        window._next_link()

        link = window._interactive.get_link_by_index(
            window._interactive._selected_link_id
        )
        assert link.text == "Link 1"

    def test_prev_link(self):
        """Test previous link navigation"""
        from renderer.browser_window import BrowserWindow

        window = BrowserWindow()

        window._interactive.add_link("Link 1", "http://example1.com")
        window._interactive.add_link("Link 2", "http://example2.com")

        # Select second link
        window._interactive.select_link(2)

        # Go to prev
        window._prev_link()

        link = window._interactive.get_link_by_index(
            window._interactive._selected_link_id
        )
        assert link.id == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
