"""
Text Renderer Module
Provides text formatting, color control, and layout rendering for terminal output.
"""

import re
import curses
from typing import Optional, List, Dict, Any, Tuple, TextIO
from dataclasses import dataclass, field
from enum import Enum


class Color(Enum):
    """ANSI color codes for terminal output"""
    BLACK = 30
    RED = 31
    GREEN = 32
    YELLOW = 33
    BLUE = 34
    MAGENTA = 35
    CYAN = 36
    WHITE = 37
    BRIGHT_BLACK = 90
    BRIGHT_RED = 91
    BRIGHT_GREEN = 92
    BRIGHT_YELLOW = 93
    BRIGHT_BLUE = 94
    BRIGHT_MAGENTA = 95
    BRIGHT_CYAN = 96
    BRIGHT_WHITE = 97

    # Background colors
    BG_BLACK = 40
    BG_RED = 41
    BG_GREEN = 42
    BG_YELLOW = 43
    BG_BLUE = 44
    BG_MAGENTA = 45
    BG_CYAN = 46
    BG_WHITE = 47
    BG_BRIGHT_BLACK = 100
    BG_BRIGHT_RED = 101
    BG_BRIGHT_GREEN = 102
    BG_BRIGHT_YELLOW = 103
    BG_BRIGHT_BLUE = 104
    BG_BRIGHT_MAGENTA = 105
    BG_BRIGHT_CYAN = 106
    BG_BRIGHT_WHITE = 107


class Style(Enum):
    """ANSI style codes for terminal output"""
    RESET = 0
    BOLD = 1
    DIM = 2
    ITALIC = 3
    UNDERLINE = 4
    BLINK = 5
    REVERSE = 7
    HIDDEN = 8
    STRIKETHROUGH = 9


@dataclass
class RenderConfig:
    """Configuration for text rendering"""
    enable_colors: bool = True
    enable_styles: bool = True
    width: int = 80
    height: int = 24
    tab_width: int = 4
    link_color: Color = Color.BLUE
    link_underline: bool = True
    header_color: Color = Color.CYAN
    text_color: Color = Color.WHITE
    error_color: Color = Color.RED
    success_color: Color = Color.GREEN
    warning_color: Color = Color.YELLOW
    code_color: Color = Color.BRIGHT_YELLOW
    quote_color: Color = Color.GREEN
    list_bullet: str = "•"
    show_line_numbers: bool = False


@dataclass
class RenderNode:
    """Base class for render nodes"""
    type: str
    content: str
    children: List['RenderNode'] = field(default_factory=list)
    attributes: Dict[str, Any] = field(default_factory=dict)
    styles: List[Style] = field(default_factory=list)
    color: Optional[Color] = None
    bg_color: Optional[Color] = None


