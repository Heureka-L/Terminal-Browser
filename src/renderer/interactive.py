"""
Interactive Controls Module
Provides interactive terminal controls (links, buttons, menus, etc.).
"""

from typing import Optional, List, Dict, Any, Callable, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum

# Import Style for use in rendering
try:
    from .text_renderer import Style
except ImportError:
    # Define a dummy Style enum if import fails
    from enum import Enum as _Enum
    class Style(_Enum):
        DIM = 2



class InteractionMode(Enum):
    """Interaction modes"""
    BROWSE = "browse"  # Cursor browsing mode
    COMMAND = "command"  # Command input mode
    SEARCH = "search"  # Search mode


class Key(Enum):
    """Key codes for keyboard input"""
    # Special keys
    ENTER = "\r"
    ESC = "\x1b"
    TAB = "\t"
    BACKSPACE = "\x7f"
    DELETE = "\x1b[3~"

    # Arrow keys
    UP = "\x1b[A"
    DOWN = "\x1b[B"
    LEFT = "\x1b[C"
    RIGHT = "\x1b[D"

    # Page navigation
    PAGE_UP = "\x1b[5~"
    PAGE_DOWN = "\x1b[6~"
    HOME = "\x1b[H"
    END = "\x1b[F"

    # Function keys
    F1 = "\x1bOP"
    F2 = "\x1bOQ"
    F3 = "\x1bOR"
    F4 = "\x1bOS"
    F5 = "\x1b[15~"
    F10 = "\x1b[21~"

    # Common shortcuts
    CTRL_C = "\x03"
    CTRL_L = "\x0c"
    CTRL_D = "\x04"
    CTRL_G = "\x07"
    CTRL_N = "\x0e"
    CTRL_P = "\x10"

    # Unknown key for capturing without interpretation
    UNKNOWN = ""


@dataclass
class Link:
    """Interactive link element"""
    id: int
    text: str
    url: str
    line: int
    col: int
    selected: bool = False
    visited: bool = False
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FormField:
    """Form field element"""
    id: int
    name: str
    field_type: str  # text, password, checkbox, radio, select, textarea
    value: str = ""
    placeholder: str = ""
    options: List[str] = field(default_factory=list)  # For select/radio
    checked: bool = False  # For checkbox/radio
    line: int = 0
    col: int = 0
    width: int = 20


@dataclass
class Button:
    """Interactive button element"""
    id: int
    text: str
    action: str  # submit, reset, button
    callback: Optional[Callable] = None
    line: int = 0
    col: int = 0
    selected: bool = False


@dataclass
class MenuItem:
    """Menu item"""
    text: str
    action: str
    shortcut: Optional[str] = None
    callback: Optional[Callable] = None
    enabled: bool = True


@dataclass
class Menu:
    """Menu with items"""
    title: str
    items: List[MenuItem]
    visible: bool = False
    selected_index: int = 0


@dataclass
class SearchMatch:
    """Search result match"""
    text: str
    line: int
    start_col: int
    end_col: int
    context: str


