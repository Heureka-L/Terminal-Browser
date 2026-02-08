"""
TUI Framework Module
Terminal User Interface framework for managing screen layout and input.
"""

import sys
import os
from typing import Optional, List, Dict, Any, Callable, Tuple, Generic
from dataclasses import dataclass, field
from enum import Enum
import queue
import threading


class TUIEventType(Enum):
    """TUI event types"""
    KEY_PRESS = "key_press"
    RESIZE = "resize"
    TIMER = "timer"
    CUSTOM = "custom"


class TUIInputMode(Enum):
    """Input modes"""
    NORMAL = "normal"  # Normal browsing mode
    COMMAND = "command"  # Command entry mode (starts with :)
    SEARCH = "search"  # Search mode (starts with /)
    INSERT = "insert"  # Text insert mode


@dataclass
class TUIEvent:
    """TUI event"""
    type: TUIEventType
    data: Any = None
    timestamp: float = 0.0


@dataclass
class TUIScreenRegion:
    """Screen region"""
    name: str
    y: int
    x: int
    height: int
    width: int
    content: str = ""


@dataclass
class TUIState:
    """Current TUI state"""
    input_mode: TUIInputMode = TUIInputMode.NORMAL
    current_url: str = ""
    page_title: str = ""
    scroll_position: int = 0
    max_scroll: int = 0
    status_message: str = ""
    status_type: str = "info"
    command_buffer: str = ""
    search_query: str = ""
    command_history: List[str] = field(default_factory=list)
    history_index: int = -1
    current_match_index: int = 0
    total_matches: int = 0


class TerminalController:
    """
    Low-level terminal controller.

    Handles raw terminal mode, screen clearing, and low-level I/O.
    """

    def __init__(self):
        """Initialize terminal controller"""
        self._raw_mode = False
        self._original_settings = None

    def enable_raw_mode(self):
        """Enable raw terminal mode (no echo, no line buffering)"""
        if self._raw_mode:
            return

        try:
            import termios
            import tty

            # Save original settings
            self._original_settings = termios.tcgetattr(sys.stdin)

            # Enable raw mode
            tty.setraw(sys.stdin.fileno())
            self._raw_mode = True

        except ImportError:
            # Windows or no termios support
            pass

    def disable_raw_mode(self):
        """Disable raw terminal mode and restore normal mode"""
        if not self._raw_mode:
            return

        try:
            import termios

            if self._original_settings:
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self._original_settings)

            self._raw_mode = False

        except ImportError:
            pass

    def get_terminal_size(self) -> Tuple[int, int]:
        """
        Get terminal dimensions

        Returns:
            Tuple of (height, width)
        """
        try:
            import shutil
            size = shutil.get_terminal_size()
            return (size.lines, size.columns)
        except Exception:
            return (24, 80)

    def clear_screen(self) -> str:
        """Get ANSI escape code to clear screen"""
        return "\033[2J\033[H"

    def move_cursor(self, row: int, col: int) -> str:
        """
        Get ANSI escape code to move cursor

        Args:
            row: Row number (1-indexed)
            col: Column number (1-indexed)

        Returns:
            ANSI escape code
        """
        return f"\033[{row};{col}H"

    def hide_cursor(self) -> str:
        """Hide cursor"""
        return "\033[?25l"

    def show_cursor(self) -> str:
        """Show cursor"""
        return "\033[?25h"

    def clear_line(self) -> str:
        """Clear current line"""
        return "\033[2K\r"

    def save_cursor(self) -> str:
        """Save cursor position"""
        return "\033[s"

    def restore_cursor(self) -> str:
        """Restore cursor position"""
        return "\033[u"

    def scroll_region(self, start: int, end: int) -> str:
        """
        Set scrolling region

        Args:
            start: Start line
            end: End line

        Returns:
            ANSI escape code
        """
        return f"\033[{start};{end}r"

    def __enter__(self):
        """Context manager entry"""
        self.enable_raw_mode()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disable_raw_mode()