class TextRenderer:
    """
    Text renderer with formatting, colors, and layout support.

    This class provides methods for rendering HTML-like content to terminal
    with support for ANSI colors, styles, and various layout elements.
    """

    def __init__(self, config: Optional[RenderConfig] = None):
        """
        Initialize text renderer

        Args:
            config: Rendering configuration (optional, uses defaults if None)
        """
        self._config = config or RenderConfig()
        self._cache: Dict[str, List[str]] = {}

    # ========== ANSI escape codes ==========

    def _color_code(self, color: Color) -> str:
        """Get ANSI escape code for color"""
        if not self._config.enable_colors:
            return ""
        return f"\033[{color.value}m"

    def _style_code(self, style: Style) -> str:
        """Get ANSI escape code for style"""
        if not self._config.enable_styles:
            return ""
        return f"\033[{style.value}m"

    def _reset_codes(self) -> str:
        """Reset all ANSI codes"""
        return self._style_code(Style.RESET)

    def apply_style(self, text: str, *styles: Style) -> str:
        """
        Apply styles to text

        Args:
            text: Text to style
            *styles: Styles to apply

        Returns:
            Styled text with ANSI escape codes
        """
        if not self._config.enable_styles:
            return text

        codes = " ".join(str(s.value) for s in styles if s != Style.RESET)
        result = f"\033[{codes}m{text}{self._reset_codes()}"
        return result

    def apply_color(self, text: str, color: Optional[Color],
                    bg_color: Optional[Color] = None) -> str:
        """
        Apply colors to text

        Args:
            text: Text to color
            color: Foreground color
            bg_color: Background color

        Returns:
            Colored text with ANSI escape codes
        """
        if not self._config.enable_colors or (color is None and bg_color is None):
            return text

        codes = []
        if color:
            codes.append(str(color.value))
        if bg_color:
            codes.append(str(bg_color.value))

        result = f"\033[{';'.join(codes)}m{text}{self._reset_codes()}"
        return result

    # ========== Text wrapping and layout ==========

    def wrap_text(self, text: str, width: Optional[int] = None,
                  indent: int = 0, subsequent_indent: int = 0) -> List[str]:
        """
        Wrap text to fit within specified width

        Args:
            text: Text to wrap
            width: Maximum line width (uses config default if None)
            indent: Indentation for first line
            subsequent_indent: Indentation for subsequent lines

        Returns:
            List of wrapped lines
        """
        width = width or self._config.width
        if indent >= width:
            indent = 0

        # Process tabs
        text = text.replace("\t", " " * self._config.tab_width)

        # Remove existing line breaks for wrapping
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Split into paragraphs (preserve empty lines)
        paragraphs = text.split("\n")

        result = []
        for para in paragraphs:
            if not para.strip():
                result.append("")
                continue

            # Wrap paragraph
            words = para.split()
            if not words:
                result.append("")
                continue

            line = " " * indent
            for word in words:
                # Check if we need to start a new line
                if len(line) + len(word) + 1 > width + (subsequent_indent if len(result) > 0 else indent):
                    result.append(line.rstrip())
                    line = " " * subsequent_indent

                if line.strip():  # Add space if line has content
                    line += " "
                line += word

            result.append(line.rstrip())

        return result

    def truncate_text(self, text: str, max_length: int,
                      ellipsis: str = "...") -> str:
        """
        Truncate text to fit within max length

        Args:
            text: Text to truncate
            max_length: Maximum length
            ellipsis: Ellipsis string to add when truncated

        Returns:
            Truncated text
        """
        if len(text) <= max_length:
            return text

        # Reserve space for ellipsis
        return text[:max_length - len(ellipsis)] + ellipsis

    def align_text(self, text: str, width: int,
                   alignment: str = "left") -> str:
        """
        Align text within width

        Args:
            text: Text to align
            width: Target width
            alignment: 'left', 'center', or 'right'

        Returns:
            Aligned text
        """
        if len(text) >= width:
            return text[:width]

        if alignment == "center":
            padding = (width - len(text)) // 2
            return " " * padding + text + " " * (width - len(text) - padding)
        elif alignment == "right":
            return " " * (width - len(text)) + text
        else:  # left
            return text + " " * (width - len(text))

    # ========== Element rendering ==========

    def render_header(self, text: str, level: int = 1) -> str:
        """
        Render a heading

        Args:
            text: Heading text
            level: Heading level (1-6)

        Returns:
            Rendered heading
        """
        # Number of underline characters decreases with level
        widths = {1: "=", 2: "-", 3: "~", 4: "#", 5: "=", 6: "-"}

        if level <= 3:
            # Use underline style
            underline = widths.get(level, "-") * len(text)
            result = f"\n{self.apply_color(text, self._config.header_color, Style.BOLD)}\n"
            result += self.apply_color(underline, self._config.header_color) + "\n"
            return result
        else:
            # Use prefix style
            prefix = "#" * level
            result = f"\n{prefix} {self.apply_color(text, self._config.header_color)}\n"
            return result

    def render_link(self, text: str, url: str,
                    display_url: bool = False,
                    max_url_length: int = 50) -> str:
        """
        Render a link

        Args:
            text: Link text
            url: Link URL
            display_url: Whether to display the URL after the text
            max_url_length: Maximum length for displayed URL

        Returns:
            Rendered link
        """
        styles = []
        if self._config.link_underline:
            styles.append(Style.UNDERLINE)

        result = self.apply_color(text, self._config.link_color) + ""

        if display_url:
            truncated_url = self.truncate_text(url, max_url_length)
            url_text = self.apply_color(
                f" [{truncated_url}]",
                self._config.text_color
            )
            result += url_text

        return result

    def render_list(self, items: List[str], ordered: bool = False,
                    bullet: Optional[str] = None, indent: int = 0) -> str:
        """
        Render a list

        Args:
            items: List items
            ordered: True for numbered list, False for bulleted
            bullet: Custom bullet character (uses config default if None)
            indent: Indentation level (in spaces)

        Returns:
            Rendered list
        """
        if not items:
            return ""

        bullet_char = bullet or self._config.list_bullet
        indent_str = " " * indent

        result_lines = []
        for i, item in enumerate(items):
            if ordered:
                prefix = f"{i + 1}."
            else:
                prefix = bullet_char

            # Wrap item text
            wrapped = self.wrap_text(
                item,
                width=self._config.width - indent
            )

            if wrapped:
                # Add prefix and indent to first line
                result_lines.append(indent_str + " " + prefix + " " + wrapped[0])

                # Add indentation only for subsequent lines
                for line in wrapped[1:]:
                    result_lines.append(indent_str + "   " + line)

        return "\n".join(result_lines) + "\n"

    def render_table(self, headers: List[str],
                     rows: List[List[str]],
                     align: Optional[List[str]] = None,
                     padding: int = 2) -> str:
        """
        Render a table

        Args:
            headers: Column headers
            rows: Table rows
            align: List of alignments ('left', 'center', 'right') per column
            padding: Cell padding

        Returns:
            Rendered table
        """
        if not rows:
            return ""

        # Set default alignments
        if align is None:
            align = ["left"] * len(headers)
        elif len(align) < len(headers):
            align.extend(["left"] * (len(headers) - len(align)))

        # Calculate column widths
        col_widths = [len(h) for h in headers]
        for row in rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(str(cell)))

        # Render header
        result = []
        header_cells = []
        for i, h in enumerate(headers):
            aligned = self.align_text(h, col_widths[i], align[i])
            header_cells.append(self.apply_color(
                " " * padding + aligned + " " * padding,
                self._config.header_color,
                Style.BOLD
            ))

        header_line = "".join(header_cells)
        result.append(header_line)

        # Render separator
        separator = ""
        for width in col_widths:
            separator += "─" * (width + padding * 2)
            separator += "┼"
        separator = separator[:-1]  # Remove last separator
        separator = self.apply_color(separator, self._config.header_color)
        result.append(separator)

        # Render rows
        for row in rows:
            row_cells = []
            for i, cell in enumerate(row[:len(col_widths)]):
                text = str(cell) if cell is not None else ""
                aligned = self.align_text(text, col_widths[i], align[i])
                row_cells.append(" " * padding + aligned + " " * padding)

            row_line = "".join(row_cells)
            result.append(row_line)

        return "\n".join(result) + "\n"

    def render_code(self, code: str, language: Optional[str] = None,
                    show_line_numbers: Optional[bool] = None) -> str:
        """
        Render a code block

        Args:
            code: Code content
            language: Programming language (for info only)
            show_line_numbers: Whether to show line numbers

        Returns:
            Rendered code block
        """
        if show_line_numbers is None:
            show_line_numbers = self._config.show_line_numbers

        lines = code.split("\n")

        # Calculate line number width
        line_num_width = len(str(len(lines))) if show_line_numbers else 0

        result = []
        for i, line in enumerate(lines, 1):
            if show_line_numbers:
                line_num = str(i).rjust(line_num_width)
                line_num_str = self.apply_color(
                    f"{line_num} │ ",
                    self._config.text_color,
                    Style.DIM
                )
                result.append(line_num_str + self.apply_color(line, self._config.code_color))
            else:
                result.append(self.apply_color(line, self._config.code_color))

        return "\n".join(result) + "\n"

    def render_quote(self, text: str) -> str:
        """
        Render a block quote

        Args:
            text: Quote text

        Returns:
            Rendered quote
        """
        wrapped = self.wrap_text(text, width=self._config.width - 2)

        result = []
        for line in wrapped:
            quote_char = self.apply_color("│", self._config.quote_color)
            padding = " " if line.strip() else " "
            quote_line = self.apply_color(
                padding + line,
                self._config.text_color,
                Style.DIM
            )
            result.append(f"{quote_char}{quote_line}")

        return "\n".join(result) + "\n"

    # ========== Progress bars and indicators ==========

    def render_progress_bar(self, progress: float, width: int = 40,
                            color: Optional[Color] = None,
                            filled_char: str = "█",
                            empty_char: str = "░") -> str:
        """
        Render a progress bar

        Args:
            progress: Progress value (0.0 to 1.0)
            width: Bar width in characters
            color: Bar color (uses success color if None)
            filled_char: Character for filled portion
            empty_char: Character for empty portion

        Returns:
            Rendered progress bar
        """
        progress = max(0.0, min(1.0, progress))
        bar_color = color or self._config.success_color

        filled_width = int(width * progress)
        empty_width = width - filled_width

        bar = filled_char * filled_width + empty_char * empty_width
        percentage = f"{progress * 100:.1f}%"

        result = self.apply_color(bar, bar_color)
        result += f" {percentage}"

        return result

    def render_spinner(self, frame: int = 0,
                       color: Optional[Color] = None) -> str:
        """
        Render a spinner animation frame

        Args:
            frame: Animation frame number (0-3)
            color: Spinner color (uses warning color if None)

        Returns:
            Spinner character
        """
        spinner_chars = ["│", "/", "─", "\\"]
        char = spinner_chars[frame % 4]
        spinner_color = color or self._config.warning_color

        return self.apply_color(char, spinner_color)

    # ========== Status messages ==========

    def render_error(self, text: str, title: str = "ERROR") -> str:
        """
        Render an error message

        Args:
            text: Error message
            title: Error title

        Returns:
            Rendered error message
        """
        title_text = self.apply_color(f"[{title}]", self._config.error_color, Style.BOLD)
        message_text = self.apply_color(text, self._config.error_color)

        return f"{title_text} {message_text}"

    def render_success(self, text: str, title: str = "SUCCESS") -> str:
        """
        Render a success message

        Args:
            text: Success message
            title: Success title

        Returns:
            Rendered success message
        """
        title_text = self.apply_color(f"[{title}]", self._config.success_color, Style.BOLD)
        message_text = self.apply_color(text, self._config.success_color)

        return f"{title_text} {message_text}"

    def render_warning(self, text: str, title: str = "WARNING") -> str:
        """
        Render a warning message

        Args:
            text: Warning message
            title: Warning title

        Returns:
            Rendered warning message
        """
        title_text = self.apply_color(f"[{title}]", self._config.warning_color, Style.BOLD)
        message_text = self.apply_color(text, self._config.warning_color)

        return f"{title_text} {message_text}"

    def render_info(self, text: str, title: str = "INFO") -> str:
        """
        Render an info message

        Args:
            text: Info message
            title: Info title

        Returns:
            Rendered info message
        """
        title_text = self.apply_color(f"[{title}]", self._config.header_color, Style.BOLD)
        return f"{title_text} {text}"

    # ========== HTML-like rendering ==========

    def render_html_text(self, html: str) -> str:
        """
        Simple HTML to plain text renderer

        Args:
            html: HTML content

        Returns:
            Rendered text with basic formatting
        """
        # This is a simple implementation. For full HTML support,
        # use BeautifulSoup as in the browser parser.

        # Remove HTML tags but keep content
        result = re.sub(r'<[^>]+>', '', html)

        # Convert HTML entities
        result = result.replace('&amp;', '&')
        result = result.replace('&lt;', '<')
        result = result.replace('&gt;', '>')
        result = result.replace('&quot;', '"')
        result = result.replace('&#39;', "'")

        return result

    # ========== Pagination ==========

    def paginate(self, text: str, page: int = 0, page_size: Optional[int] = None) -> Dict[str, Any]:
        """
        Paginate text content

        Args:
            text: Text to paginate
            page: Page number (0-indexed)
            page_size: Lines per page (uses config height if None)

        Returns:
            Dictionary with page_content, total_pages, current_page
        """
        page_size = page_size or self._config.height
        lines = text.split("\n")

        total_pages = (len(lines) + page_size - 1) // page_size
        start = page * page_size
        end = start + page_size

        page_content = "\n".join(lines[start:end])

        return {
            "content": page_content,
            "total_pages": total_pages,
            "current_page": min(page, total_pages - 1) if total_pages > 0 else 0,
            "has_next": page < total_pages - 1,
            "has_prev": page > 0,
            "total_lines": len(lines)
        }

    # ========== Utility methods ==========

    def strip_ansi_codes(self, text: str) -> str:
        """
        Remove all ANSI escape codes from text

        Args:
            text: Text with ANSI codes

        Returns:
            Plain text without ANSI codes
        """
        # ANSI escape code pattern
        ansi_pattern = re.compile(r'\033\[[0-9;]*[a-zA-Z]')
        return ansi_pattern.sub('', text)

    def measure_text(self, text: str) -> int:
        """
        Get the display width of text (without ANSI codes)

        Args:
            text: Text to measure

        Returns:
            Display width in characters
        """
        return len(self.strip_ansi_codes(text))

    def clear_line(self) -> str:
        """Get ANSI code to clear current line"""
        return "\033[2K\r"

    def move_cursor(self, row: int, col: int = 1) -> str:
        """
        Get ANSI code to move cursor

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

    def clear_screen(self) -> str:
        """Clear screen"""
        return "\033[2J\033[H"

    # ========== Configuration ==========

    @property
    def config(self) -> RenderConfig:
        """Get current configuration"""
        return self._config

    @config.setter
    def config(self, config: RenderConfig):
        """Update configuration"""
        self._config = config

    def update_config(self, **kwargs) -> 'TextRenderer':
        """
        Update configuration with new values

        Args:
            **kwargs: Configuration parameters to update

        Returns:
            Self for method chaining
        """
        for key, value in kwargs.items():
            if hasattr(self._config, key):
                setattr(self._config, key, value)
        return self
