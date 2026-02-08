"""
ASCII Art Module
Converts images to ASCII art for terminal display.
"""

from typing import List, Optional, Tuple
from enum import Enum
from io import BytesIO
import base64
from dataclasses import dataclass


class Charset(Enum):
    """Character sets for ASCII art conversion"""

    # Simple charset for small output
    SIMPLE = " .:-=+*#%"

    # Standard charset with good contrast
    STANDARD = " .:-=+*#%@"

    # Detailed charset for higher resolution
    DETAILED = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"

    # Block charset for blocky style
    BLOCK = " ░▒▓█"

    # Binary charset (just black and white)
    BINARY = " @"

    # High contrast charset
    HIGH_CONTRAST = " .,:;i1tfLCG08@"


@dataclass
class AsciiArtConfig:
    """Configuration for ASCII art conversion"""
    charset: Charset = Charset.STANDARD
    width: Optional[int] = None  # Auto-calculate based on terminal width
    height: Optional[int] = None  # Set to maintain aspect ratio
    invert: bool = False  # Invert colors
    colored: bool = False  # Use ANSI colors
    terminal_width: int = 80  # Default terminal width


class ImageSource:
    """Base class for image sources"""

    def to_pil_image(self):
        """Convert to PIL Image"""
        raise NotImplementedError("Subclasses must implement to_pil_image()")


class FileImageSource(ImageSource):
    """Image source from file path"""

    def __init__(self, path: str):
        self.path = path

    def to_pil_image(self):
        try:
            from PIL import Image
            return Image.open(self.path)
        except ImportError:
            raise ImportError(
                "PIL/Pillow is required for image processing. "
                "Install with: pip install Pillow"
            )


class BytesImageSource(ImageSource):
    """Image source from bytes"""

    def __init__(self, data: bytes):
        self.data = data

    def to_pil_image(self):
        try:
            from PIL import Image
            return Image.open(BytesIO(self.data))
        except ImportError:
            raise ImportError(
                "PIL/Pillow is required for image processing. "
                "Install with: pip install Pillow"
            )