class InputReader:
    """
    Asynchronous input reader.

    Reads keyboard input in a separate thread to avoid blocking.
    """

    def __init__(self, use_timeout: bool = False):
        """
        Initialize input reader

        Args:
            use_timeout: Whether to use timeout-based reading
        """
        self._queue = queue.Queue()
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._use_timeout = use_timeout

    def start(self):
        """Start input reader thread"""
        if self._running:
            return

        self._running = True
        self._thread = threading.Thread(target=self._read_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop input reader thread"""
        self._running = False
        if self._thread:
            self._thread.join(timeout=1)

    def _read_loop(self):
        """Input reading loop"""
        try:
            while self._running:
                try:
                    # Read character
                    if self._use_timeout:
                        import select
                        if select.select([sys.stdin], [], [], 0.1)[0]:
                            char = sys.stdin.read(1)
                        else:
                            continue
                    else:
                        char = sys.stdin.read(1)

                    if not char:
                        break

                    # Handle escape sequences (arrow keys, function keys, etc.)
                    if char == "\x1b":
                        # Try to read more characters
                        import select
                        timeout = 0.01  # 10ms timeout for escape sequences

                        if select.select([sys.stdin], [], [], timeout)[0]:
                            char += sys.stdin.read(1)

                            if char == "\x1b[":
                                # Read more for multi-character sequences
                                if select.select([sys.stdin], [], [], timeout)[0]:
                                    char += sys.stdin.read(1)

                                    # Handle Page Up/Down
                                    if char.endswith("~"):
                                        continue

                    self._queue.put(char)

                except Exception as e:
                    break

        except Exception:
            pass

    def get_key(self, timeout: Optional[float] = None) -> Optional[str]:
        """
        Get next key press

        Args:
            timeout: Timeout in seconds (None for blocking)

        Returns:
            Key character or None
        """
        try:
            return self._queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def has_key(self) -> bool:
        """Check if there's a key waiting"""
        return not self._queue.empty()


class TUIFramework:
    """
    Terminal UI Framework.

    Provides screen layout management, event handling, and
    a main loop for interactive terminal applications.
    """

    def __init__(self):
        """Initialize TUI framework"""
        self._terminal = TerminalController()
        self._reader = InputReader()
        self._state = TUIState()
        self._screen_regions: List[TUIScreenRegion] = []
        self._event_handlers: Dict[TUIEventType, List[Callable]] = {}
        self._running = False
        self._render_callback: Optional[Callable[[TUIState], str]] = None
        self._key_bindings: Dict[str, Callable] = {}

    # ========== Lifecycle ==========

    def start(self):
        """Start TUI framework"""
        if self._running:
            return

        # Setup terminal
        self._terminal.enable_raw_mode()
        self._reader.start()
        self._running = True

        self._init_screen_regions()
        sys.stdout.write(self._terminal.clear_screen())

        # Start main loop
        self._main_loop()

    def stop(self):
        """Stop TUI framework"""
        if not self._running:
            return

        self._running = False
        self._reader.stop()

        # Restore terminal
        self._terminal.show_cursor()
        self._terminal.disable_raw_mode()

        # Clear screen on exit
        sys.stdout.write(self._terminal.clear_screen())
        sys.stdout.flush()

    def __enter__(self):
        """Context manager entry"""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()

    # ========== Screen layout ==========

    def _init_screen_regions(self):
        """Initialize screen regions based on terminal size"""
        height, width = self._terminal.get_terminal_size()

        self._screen_regions = [
            TUIScreenRegion(
                name="header",
                y=1,
                x=1,
                height=2,
                width=width
            ),
            TUIScreenRegion(
                name="content",
                y=3,
                x=1,
                height=height - 4,
                width=width
            ),
            TUIScreenRegion(
                name="footer",
                y=height - 1,
                x=1,
                height=2,
                width=width
            )
        ]

    def get_region(self, name: str) -> Optional[TUIScreenRegion]:
        """
        Get screen region by name

        Args:
            name: Region name

        Returns:
            Screen region or None
        """
        for region in self._screen_regions:
            if region.name == name:
                return region
        return None

    def update_layout(self):
        """Update screen layout for current terminal size"""
        height, width = self._terminal.get_terminal_size()

        for region in self._screen_regions:
            if region.name == "header":
                region.height = 2
                region.width = width
            elif region.name == "content":
                region.y = 3
                region.height = height - 4
                region.width = width
            elif region.name == "footer":
                region.y = height - 1
                region.height = 2
                region.width = width

    # ========== Rendering ==========

    def set_render_callback(self, callback: Callable[[TUIState], str]):
        """
        Set render callback for content generation

        Args:
            callback: Function that takes TUIState and returns content string
        """
        self._render_callback = callback

    def render(self):
        """Render the current state to screen"""
        if not self._render_callback:
            return

        # Get content from callback
        content = self._render_callback(self._state)

        # Render regions
        output = self._terminal.move_cursor(1, 1)

        for region in self._screen_regions:
            if region.name == "header":
                output += self._render_header()
            elif region.name == "content":
                output += self._render_content()
            elif region.name == "footer":
                output += self._render_footer()

        sys.stdout.write(output)
        sys.stdout.flush()

    def _render_header(self) -> str:
        """Render header region"""
        from .text_renderer import TextRenderer, Color, Style

        renderer = TextRenderer()

        # Build header
        title = renderer.truncate_text(self._state.page_title, 50)
        title_colored = renderer.apply_color(title, Color.CYAN, Style.BOLD)

        url = renderer.truncate_text(self._state.current_url, 60)
        url_colored = renderer.apply_color(url, Color.BRIGHT_BLACK, Style.DIM)

        separator = renderer.apply_color("─" * min(80, self.get_region("header").width), Color.BRIGHT_BLACK, Style.DIM)

        header = f"{title_colored}\n{url_colored}\n{separator}\n"
        return header

    def _render_content(self) -> str:
        """Render content region"""
        if not self._render_callback:
            return ""

        # Get content from callback
        content = self._render_callback(self._state)

        # Get content region
        region = self.get_region("content")
        if not region:
            return content

        # Scroll content
        lines = content.split("\n")
        start = self._state.scroll_position
        end = min(start + region.height, len(lines))

        visible = "\n".join(lines[start:end])

        return visible

    def _render_footer(self) -> str:
        """Render footer region"""
        from .text_renderer import TextRenderer, Color, Style

        renderer = TextRenderer()

        region = self.get_region("footer")
        width = region.width if region else 80

        # Footer has two lines
        footer_lines = []

        # Line 1: Status and scroll info
        if self._state.status_message:
            status_text = renderer.render_status(
                self._state.status_type,
                self._state.status_message
            )
        else:
            status_text = ""

        # Scroll position
        if self._state.max_scroll > 0:
            scroll_pct = int(self._state.scroll_position / self._state.max_scroll * 100)
            scroll_text = f" {scroll_pct}%"
        else:
            scroll_text = ""

        # Help text
        help_text = "Press 'q' to quit, 'h' for help"

        # Build first line
        line_parts = []
        if status_text:
            line_parts.append(status_text)
        if scroll_text:
            line_parts.append(scroll_text)
        if help_text:
            line_parts.append(help_text)

        line1 = "  ".join(line_parts)
        line1 = renderer.align_text(line1, width - 2)
        footer_lines.append(line1)

        # Line 2: Command input or input mode indicator
        if self._state.input_mode == TUIInputMode.COMMAND:
            command_prompt = ":" + self._state.command_buffer
            cursor_visual = self._terminal.hide_cursor()
            line2 = renderer.align_text(command_prompt, width - 2)
        elif self._state.input_mode == TUIInputMode.SEARCH:
            search_prompt = "/" + self._state.search_query
            if self._state.total_matches > 0:
                search_prompt += f" ({self._state.current_match_index}/{self._state.total_matches})"
            line2 = renderer.align_text(search_prompt, width - 2)
        else:
            mode_indicators = {
                TUIInputMode.NORMAL: "-- NORMAL --",
                TUIInputMode.INSERT: "-- INSERT --"
            }
            mode_text = mode_indicators.get(self._state.input_mode, "")
            mode_colored = renderer.apply_color(mode_text, Color.GREEN, Style.BOLD)
            line2 = renderer.align_text(mode_colored, width - 2)

        footer_lines.append(line2)

        return "\n".join(footer_lines) + "\n"

    # ========== Event handling ==========

    def add_event_handler(self, event_type: TUIEventType, handler: Callable):
        """
        Add event handler

        Args:
            event_type: Event type to handle
            handler: Handler function
        """
        if event_type not in self._event_handlers:
            self._event_handlers[event_type] = []
        self._event_handlers[event_type].append(handler)

    def bind_key(self, key: str, handler: Callable):
        """
        Bind a key to a handler function

        Args:
            key: Key or key sequence
            handler: Handler function
        """
        self._key_bindings[key] = handler

    def _handle_key(self, key: str):
        """
        Handle key press

        Args:
            key: Key character
        """
        # Check for key bindings
        if key in self._key_bindings:
            self._key_bindings[key]()
            return

        # Default key handling
        self._default_key_handler(key)

    def _default_key_handler(self, key: str):
        """
        Default key handler

        Args:
            key: Key character
        """
        from .interactive import Key

        if self._state.input_mode == TUIInputMode.COMMAND:
            self._handle_command_key(key)
        elif self._state.input_mode == TUIInputMode.SEARCH:
            self._handle_search_key(key)
        else:
            self._handle_normal_key(key)

    def _handle_normal_key(self, key: str):
        """Handle key in normal mode"""
        from .interactive import Key

        if key == "q":
            self.stop()
        elif key == "j" or key == Key.DOWN:
            self._scroll_down()
        elif key == "k" or key == Key.UP:
            self._scroll_up()
        elif key == " " or key == Key.PAGE_DOWN:
            self._scroll_page_down()
        elif key == Key.PAGE_UP:
            self._scroll_page_up()
        elif key == ":":
            self._state.input_mode = TUIInputMode.COMMAND
            self._state.command_buffer = ""
        elif key == "/":
            self._state.input_mode = TUIInputMode.SEARCH
            self._state.search_query = ""
        elif key == ":":
            self._state.input_mode = TUIInputMode.COMMAND
        elif key == "h":
            self._show_help()

    def _handle_command_key(self, key: str):
        """Handle key in command mode"""
        from .interactive import Key

        if key == Key.ENTER:
            # Execute command
            self._execute_command(self._state.command_buffer)
        elif key == Key.ESC:
            # Cancel command
            self._state.input_mode = TUIInputMode.NORMAL
            self._state.command_buffer = ""
        elif key == Key.BACKSPACE:
            self._state.command_buffer = self._state.command_buffer[:-1]
        elif len(key) == 1:
            self._state.command_buffer += key

    def _handle_search_key(self, key: str):
        """Handle key in search mode"""
        from .interactive import Key

        if key == Key.ENTER:
            # Execute search
            self._execute_search(self._state.search_query)
        elif key == Key.ESC:
            # Cancel search
            self._state.input_mode = TUIInputMode.NORMAL
            self._state.search_query = ""
        elif key == Key.BACKSPACE:
            self._state.search_query = self._state.search_query[:-1]
        elif len(key) == 1:
            self._state.search_query += key

    def _execute_command(self, command: str):
        """
        Execute command

        Args:
            command: Command string
        """
        # Add to history
        if command:
            self._state.command_history.insert(0, command)
            self._state.history_index = -1

        # Parse command
        parts = command.strip().split(maxsplit=1)
        cmd = parts[0].lower() if parts else ""
        args = parts[1] if len(parts) > 1 else ""

        if cmd == "q":
            self.stop()
        elif cmd == "help":
            self._show_help()
        elif cmd == "reload":
            self._reload_page()
        elif cmd == "back":
            self._go_back()
        elif cmd == "b":
            self._go_back()
        elif cmd == "forward":
            self._go_forward()
        elif cmd == "f":
            self._go_forward()

        # Reset to normal mode
        self._state.input_mode = TUIInputMode.NORMAL
        self._state.command_buffer = ""

    def _execute_search(self, query: str):
        """
        Execute search (placeholder)

        Args:
            query: Search query
        """
        # Placeholder - actual search implementation in browser window
        self._current_match_index = 0
        self._state.input_mode = TUIInputMode.NORMAL

    # ========== Scrolling ==========

    def _scroll_down(self, lines: int = 1):
        """Scroll down"""
        self._state.scroll_position = min(
            self._state.scroll_position + lines,
            self._state.max_scroll
        )

    def _scroll_up(self, lines: int = 1):
        """Scroll up"""
        self._state.scroll_position = max(
            self._state.scroll_position - lines,
            0
        )

    def _scroll_page_down(self):
        """Scroll one page down"""
        region = self.get_region("content")
        page_size = region.height if region else 20
        self._scroll_down(page_size - 2)

    def _scroll_page_up(self):
        """Scroll one page up"""
        region = self.get_region("content")
        page_size = region.height if region else 20
        self._scroll_up(page_size - 2)

    # ========== Help ==========

    def _show_help(self):
        """Show help message"""
        from .text_renderer import TextRenderer, Color

        renderer = TextRenderer()

        help_text = """
╔════════════════════════════════════════════════════════════════╗
║                     Terminal Browser Help                      ║
╠════════════════════════════════════════════════════════════════╣
║  Navigation:                                                   ║
║    j, Down      - Scroll down                                  ║
║    k, Up        - Scroll up                                    ║
║    Space        - Page down                                    ║
║    Page Up/Down - Page up/down                                 ║
║    g            - Go to top                                    ║
║    G            - Go to bottom                                 ║
║                                                                ║
║  Commands:                                                     ║
║    :url          - Navigate to URL                             ║
║    :back/:b      - Go back in history                          ║
║    :forward/:f   - Go forward in history                       ║
║    :reload       - Reload current page                         ║
║    :help         - Show this help                              ║
║    :q            - Quit                                        ║
║                                                                ║
║  Search:                                                       ║
║    /pattern      - Search in page                              ║
║    n             - Next match                                  ║
║    N             - Previous match                              ║
║                                                                ║
║  Links:                                                        ║
║    1-9           - Open link by number                         ║
║    TAB           - Next link                                   ║
║    Shift+TAB     - Previous link                               ║
║    ENTER         - Open selected link                          ║
║                                                                ║
║  Misc:                                                         ║
║    q             - Quit                                        ║
║    h             - Show help                                   ║
╚════════════════════════════════════════════════════════════════╝
"""

        content = renderer.apply_color(help_text, Color.BRIGHT_WHITE)
        print(content)
        input("\nPress Enter to continue...")

    # ========== Placeholder methods ==========

    def _reload_page(self):
        """Reload current page (placeholder)"""
        self._state.status_message = "Reloading..."
        self._state.status_type = "info"

    def _go_back(self):
        """Go back in history (placeholder)"""
        self._state.status_message = "Going back..."
        self._state.status_type = "info"

    def _go_forward(self):
        """Go forward in history (placeholder)"""
        self._state.status_message = "Going forward..."
        self._state.status_type = "info"

    # ========== Main loop ==========

    def _main_loop(self):
        """Main event loop"""
        while self._running:
            # Check for input
            key = self._reader.get_key(timeout=0.1)

            if key:
                self._handle_key(key)

            # Render
            self.render()

    # ========== State access ==========

    @property
    def state(self) -> TUIState:
        """Get current TUI state"""
        return self._state

    @state.setter
    def state(self, value: TUIState):
        """Set TUI state"""
        self._state = value

    def get_terminal_size(self) -> Tuple[int, int]:
        """Get terminal size"""
        return self._terminal.get_terminal_size()
