"""
JSON-RPC 2.0 Protocol Implementation
Full JSON-RPC 2.0 specification with request/response handling
"""

import json
import uuid
from typing import Any, Dict, List, Optional, Callable, Union
from dataclasses import dataclass, field

from src.protocol.messages import (
    BrowserError, ErrorCode, RequestMethod, ImageData, VideoData
)


@dataclass
class JSONRPCRequest:
    """JSON-RPC 2.0 Request"""
    jsonrpc: str = "2.0"
    method: str = ""
    params: Optional[Dict[str, Any]] = None
    id: Optional[Union[str, int]] = None

    def to_dict(self) -> Dict[str, Any]:
        result = {
            "jsonrpc": self.jsonrpc,
            "method": self.method,
        }
        if self.params:
            result["params"] = self.params
        if self.id is not None:
            result["id"] = self.id
        return result


@dataclass
class JSONRPCResponse:
    """JSON-RPC 2.0 Response"""
    jsonrpc: str = "2.0"
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None
    id: Optional[Union[str, int]] = None

    def to_dict(self) -> Dict[str, Any]:
        result = {"jsonrpc": self.jsonrpc, "id": self.id}
        if self.error:
            result["error"] = self.error
        else:
            result["result"] = self.result
        return result


@dataclass
class JSONRPCNotification:
    """JSON-RPC 2.0 Notification (no id)"""
    jsonrpc: str = "2.0"
    method: str = ""
    params: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        result = {
            "jsonrpc": self.jsonrpc,
            "method": self.method,
        }
        if self.params:
            result["params"] = self.params
        return result