class AsciiArtConverter:
    """
    Converts images to ASCII art.

    Supports various character sets, size controls, and color modes.
    """

    def __init__(self, config: Optional[AsciiArtConfig] = None):
        """
        Initialize ASCII art converter

        Args:
            config: Conversion configuration
        """
        self._config = config or AsciiArtConfig()

    # ========== Main conversion methods ==========

    def convert(
        self,
        image_source: ImageSource,
        width: Optional[int] = None,
        height: Optional[int] = None
    ) -> str:
        """
        Convert an image to ASCII art

        Args:
            image_source: Image source (file path, bytes, etc.)
            width: Output width in characters (overrides config)
            height: Output height in characters (overrides config)

        Returns:
            ASCII art string

        Raises:
            ImportError: If PIL is not installed
            Exception: If image conversion fails
        """
        try:
            # Import PIL
            from PIL import Image
        except ImportError:
            raise ImportError(
                "PIL/Pillow is required for ASCII art conversion. "
                "Install with: pip install Pillow"
            )

        # Load image
        image = image_source.to_pil_image()

        # Convert to grayscale
        grayscale_image = self._to_grayscale(image)

        # Calculate size
        output_width = width or self._config.width
        output_height = height or self._config.height

        if output_width is None and output_height is None:
            # Use terminal width if no size specified
            output_width = min(
                self._config.terminal_width - 4,
                grayscale_image.width // 2
            )
            output_height = None

        # Resize image
        resized = self._resize_image(
            grayscale_image,
            output_width,
            output_height
        )

        # Convert to ASCII
        ascii_art = self._image_to_ascii(resized)

        return ascii_art

    def convert_base64(
        self,
        base64_data: str,
        width: Optional[int] = None,
        height: Optional[int] = None
    ) -> str:
        """
        Convert base64-encoded image to ASCII art

        Args:
            base64_data: Base64 encoded image data
            width: Output width in characters
            height: Output height in characters

        Returns:
            ASCII art string
        """
        # Decode base64
        image_data = base64.b64decode(base64_data)
        source = BytesImageSource(image_data)
        return self.convert(source, width, height)

    def convert_url(
        self,
        url: str,
        width: Optional[int] = None,
        height: Optional[int] = None
    ) -> str:
        """
        Convert image from URL to ASCII art

        Args:
            url: Image URL
            width: Output width in characters
            height: Output height in characters

        Returns:
            ASCII art string

        Raises:
            ImportError: If httpx is not installed
        """
        try:
            import httpx
        except ImportError:
            raise ImportError(
                "httpx is required for fetching images from URLs. "
                "Install with: pip install httpx"
            )

        # Fetch image
        with httpx.Client() as client:
            response = client.get(url)
            response.raise_for_status()
            source = BytesImageSource(response.content)

        return self.convert(source, width, height)

    # ========== Internal conversion methods ==========

    def _to_grayscale(self, image):
        """
        Convert image to grayscale

        Args:
            image: PIL Image

        Returns:
            Grayscale PIL Image
        """
        return image.convert("L")

    def _resize_image(
        self,
        image,
        width: Optional[int],
        height: Optional[int]
    ):
        """
        Resize image to target dimensions

        Args:
            image: PIL Image
            width: Target width in characters
            height: Target height in characters

        Returns:
            Resized PIL Image
        """
        from PIL import Image

        # Get original dimensions
        original_width, original_height = image.size

        # Default height (maintain aspect ratio)
        if width and not height:
            # Font characters are typically twice as tall as wide
            # So we adjust height to maintain aspect ratio
            font_aspect = 0.5  # height/width ratio for monospace font
            height = int(width * original_height * font_aspect / original_width)

        # Default width (maintain aspect ratio)
        elif height and not width:
            font_aspect = 0.5
            width = int(height * original_width / (original_height * font_aspect))

        # Use original size if both None
        elif not width and not height:
            return image

        # Resize using high-quality resampling
        resized = image.resize((width, height), Image.Resampling.LANCZOS)
        return resized

    def _image_to_ascii(self, image) -> str:
        """
        Convert grayscale image to ASCII art

        Args:
            image: Grayscale PIL Image

        Returns:
            ASCII art string
        """
        # Get character set
        charset = self._config.charset.value

        # Get pixel data
        pixels = list(image.getdata())

        # Map each pixel to a character
        ascii_rows = []
        row = ""

        for i, pixel in enumerate(pixels):
            # Map pixel value to character index
            char_index = int(pixel / 255 * (len(charset) - 1))

            # Invert if needed
            if self._config.invert:
                char_index = len(charset) - 1 - char_index

            char = charset[char_index]
            row += char

            # New line after reaching image width
            if (i + 1) % image.width == 0:
                if self._config.colored:
                    # Add color codes to each pixel (simplified approach)
                    # Note: This is a basic implementation
                    row = self._apply_color(row, pixels, i - image.width + 1, image.width)

                ascii_rows.append(row)
                row = ""

        return "\n".join(ascii_rows)

    def _apply_color(
        self,
        row: str,
        pixels: list,
        start_idx: int,
        width: int
    ) -> str:
        """
        Apply ANSI color codes to row (simplified)

        Args:
            row: ASCII row
            pixels: Pixel values
            start_idx: Starting pixel index
            width: Row width

        Returns:
            Colored row
        """
        # Basic color mapping (could be enhanced with 24-bit color)
        from .text_renderer import Color, TextRenderer

        renderer = TextRenderer()
        result = ""

        for i, char in enumerate(row):
            pixel_idx = start_idx + i
            if pixel_idx < len(pixels):
                pixel = pixels[pixel_idx]

                # Map grayscale to ANSI color
                if pixel < 64:
                    color = Color.BLACK
                elif pixel < 128:
                    color = Color.BRIGHT_BLACK
                elif pixel < 192:
                    color = Color.WHITE
                else:
                    color = Color.BRIGHT_WHITE

                result += renderer.apply_color(char, color)
            else:
                result += char

        return result

    # ========== Utility methods ==========

    def calculate_size(
        self,
        image_source: ImageSource,
        max_width: int,
        max_height: Optional[int] = None
    ) -> Tuple[int, int]:
        """
        Calculate optimal output size for image

        Args:
            image_source: Image source
            max_width: Maximum width in characters
            max_height: Maximum height in characters

        Returns:
            Tuple of (width, height) in characters
        """
        image = image_source.to_pil_image()
        original_width, original_height = image.size

        # Calculate width
        width = min(max_width, original_width // 2)

        # Calculate height (maintain aspect ratio)
        if max_height:
            height = min(max_height, original_height // 2)
        else:
            # Adjust for font aspect ratio
            font_aspect = 0.5
            height = int(width * original_height * font_aspect / original_width)

        return (width, height)


# ========== Convenience functions ==========

def image_to_ascii(
    image_path: str,
    charset: Charset = Charset.STANDARD,
    width: Optional[int] = None,
    invert: bool = False
) -> str:
    """
    Quick conversion of image file to ASCII art

    Args:
        image_path: Path to image file
        charset: Character set to use
        width: Output width in characters
        invert: Invert colors

    Returns:
        ASCII art string
    """
    config = AsciiArtConfig(charset=charset, width=width, invert=invert)
    converter = AsciiArtConverter(config)
    source = FileImageSource(image_path)
    return converter.convert(source)


def detect_image_format(image_data: bytes) -> Optional[str]:
    """
    Detect image format from bytes

    Args:
        image_data: Image data as bytes

    Returns:
        Format name (e.g., 'PNG', 'JPEG') or None
    """
    try:
        from PIL import Image
        return Image.open(BytesIO(image_data)).format
    except Exception:
        return None
