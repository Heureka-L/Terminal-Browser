"""
Browser Engine Module
"""

from .client import HTTPClient, RequestOptions, BrowserHistoryEntry, request
from .parser import HTMLParser, parse_html
from .engine import BrowserEngine, BrowserState

__all__ = [
    'HTTPClient',
    'RequestOptions',
    'BrowserHistoryEntry',
    'request',
    'HTMLParser',
    'parse_html',
    'BrowserEngine',
    'BrowserState',
]
