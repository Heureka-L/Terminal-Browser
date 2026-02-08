"""
Protocol Message Definitions
Standardized message format for browser communication
"""

from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass, field, asdict
from enum import Enum


class StorageType(str, Enum):
    """Storage types for media data"""
    EMBEDDED = "embedded"  # Base64 embedded data
    FILE = "file"          # Temporary file path
    URL = "url"            # URL reference only


class RequestMethod(str, Enum):
    """Available RPC methods"""
    # Browser navigation
    NAVIGATE = "browser.navigate"
    BACK = "browser.back"
    FORWARD = "browser.forward"
    RELOAD = "browser.reload"

    # Page interaction
    CLICK = "browser.click"
    SUBMIT = "browser.submit"
    SCROLL = "browser.scroll"
    INPUT = "browser.input"

    # Data extraction
    EXTRACT = "browser.extract"
    SCREENSHOT = "browser.screenshot"
    GET_HTML = "browser.getHtml"
    GET_TEXT = "browser.getText"
    GET_LINKS = "browser.getLinks"
    GET_FORMS = "browser.getForms"

    # Element operations
    ELEMENT_IMAGE = "element.image"
    ELEMENT_VIDEO = "element.video"

    # Configuration
    SET_VIEWPORT = "browser.setViewport"
    SET_COOKIES = "browser.setCookies"
    GET_COOKIES = "browser.getCookies"

    # Utility
    HISTORY = "browser.history"
    CLOSE = "browser.close"


@dataclass
class ImageData:
    """Image metadata and content"""
    storage: StorageType
    embedded: Optional[str] = None  # Base64 data
    path: Optional[str] = None      # File path
    url: Optional[str] = None       # Original URL
    filename: Optional[str] = None
    mime_type: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None
    size: Optional[int] = None
    alt: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class VideoData:
    """Video metadata and content"""
    storage: StorageType
    path: Optional[str] = None      # File path
    url: Optional[str] = None       # Original URL
    poster: Optional[str] = None    # Poster image (path or embedded)
    duration: Optional[int] = None  # Seconds
    mime_type: Optional[str] = None
    size: Optional[int] = None
    width: Optional[int] = None
    height: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class NavigateRequest:
    """Navigate to a URL"""
    url: str
    options: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {"url": self.url, "options": self.options}


@dataclass
class ClickRequest:
    """Click on an element"""
    selector: Optional[str] = None
    xpath: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            k: v for k, v in asdict(self).items()
            if v is not None
        }


@dataclass
class SubmitRequest:
    """Submit a form"""
    form_selector: str
    data: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "formSelector": self.form_selector,
            "data": self.data
        }


@dataclass
class ExtractRequest:
    """Extract data from page"""
    selector: Optional[str] = None
    xpath: Optional[str] = None
    format: str = "text"

    def to_dict(self) -> Dict[str, Any]:
        return {
            k: v for k, v in asdict(self).items()
            if v is not None
        }


@dataclass
class ScreenshotRequest:
    """Take a screenshot"""
    format: str = "ascii"
    cols: int = 120
    lines: int = 50
    path: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            k: v for k, v in asdict(self).items()
            if v is not None
        }


# ========== Notification Messages ==========

def page_loaded_event(url: str, title: str, status_code: int) -> Dict[str, Any]:
    """Page loaded notification"""
    from datetime import datetime
    return {
        "url": url,
        "title": title,
        "statusCode": status_code,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }


def page_content_event(url: str, content: Dict[str, Any]) -> Dict[str, Any]:
    """Page content extracted notification"""
    return {
        "url": url,
        "content": content
    }


def element_image_event(element: Dict[str, Any], image_data: ImageData) -> Dict[str, Any]:
    """Element image data notification"""
    return {
        "element": element,
        "data": image_data.to_dict()
    }


def element_video_event(element: Dict[str, Any], video_data: VideoData) -> Dict[str, Any]:
    """Element video data notification"""
    return {
        "element": element,
        "data": video_data.to_dict()
    }


# ========== Error Codes ==========

class ErrorCode(int, Enum):
    """Standard JSON-RPC error codes"""
    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603

    # Custom browser errors
    NAVIGATION_ERROR = -32000
    NETWORK_ERROR = -32001
    PARSE_ERROR_CUSTOM = -32002
    ELEMENT_NOT_FOUND = -32003
    TIMEOUT_ERROR = -32004


class BrowserError(Exception):
    """Base exception for browser errors"""

    def __init__(
        self,
        message: str,
        code: ErrorCode = ErrorCode.INTERNAL_ERROR,
        data: Optional[Dict[str, Any]] = None
    ):
        self.code = code
        self.message = message
        self.data = data or {}
        super().__init__(message)


class NavigationError(BrowserError):
    """Navigation failed"""
    def __init__(self, message: str, url: Optional[str] = None):
        data = {"url": url} if url else {}
        super().__init__(message, ErrorCode.NAVIGATION_ERROR, data)


class NetworkError(BrowserError):
    """Network operation failed"""
    def __init__(self, message: str, status_code: Optional[int] = None):
        data = {"statusCode": status_code} if status_code else {}
        super().__init__(message, ErrorCode.NETWORK_ERROR, data)


class ParseError(BrowserError):
    """HTML parsing failed"""
    def __init__(self, message: str):
        super().__init__(message, ErrorCode.PARSE_ERROR_CUSTOM)


class ElementNotFoundError(BrowserError):
    """Element not found"""
    def __init__(self, selector: str):
        data = {"selector": selector}
        super().__init__(f"Element not found: {selector}", ErrorCode.ELEMENT_NOT_FOUND, data)


class TimeoutError(BrowserError):
    """Operation timed out"""
    def __init__(self, message: str = "Operation timed out"):
        super().__init__(message, ErrorCode.TIMEOUT_ERROR)
