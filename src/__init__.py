"""
Terminal Web Browser
A pure terminal-based web browser with JSON-RPC protocol support
"""

__version__ = "0.1.0"
__author__ = "Terminal Browser Team"

from .browser import HTMLParser, HTTPClient

__all__ = [
    "__version__",
    "__author__",
    "HTMLParser",
    "HTTPClient",
]
