"""
Terminal Browser Renderer Package
Provides text rendering, interactive controls, ASCII art conversion,
and TUI framework for terminal-based web browsing.
"""

from .text_renderer import (
    TextRenderer,
    RenderConfig,
    Color,
    Style
)

from .interactive import (
    InteractiveRenderer,
    Link,
    FormField,
    Button,
    MenuItem,
    Menu,
    SearchMatch,
    InteractionMode,
    Key
)

from .ascii_art import (
    AsciiArtConverter,
    AsciiArtConfig,
    Charset,
    ImageSource,
    FileImageSource,
    BytesImageSource,
    image_to_ascii
)

from .tui import (
    TUIFramework,
    TerminalController,
    InputReader,
    TUIEvent,
    TUIEventType,
    TUIScreenRegion,
    TUIState,
    TUIInputMode
)

from .browser_window import (
    BrowserWindow,
    run_browser
)

__all__ = [
    # Text renderer
    'TextRenderer',
    'RenderConfig',
    'Color',
    'Style',

    # Interactive controls
    'InteractiveRenderer',
    'Link',
    'FormField',
    'Button',
    'MenuItem',
    'Menu',
    'SearchMatch',
    'InteractionMode',
    'Key',

    # ASCII art
    'AsciiArtConverter',
    'AsciiArtConfig',
    'Charset',
    'ImageSource',
    'FileImageSource',
    'BytesImageSource',
    'image_to_ascii',

    # TUI framework
    'TUIFramework',
    'TerminalController',
    'InputReader',
    'TUIEvent',
    'TUIEventType',
    'TUIScreenRegion',
    'TUIState',
    'TUIInputMode',

    # Browser window
    'BrowserWindow',
    'run_browser'
]