class InteractiveRenderer:
    """
    Renders interactive controls and handles user input.

    Provides support for clickable links, form fields, menus,
    and other interactive elements in the terminal.
    """

    def __init__(self, width: int = 80):
        """
        Initialize interactive renderer

        Args:
            width: Terminal width
        """
        self._width = width
        self._links: List[Link] = []
        self._form_fields: List[FormField] = []
        self._buttons: List[Button] = []
        self._menus: Dict[str, Menu] = {}
        self._selected_link_id: Optional[int] = None
        self._selected_button_id: Optional[int] = None
        self._search_matches: List[SearchMatch] = []
        self._current_match_index: int = 0

    # ========== Link rendering ==========

    def add_link(
        self,
        text: str,
        url: str,
        line: int = 0,
        col: int = 0,
        **attributes
    ) -> Link:
        """
        Add a link to the renderer

        Args:
            text: Link display text
            url: Link URL
            line: Line number (for rendering)
            col: Column number (for rendering)
            **attributes: Additional attributes

        Returns:
            Created Link object
        """
        link_id = len(self._links) + 1
        link = Link(
            id=link_id,
            text=text,
            url=url,
            line=line,
            col=col,
            attributes=attributes
        )
        self._links.append(link)
        return link

    def render_link(self, link: Link, selected: bool = False) -> str:
        """
        Render a link

        Args:
            link: Link to render
            selected: Whether this link is selected

        Returns:
            Rendered link string
        """
        from .text_renderer import TextRenderer, Color, Style

        renderer = TextRenderer()

        # Link number prefix
        number = f"[{link.id}]"

        if selected:
            # Highlight selected link
            display_text = renderer.apply_style(
                link.text,
                Style.BOLD,
                Style.REVERSE
            )
            display_text = renderer.apply_color(display_text, Color.BRIGHT_YELLOW)
            number = renderer.apply_color(number, Color.BRIGHT_YELLOW)
        else:
            # Normal link
            display_text = renderer.apply_style(
                link.text,
                Style.UNDERLINE
            )
            if link.visited:
                display_text = renderer.apply_color(display_text, Color.BRIGHT_BLUE)
            else:
                display_text = renderer.apply_color(display_text, Color.CYAN)
            number = renderer.apply_color(number, Color.BRIGHT_BLACK, Style.DIM)

        return f"{number} {display_text}"

    def get_link_by_index(self, index: int) -> Optional[Link]:
        """
        Get link by index (1-based)

        Args:
            index: Link index

        Returns:
            Link or None
        """
        for link in self._links:
            if link.id == index:
                return link
        return None

    def select_link(self, link_id: Optional[int]) -> Optional[Link]:
        """
        Select a link by ID

        Args:
            link_id: Link ID, None to deselect

        Returns:
            Selected link or None
        """
        # Clear previous selection
        for link in self._links:
            link.selected = False

        self._selected_link_id = link_id

        if link_id is not None:
            link = self.get_link_by_index(link_id)
            if link:
                link.selected = True
                return link

        return None

    def select_next_link(self) -> Optional[Link]:
        """
        Select the next link

        Returns:
            Selected link or None
        """
        if not self._links:
            return None

        current_idx = 0
        if self._selected_link_id:
            for i, link in enumerate(self._links):
                if link.id == self._selected_link_id:
                    current_idx = i
                    break

        next_idx = (current_idx + 1) % len(self._links)
        return self.select_link(self._links[next_idx].id)

    def select_prev_link(self) -> Optional[Link]:
        """
        Select the previous link

        Returns:
            Selected link or None
        """
        if not self._links:
            return None

        current_idx = 0
        if self._selected_link_id:
            for i, link in enumerate(self._links):
                if link.id == self._selected_link_id:
                    current_idx = i
                    break

        prev_idx = (current_idx - 1) % len(self._links)
        return self.select_link(self._links[prev_idx].id)

    # ========== Form field rendering ==========

    def add_form_field(
        self,
        name: str,
        field_type: str,
        value: str = "",
        placeholder: str = "",
        width: int = 20,
        line: int = 0,
        col: int = 0,
        checked: bool = False,
        **options
    ) -> FormField:
        """
        Add a form field

        Args:
            name: Field name
            field_type: Field type
            value: Initial value
            placeholder: Placeholder text
            width: Field width
            line: Line number
            col: Column number
            checked: For checkbox/radio
            **options: Additional options

        Returns:
            Created FormField object
        """
        field_id = len(self._form_fields) + 1
        field = FormField(
            id=field_id,
            name=name,
            field_type=field_type,
            value=value,
            placeholder=placeholder,
            width=width,
            line=line,
            col=col,
            checked=checked
        )
        # Add options if any (for select/radio)
        if 'options' in options:
            field.options = options['options']

        self._form_fields.append(field)
        return field

    def render_form_field(self, field: FormField) -> str:
        """
        Render a form field

        Args:
            field: Form field to render

        Returns:
            Rendered field string
        """
        from .text_renderer import TextRenderer, Color

        renderer = TextRenderer()

        label = f"{field.name}: "

        if field.field_type in ("text", "password"):
            # Text input
            display_value = field.value if field.value else field.placeholder

            if field.field_type == "password":
                display_value = "*" * len(display_value)

            # Add brackets around value
            value_display = f"[{display_value:<{field.width}}]"
            return f"{label}{renderer.apply_color(value_display, Color.WHITE)}"

        elif field.field_type == "checkbox":
            # Checkbox
            checked = "✓" if field.checked else " "
            checkbox = f"[{checked}] {field.placeholder or field.name}"
            return renderer.apply_color(checkbox, Color.WHITE)

        elif field.field_type == "radio":
            # Radio button
            checked = "●" if field.checked else "○"
            radio = f"{checked} {field.placeholder or field.name}"
            return renderer.apply_color(radio, Color.WHITE)

        elif field.field_type == "select":
            # Select dropdown
            display_value = field.value if field.value else field.placeholder
            select_display = f"[{display_value:<{field.width}}]"
            return f"{label}{renderer.apply_color(select_display, Color.WHITE, Style.DIM)}"

        elif field.field_type == "textarea":
            # Textarea (multi-line)
            lines = field.value.split("\n") if field.value else [field.placeholder]
            result = f"{label}\n"
            for i, line in enumerate(lines):
                prefix = "│ " if i > 0 else "└─"
                result += f"  {prefix}{line}\n"
            return result

        return label

    def get_form_data(self) -> Dict[str, Any]:
        """
        Get current form data from all fields

        Returns:
            Dictionary of field names to values
        """
        data = {}

        for field in self._form_fields:
            if field.field_type == "checkbox":
                data[field.name] = field.checked
            elif field.field_type == "radio":
                if field.checked:
                    data[field.name] = field.value
            else:
                data[field.name] = field.value

        return data

    # ========== Button rendering ==========

    def add_button(
        self,
        text: str,
        action: str,
        callback: Optional[Callable] = None
    ) -> Button:
        """
        Add a button

        Args:
            text: Button text
            action: Button action type
            callback: Callback function

        Returns:
            Created Button object
        """
        button_id = len(self._buttons) + 1
        button = Button(
            id=button_id,
            text=text,
            action=action,
            callback=callback
        )
        self._buttons.append(button)
        return button

    def render_button(self, button: Button, selected: bool = False) -> str:
        """
        Render a button

        Args:
            button: Button to render
            selected: Whether button is selected

        Returns:
            Rendered button string
        """
        from .text_renderer import TextRenderer, Color, Style

        renderer = TextRenderer()

        if selected:
            text = renderer.apply_style(button.text, Style.BOLD, Style.REVERSE)
            text = renderer.apply_color(text, Color.BRIGHT_YELLOW)
            border = "[ " + text + " ]"
        else:
            text = renderer.apply_style(button.text, Style.BOLD)
            text = renderer.apply_color(text, Color.BRIGHT_BLUE)
            border = "[ " + text + " ]"

        return border

    # ========== Menu rendering ==========

    def add_menu(self, name: str, title: str, items: List[MenuItem]) -> Menu:
        """
        Add a menu

        Args:
            name: Menu identifier
            title: Menu title
            items: Menu items

        Returns:
            Created Menu object
        """
        menu = Menu(title=title, items=items)
        self._menus[name] = menu
        return menu

    def render_menu(self, menu: Menu) -> str:
        """
        Render a menu

        Args:
            menu: Menu to render

        Returns:
            Rendered menu string
        """
        from .text_renderer import TextRenderer, Color, Style

        renderer = TextRenderer()

        result = []

        # Title bar
        title = renderer.apply_style(menu.title, Style.BOLD)
        title = renderer.apply_color(title, Color.WHITE, Color.BRIGHT_BLUE)
        result.append(title)

        # Items
        for i, item in enumerate(menu.items):
            if not item.enabled:
                continue

            prefix = " "
            if i == menu.selected_index:
                prefix = "▶"
                text = renderer.apply_style(item.text, Style.BOLD)
                text = renderer.apply_color(text, Color.BRIGHT_YELLOW)
            else:
                text = item.text

            shortcut_part = f" ({item.shortcut})" if item.shortcut else ""
            result.append(f"  {prefix} {text}{shortcut_part}")

        return "\n".join(result)

    # ========== Search highlighting ==========

    def add_search_match(
        self,
        text: str,
        line: int,
        start_col: int,
        end_col: int,
        context: str = ""
    ) -> SearchMatch:
        """
        Add a search result match

        Args:
            text: Matched text
            line: Line number
            start_col: Start column
            end_col: End column
            context: Context string

        Returns:
            Created SearchMatch object
        """
        match = SearchMatch(
            text=text,
            line=line,
            start_col=start_col,
            end_col=end_col,
            context=context
        )
        self._search_matches.append(match)
        return match

    def clear_search_matches(self):
        """Clear all search matches"""
        self._search_matches = []
        self._current_match_index = 0

    def highlight_text(self, text: str, query: str) -> str:
        """
        Highlight search query in text

        Args:
            text: Text to highlight
            query: Search query

        Returns:
            Text with highlighted matches
        """
        from .text_renderer import TextRenderer, Color, Style
        import re

        if not query:
            return text

        renderer = TextRenderer()

        # Create pattern for highlighting
        pattern = re.compile(re.escape(query), re.IGNORECASE)

        def replace_match(match):
            highlighted = renderer.apply_style(match.group(), Style.REVERSE)
            highlighted = renderer.apply_color(highlighted, Color.BRIGHT_YELLOW)
            return highlighted

        result = pattern.sub(replace_match, text)
        return result

    def next_match(self) -> Optional[SearchMatch]:
        """
        Get next search match

        Returns:
            Next match or None
        """
        if not self._search_matches:
            return None

        # Get current index first, then increment
        current_index = self._current_match_index
        self._current_match_index = (self._current_match_index + 1) % len(self._search_matches)
        return self._search_matches[current_index]

    def prev_match(self) -> Optional[SearchMatch]:
        """
        Get previous search match

        Returns:
            Previous match or None
        """
        if not self._search_matches:
            return None

        self._current_match_index = (self._current_match_index - 1) % len(self._search_matches)
        return self._search_matches[self._current_match_index]

    # ========== Scrollbar rendering ==========

    def render_scrollbar(
        self,
        content_height: int,
        viewport_height: int,
        scroll_position: int,
        position: str = "right"
    ) -> str:
        """
        Render a scrollbar

        Args:
            content_height: Total height of content in lines
            viewport_height: Visible height in lines
            scroll_position: Current scroll position (0-based)
            position: 'left' or 'right'

        Returns:
            Rendered scrollbar string
        """
        from .text_renderer import TextRenderer, Color

        if content_height <= viewport_height:
            return ""

        renderer = TextRenderer()

        # Calculate thumb size and position
        thumb_size = max(1, int(viewport_height * viewport_height / content_height))
        thumb_position = int(scroll_position * (viewport_height - thumb_size) / (content_height - viewport_height))

        # Build scrollbar
        scrollbar_lines = []
        for i in range(viewport_height):
            if i >= thumb_position and i < thumb_position + thumb_size:
                char = "█"
                color = Color.BRIGHT_BLUE
            else:
                char = "░"
                color = Color.BRIGHT_BLACK

            line = renderer.apply_color(char, color, Style.DIM)
            scrollbar_lines.append(line)

        if position == "left":
            # Add padding after scrollbar
            return "\n".join(line + " " for line in scrollbar_lines)
        else:
            # Add padding before scrollbar
            return "\n".join(" " + line for line in scrollbar_lines)

    # ========== Status indicators ==========

    def render_status_indicator(self, status: str, message: str = "") -> str:
        """
        Render a status indicator

        Args:
            status: Status type ('loading', 'success', 'error', 'warning', 'info')
            message: Status message

        Returns:
            Rendered status indicator
        """
        from .text_renderer import TextRenderer, Color

        renderer = TextRenderer()

        icons = {
            "loading": "⏳",
            "success": "✓",
            "error": "✗",
            "warning": "⚠",
            "info": "ℹ"
        }

        colors = {
            "loading": Color.YELLOW,
            "success": Color.GREEN,
            "error": Color.RED,
            "warning": Color.YELLOW,
            "info": Color.CYAN
        }

        icon = icons.get(status, "•")
        color = colors.get(status, Color.WHITE)

        indicator = renderer.apply_color(icon, color)
        result = f"{indicator} {message}" if message else indicator

        return result

    # ========== Helper methods ==========

    def clear_all(self):
        """Clear all interactive elements"""
        self._links.clear()
        self._form_fields.clear()
        self._buttons.clear()
        self._menus.clear()
        self._links = []
        self._form_fields = []
        self._buttons = []
        self._selected_link_id = None
        self._selected_button_id = None
        self.clear_search_matches()

    def get_all_links(self) -> List[Link]:
        """Get all links"""
        return self._links

    def get_all_buttons(self) -> List[Button]:
        """Get all buttons"""
        return self._buttons

    def get_all_form_fields(self) -> List[FormField]:
        """Get all form fields"""
        return self._form_fields
