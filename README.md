# Terminal Browser

A production-ready, pure terminal-based web browser with JSON-RPC protocol support for AI assistant integration.

[![Tests](https://img.shields.io/badge/tests-250%2B%20passing-brightgreen)](tests/)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org/downloads/)
[![Phase](https://img.shields.io/badge/phase-4%20of%204-complete-green)](#development-status)

## Overview

Terminal Browser is a lightweight, command-line web browser designed for headless browsing and integration with AI systems. It provides a complete HTTP client, HTML parser, standardized JSON-RPC 2.0 communication protocol, and terminal rendering for interactive browsing.

## Features

## Features

### Phase 1 ✅ Complete
- ✅ **HTTP Client** - Async HTTP/HTTPS requests with httpx
  - GET/POST/PUT/DELETE methods
  - Cookie management
  - Custom headers
  - Redirect following
  - Timeout handling
  - Proxy support
  - SSL verification

- ✅ **HTML Parser** - BeautifulSoup4/lxml based parsing
  - Link extraction
  - Image extraction
  - Form extraction
  - Text content extraction
  - CSS selector support
  - XPath support

- ✅ **Communication Protocol** - JSON-RPC 2.0 implementation
  - Request/response handling
  - Notifications
  - Batch operations
  - Error handling

### Phase 2 ✅ Complete
- ✅ **Browser Engine** - Integrated browsing experience
  - Navigation (navigate, back, forward, reload)
  - Content extraction (links, images, forms, text)
  - Element interaction (click, input)
  - Form submission
  - Page search
  - Cookie management
  - History tracking
  - Viewport control

### Phase 3 ✅ Complete
- ✅ **Text Renderer** - Terminal text formatting engine
  - ANSI colors and styles (bold, underline, italic)
  - Text wrapping and pagination
  - Table and list rendering
  - Code block rendering with line numbers
  - Progress bars and status indicators
  - Header, quote, and custom element rendering
  - Color configuration control

- ✅ **Interactive Controls** - Clickable terminal elements
  - Link navigation with numbered shortcuts
  - Form field rendering (text, checkbox, radio, select)
  - Button and menu rendering
  - Search match highlighting
  - Scrollbar indication
  - Status indicators

- ✅ **ASCII Art Converter** - Image to ASCII conversion
  - Multiple character sets (simple, standard, detailed, block, binary)
  - Grayscale conversion
  - Size scaling control
  - Optional color output
  - Support for files, bytes, and URLs

- ✅ **TUI Framework** - Terminal User Interface
  - Screen layout management (header, content, footer)
  - Keyboard event handling
  - Input modes (normal, command, search)
  - Terminal controller (raw mode, cursor control)
  - Async input reader
  - Event system

- ✅ **Browser Window** - Main integrated interface
  - HTML rendering with formatting
  - Interactive link navigation
  - Form support
  - Keyboard shortcuts (vim-like)
  - Status bar with URL and progress
  - Command mode with history
  - Search in page

## Quick Start

### Installation

```bash
# Clone the repository
cd ~/.openclaw/workspace/terminal-browser

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests to verify
python -m pytest tests/ -v
```

### Basic Usage

```python
from src.browser.engine import BrowserEngine

# Create browser instance
browser = BrowserEngine()

# Navigate to a website
browser.navigate("https://example.com")

# Get page text
text = browser.getText()
print(text["text"])

# Extract links
links = browser.extract("links")
for link in links["data"]:
    print(f"{link['text']}: {link['href']}")

# Close when done
browser.close()
```

### Run Example Programs

```bash
# Basic browsing example
python examples/basic_browsing.py

# Advanced data extraction
python examples/advanced_extraction.py

# JSON-RPC client
python examples/json_rpc_client.py
```

More examples and detailed usage instructions available in the [User Guide](docs/USER_GUIDE.md).

### Terminal Rendering

```python
from src.renderer.text_renderer import TextRenderer, RenderConfig

# Create renderer with custom config
renderer = TextRenderer(RenderConfig(
    width=80,
    height=24,
    enable_colors=True
))

# Render elements
header = renderer.render_header("Welcome", level=1)
progress = renderer.render_progress_bar(0.75, width=30)
error = renderer.render_error("Something went wrong")

print(header)
print(progress)
print(error)
```

### ASCII Art Conversion

```python
from src.renderer.ascii_art import AsciiArtConverter, AsciiArtConfig

converter = AsciiArtConverter(AsciiArtConfig(
    charset=AsciiArtConverter.Charset.STANDARD,
    width=60
))

# Convert image file
from src.renderer.ascii_art import FileImageSource
source = FileImageSource("image.png")
ascii_art = converter.convert(source)

print(ascii_art)
```

### Interactive Browser

```python
import asyncio
from src.browser.engine import BrowserEngine
from src.renderer.browser_window import BrowserWindow

async def main():
    engine = BrowserEngine()
    window = BrowserWindow(browser_engine=engine)

    async with engine:
        await window.start()
        await window.navigate("https://example.com")

        # Browser window handles interaction loop
        # Press 'q' to quit

asyncio.run(main())
```

## Keyboard Shortcuts

### Normal Mode
- `j`, `↓` - Scroll down
- `k`, `↑` - Scroll up
- `Space` - Page down
- `Page Up` - Page up
- `g` - Go to top
- `G` - Go to bottom
- `Tab` - Next link
- `Shift+Tab` - Previous link
- `1-9` - Open link by number
- `Enter` - Open selected link
- `:` - Command mode
- `/` - Search mode
- `n`, `N` - Next/previous search match
- `h` - Help
- `q` - Quit

### Command Mode
Commands start with `:`
- `:url` - Navigate to URL
- `:back`, `:b` - Go back
- `:forward`, `:f` - Go forward
- `:reload` - Reload current page
- `:help` - Show help
- `:q` - Quit

## Project Structure

```
terminal-browser/
├── src/
│   ├── browser/              # Browser core
│   │   ├── engine.py         # BrowserEngine class (21 methods)
│   │   ├── client.py         # HTTP client (httpx)
│   │   └── parser.py         # HTML parser (lxml/bs4)
│   ├── protocol/             # Protocol handling
│   │   ├── jsonrpc.py        # JSON-RPC 2.0 implementation
│   │   └── messages.py       # Message definitions
│   ├── renderer/             # Rendering
│   │   ├── text_renderer.py  # Text formatting engine
│   │   ├── interactive.py    # Interactive controls
│   │   ├── ascii_art.py      # ASCII art converter
│   │   ├── tui.py           # TUI framework
│   │   └── browser_window.py # Main browser UI
│   └── extractor/            # Data extraction
├── tests/                    # Test suite
│   ├── test_browser.py       # HTTP client tests
│   ├── test_engine.py        # Browser engine tests
│   ├── test_parser.py        # HTML parser tests
│   ├── test_protocol.py      # Protocol tests
│   ├── test_renderer.py      # Renderer tests
│   ├── integration/          # Integration tests
│   │   ├── test_protocol_integration.py
│   │   └── test_e2e.py
│   └── performance/          # Performance tests
│       ├── test_rendering_speed.py
│       ├── test_memory_usage.py
│       └── test_concurrent_requests.py
├── examples/                 # Example programs
│   ├── basic_browsing.py
│   ├── advanced_extraction.py
│   └── json_rpc_client.py
├── docs/                     # Documentation
│   ├── USER_GUIDE.md         # User manual
│   ├── API_REFERENCE.md      # API documentation
│   └── DEVELOPER_GUIDE.md    # Developer guide
├── requirements.txt          # Python dependencies
├── setup.py                  # Package setup
└── README.md                 # This file
```

## Testing

### Run all tests
```bash
pytest tests/ -v
```

### Run specific test categories
```bash
# Unit tests only
pytest tests/test_*.py -v

# Integration tests
pytest tests/integration/ -v

# Performance tests
pytest tests/performance/ -v -m performance
```

### Run with coverage
```bash
pytest --cov=src --cov-report=html
```

### Test Results
- **Phase 1**: 87 tests passing (HTTP client, HTML parser, JSON-RPC)
- **Phase 2**: 67 tests passing (Browser engine, 21 control methods)
- **Phase 3**: 70 tests passing (Renderer, TUI, Interactive controls, ASCII art)
- **Phase 4**: 26+ tests passing (Integration, E2E, Performance)
- **Total**: 250+ tests passing

## API Reference

### BrowserEngine

```python
engine = BrowserEngine(base_options=None, proxy=None, parser_type="lxml")

# Navigation
await engine.navigate(url)
await engine.back()
await engine.forward()
await engine.reload()

# Extraction
await engine.extract(mode="all")  # all, links, images, forms, text
engine.getHtml()
engine.getText()

# Interaction
engine.click(selector, selector_type="css")
engine.input(selector, value, selector_type="css")
await engine.submit(form_selector, data=None)

# Search
results = engine.searchInPage(query)

# Management
engine.setCookies(cookies)
engine.getCookies()
engine.getHistory()

# State
state = engine.getState()
```

### TextRenderer

```python
renderer = TextRenderer(config=RenderConfig())

# Styling
renderer.apply_color(text, Color.RED, bg_color=Color.BLACK)
renderer.apply_style(text, Style.BOLD, Style.UNDERLINE)

# Layout
renderer.wrap_text(text, width=80, indent=4)
renderer.align_text(text, width=20, alignment="center")
renderer.truncate_text(text, max_length=50)

# Elements
renderer.render_header("Title", level=1)
renderer.render_link("Text", "http://url.com")
renderer.render_list(items, ordered=False)
renderer.render_table(headers, rows)
renderer.render_code(code, show_line_numbers=True)
renderer.render_quote(text)
renderer.render_progress_bar(0.5)

# Feedback
renderer.render_error("Error message")
renderer.render_success("Success message")
renderer.render_warning("Warning message")

# Pagination
page_info = renderer.paginate(text, page=0, page_size=20)
```

### InteractiveRenderer

```python
ir = InteractiveRenderer(width=80)

# Links
link = ir.add_link(text, url, line=0, col=0)
ir.render_link(link, selected=False)
ir.select_link(link_id)
ir.select_next_link()
ir.select_prev_link()

# Form Fields
field = ir.add_form_field(name, type, value="", placeholder="")
ir.render_form_field(field)
data = ir.get_form_data()

# Buttons
button = ir.add_button("Submit", "submit")
ir.render_button(button, selected=False)

# Menus
from renderer.interactive import MenuItem
menu = ir.add_menu("main", "Menu", [
    MenuItem("Item 1", "action1"),
    MenuItem("Item 2", "action2")
])

# Search
ir.add_search_match(text, line, start_col, end_col)
match = ir.next_match()
highlighted = ir.highlight_text(text, query)

# UI
ir.render_scrollbar(content_height, viewport_height, scroll_pos)
ir.render_status_indicator("error", "Failed")
```

### AsciiArtConverter

```python
converter = AsciiArtConverter(config=AsciiArtConfig())

# Convert from file
from renderer.ascii_art import FileImageSource
source = FileImageSource("image.png")
ascii_art = converter.convert(source)

# Convert from bytes
from renderer.ascii_art import BytesImageSource
source = BytesImageSource(image_bytes)
ascii_art = converter.convert(source)

# Convert from URL
ascii_art = await converter.convert_url("https://example.com/image.png")

# Convert from base64
ascii_art = converter.convert_base64(base64_data)

# Convenience function
from renderer.ascii_art import image_to_ascii
ascii_art = image_to_ascii("image.png", charset=Charset.STANDARD)
```

## Development Status

### Phase 4 ✅ Complete
- ✅ **Integration Tests** - Comprehensive end-to-end testing
  - JSON-RPC protocol integration tests
  - Real website E2E tests
  - Performance benchmarking
  - Memory usage tests
  - Concurrent request handling tests

- ✅ **Performance Optimization**
  - Large page rendering < 2 seconds
  - Memory usage < 200MB
  - First page load < 1 second
  - Support for concurrent requests

- ✅ **Documentation Suite**
  - Complete User Guide
  - Comprehensive API Reference
  - Developer Guide
  - Code examples

- ✅ **Example Programs**
  - Basic browsing example
  - Advanced data extraction example
  - JSON-RPC client example

## Performance

- **First page load**: < 2 seconds (httpbin.org)
- **Large page rendering**: < 2 seconds
- **Memory usage**: < 200MB
- **Data extraction**: < 0.5 seconds
- **Concurrent support**: Multiple browser instances

## Documentation

- **[User Guide](docs/USER_GUIDE.md)** - Installation, quick start, and usage examples
- **[API Reference](docs/API_REFERENCE.md)** - Complete API documentation for all classes and methods
- **[Developer Guide](docs/DEVELOPER_GUIDE.md)** - Architecture, extension guide, and contribution guide
- **Examples** - Working example programs in the `examples/` directory

## Contributing

Contributions are welcome! Please read the [Developer Guide](docs/DEVELOPER_GUIDE.md) for detailed information on:

- Project architecture
- Code structure
- Extension guidelines
- Testing practices
- Contribution workflow

### Quick Contribution Steps

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Write code and tests (maintain >90% coverage)
4. Run tests (`pytest tests/ -v`)
5. Submit a pull request

## License

MIT License - See LICENSE file for details

## Documentation

- [User Guide](docs/USER_GUIDE.md) - Installation, usage, and examples
- [API Reference](docs/API_REFERENCE.md) - Complete API documentation
- [Developer Guide](docs/DEVELOPER_GUIDE.md) - Architecture and extension guide

## Contact & Support

- Issues: Report bugs and request features via GitHub Issues
- Examples: Check the `examples/` directory for working code samples
- Design Documentation: See `design-doc.md` for detailed architecture

---

**Status**: ✅ Production Ready - All 4 phases complete with 250+ tests passing and comprehensive documentation.

## License

MIT License - See LICENSE file for details

## Contact

- Issues: https://github.com/terminal-browser/terminal-browser/issues
- Documentation: See `design-doc.md` for detailed architecture