class JSONRPCProtocol:
    """
    JSON-RPC 2.0 protocol handler
    Supports requests, responses, notifications, and batch operations
    """

    def __init__(self):
        """Initialize JSON-RPC protocol handler"""
        self._request_handlers: Dict[str, Callable] = {}
        self._request_id_counter: int = 1

    # ========== Request/Response Creation ==========

    def create_request(
        self,
        method: str,
        params: Optional[Dict[str, Any]] = None,
        id: Optional[Union[str, int]] = None
    ) -> Dict[str, Any]:
        """
        Create a JSON-RPC request

        Args:
            method: Method name to call
            params: Method parameters
            id: Request ID (auto-generated if None)

        Returns:
            Dictionary representing JSON-RPC request
        """
        if id is None:
            id = self._next_id()

        request = JSONRPCRequest(method=method, params=params, id=id)
        return request.to_dict()

    def create_response(
        self,
        id: Union[str, int],
        result: Any
    ) -> Dict[str, Any]:
        """
        Create a successful JSON-RPC response

        Args:
            id: Request ID
            result: Result data

        Returns:
            Dictionary representing JSON-RPC response
        """
        response = JSONRPCResponse(id=id, result=result)
        return response.to_dict()

    def create_error(
        self,
        id: Optional[Union[str, int]],
        code: int,
        message: str,
        data: Optional[Any] = None
    ) -> Dict[str, Any]:
        """
        Create an error JSON-RPC response

        Args:
            id: Request ID
            code: Error code
            message: Error message
            data: Additional error data

        Returns:
            Dictionary representing JSON-RPC error response
        """
        error = {
            "code": code,
            "message": message,
        }
        if data is not None:
            error["data"] = data

        response = JSONRPCResponse(id=id, error=error)
        return response.to_dict()

    def create_notification(
        self,
        method: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a JSON-RPC notification (no response expected)

        Args:
            method: Method name
            params: Notification parameters

        Returns:
            Dictionary representing JSON-RPC notification
        """
        notification = JSONRPCNotification(method=method, params=params)
        return notification.to_dict()

    def create_batch(
        self,
        items: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Create a batch request/response

        Args:
            items: List of request/notification dictionaries

        Returns:
            List of JSON-RPC messages
        """
        return items

    # ========== Message Parsing ==========

    def parse_message(
        self,
        message_str: str
    ) -> Union[Dict[str, Any], List[Dict[str, Any]], None]:
        """
        Parse JSON-RPC message from string

        Args:
            message_str: JSON string

        Returns:
            Parsed message dict or list, or None on error
        """
        try:
            data = json.loads(message_str)

            # Check if it's a batch request
            if isinstance(data, list):
                if len(data) == 0:
                    return None  # Invalid batch
                return data

            # Single request/notification
            if not isinstance(data, dict):
                return None

            # Validate JSON-RPC version
            if data.get("jsonrpc") != "2.0":
                return None

            return data

        except json.JSONDecodeError:
            return None

    def is_request(self, message: Dict[str, Any]) -> bool:
        """Check if message is a request (has id)"""
        return "method" in message and "id" in message

    def is_notification(self, message: Dict[str, Any]) -> bool:
        """Check if message is a notification (no id)"""
        return "method" in message and "id" not in message

    def is_response(self, message: Dict[str, Any]) -> bool:
        """Check if message is a response (has result or error, has id)"""
        return "id" in message and ("result" in message or "error" in message)

    # ========== Request Handling ==========

    def register_handler(
        self,
        method: str,
        handler: Callable
    ):
        """
        Register a method handler

        Args:
            method: Method name
            handler: Handler callable (params) -> result
        """
        self._request_handlers[method] = handler

    async def handle_request(
        self,
        request: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Handle a JSON-RPC request

        Args:
            request: Request dictionary

        Returns:
            Response dictionary
        """
        # Validate request
        if not self.is_request(request):
            return self.create_error(
                None,
                ErrorCode.INVALID_REQUEST.value,
                "Invalid request"
            )

        method = request.get("method")
        params = request.get("params") or {}
        request_id = request.get("id")

        # Check if method is registered
        if method not in self._request_handlers:
            return self.create_error(
                request_id,
                ErrorCode.METHOD_NOT_FOUND.value,
                f"Method not found: {method}"
            )

        # Call handler
        try:
            handler = self._request_handlers[method]

            # Call handler (could be sync or async)
            if hasattr(handler, "__call__"):
                import asyncio
                if asyncio.iscoroutinefunction(handler):
                    result = await handler(params)
                else:
                    result = handler(params)

                return self.create_response(request_id, result)

            else:
                return self.create_error(
                    request_id,
                    ErrorCode.INTERNAL_ERROR.value,
                    "Handler is not callable"
                )

        except BrowserError as e:
            # Handle custom browser errors
            return self.create_error(
                request_id,
                e.code.value,
                e.message,
                e.data
            )

        except Exception as e:
            # Handle unexpected errors
            return self.create_error(
                request_id,
                ErrorCode.INTERNAL_ERROR.value,
                str(e)
            )

    async def handle_batch(
        self,
        batch: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Handle a batch of requests

        Args:
            batch: List of request dictionaries

        Returns:
            List of response dictionaries
        """
        responses = []

        for request in batch:
            if self.is_notification(request):
                # Notifications don't get responses
                if request.get("method") in self._request_handlers:
                    try:
                        params = request.get("params") or {}
                        handler = self._request_handlers[request["method"]]
                        if hasattr(handler, "__call__"):
                            import asyncio
                            if asyncio.iscoroutinefunction(handler):
                                await handler(params)
                            else:
                                handler(params)
                    except Exception:
                        # Ignore notification errors
                        pass
            else:
                response = await self.handle_request(request)
                responses.append(response)

        return responses

    # ========== Serialization ==========

    def serialize(
        self,
        message: Union[Dict[str, Any], List[Dict[str, Any]]]
    ) -> str:
        """
        Serialize message to JSON string

        Args:
            message: Message or list of messages

        Returns:
            JSON string
        """
        return json.dumps(message, ensure_ascii=False)

    # ========== Utility ==========

    def _next_id(self) -> int:
        """Generate next request ID"""
        id = self._request_id_counter
        self._request_id_counter += 1
        return id

    def generate_uuid(self) -> str:
        """Generate a UUID for request ID"""
        return str(uuid.uuid4())


# ========== Convenience Functions ==========

def create_error_response(
    error: BrowserError,
    request_id: Optional[Union[str, int]] = None
) -> Dict[str, Any]:
    """
    Create error response from BrowserError

    Args:
        error: BrowserError exception
        request_id: Request ID

    Returns:
        Error response dictionary
    """
    protocol = JSONRPCProtocol()
    return protocol.create_error(
        request_id,
        error.code.value,
        error.message,
        error.data
    )


def create_notification_message(
    method: str,
    params: Optional[Dict[str, Any]] = None
) -> str:
    """
    Create notification message string

    Args:
        method: Method name
        params: Notification parameters

    Returns:
        JSON string notification
    """
    protocol = JSONRPCProtocol()
    notification = protocol.create_notification(method, params)
    return protocol.serialize(notification)


def validate_jsonrpc_message(
    message: Dict[str, Any]
) -> bool:
    """
    Validate JSON-RPC message structure

    Args:
        message: Message dictionary

    Returns:
        True if valid, False otherwise
    """
    protocol = JSONRPCProtocol()
    return (
        message.get("jsonrpc") == "2.0" and
        (protocol.is_request(message) or
         protocol.is_notification(message) or
         protocol.is_response(message))
    )
