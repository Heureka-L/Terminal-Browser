"""
Unit Tests for JSON-RPC Protocol
"""

import pytest
import json
from src.protocol.jsonrpc import (
    JSONRPCProtocol,
    create_error_response,
    create_notification_message,
    validate_jsonrpc_message
)
from src.protocol.messages import (
    BrowserError, ErrorCode, ImageData, StorageType, NavigationError
)


class TestJSONRPCProtocol:
    """Test JSON-RPC protocol implementation"""

    @pytest.fixture
    def protocol(self):
        return JSONRPCProtocol()

    def test_create_request(self, protocol):
        """Test creating a request"""
        request = protocol.create_request(
            method="test.method",
            params={"key": "value"},
            id=1
        )

        assert request["jsonrpc"] == "2.0"
        assert request["method"] == "test.method"
        assert request["params"]["key"] == "value"
        assert request["id"] == 1

    def test_create_request_auto_id(self, protocol):
        """Test creating a request with auto-generated ID"""
        request1 = protocol.create_request("test.method")
        request2 = protocol.create_request("test.method")

        assert request1["id"] != request2["id"]
        assert request1["id"] == 1
        assert request2["id"] == 2

    def test_create_response(self, protocol):
        """Test creating a response"""
        response = protocol.create_response(
            id=1,
            result={"success": True}
        )

        assert response["jsonrpc"] == "2.0"
        assert response["result"]["success"] == True
        assert response["id"] == 1
        assert "error" not in response

    def test_create_error(self, protocol):
        """Test creating an error response"""
        error = protocol.create_error(
            id=1,
            code=-32602,
            message="Invalid params",
            data={"param": "url"}
        )

        assert error["jsonrpc"] == "2.0"
        assert error["error"]["code"] == -32602
        assert error["error"]["message"] == "Invalid params"
        assert error["error"]["data"]["param"] == "url"
        assert error["id"] == 1

    def test_create_notification(self, protocol):
        """Test creating a notification"""
        notification = protocol.create_notification(
            method="event.update",
            params={"status": "loaded"}
        )

        assert notification["jsonrpc"] == "2.0"
        assert notification["method"] == "event.update"
        assert notification["params"]["status"] == "loaded"
        assert "id" not in notification

    def test_create_batch(self, protocol):
        """Test creating a batch request"""
        batch = protocol.create_batch([
            protocol.create_request("method1", id=1),
            protocol.create_request("method2", id=2),
            protocol.create_notification("event.update"),
        ])

        assert len(batch) == 3
        assert "id" in batch[0]
        assert "id" in batch[1]
        assert "id" not in batch[2]

    def test_parse_message_request(self, protocol):
        """Test parsing a request message"""
        msg_str = json.dumps({
            "jsonrpc": "2.0",
            "method": "test.method",
            "params": {"key": "value"},
            "id": 1
        })

        message = protocol.parse_message(msg_str)

        assert message["method"] == "test.method"
        assert protocol.is_request(message)

    def test_parse_message_notification(self, protocol):
        """Test parsing a notification message"""
        msg_str = json.dumps({
            "jsonrpc": "2.0",
            "method": "event.update",
            "params": {"status": "loaded"}
        })

        message = protocol.parse_message(msg_str)

        assert message["method"] == "event.update"
        assert protocol.is_notification(message)

    def test_parse_message_response(self, protocol):
        """Test parsing a response message"""
        msg_str = json.dumps({
            "jsonrpc": "2.0",
            "result": {"success": True},
            "id": 1
        })

        message = protocol.parse_message(msg_str)

        assert message["result"]["success"] == True
        assert protocol.is_response(message)

    def test_parse_batch(self, protocol):
        """Test parsing a batch of messages"""
        msg_str = json.dumps([
            {"jsonrpc": "2.0", "method": "method1", "id": 1},
            {"jsonrpc": "2.0", "method": "method2", "id": 2},
        ])

        messages = protocol.parse_message(msg_str)

        assert isinstance(messages, list)
        assert len(messages) == 2

    def test_parse_invalid_json(self, protocol):
        """Test parsing invalid JSON"""
        message = protocol.parse_message("invalid json")
        assert message is None

    def test_serialize_message(self, protocol):
        """Test serializing a message"""
        request = protocol.create_request("test.method", id=1)
        msg_str = protocol.serialize(request)

        parsed = json.loads(msg_str)
        assert parsed["method"] == "test.method"

    def test_register_handler(self, protocol):
        """Test registering a method handler"""
        def handler(params):
            return {"result": "ok"}

        protocol.register_handler("test.method", handler)
        assert "test.method" in protocol._request_handlers

    @pytest.mark.asyncio
    async def test_handle_request_success(self, protocol):
        """Test handling a request successfully"""
        def handler(params):
            return {"data": params.get("value")}

        protocol.register_handler("test.method", handler)

        request = protocol.create_request("test.method", params={"value": "test"}, id=1)
        response = await protocol.handle_request(request)

        assert response["result"]["data"] == "test"
        assert "error" not in response

    @pytest.mark.asyncio
    async def test_handle_request_method_not_found(self, protocol):
        """Test handling request to non-existent method"""
        request = protocol.create_request("unknown.method", id=1)
        response = await protocol.handle_request(request)

        assert "error" in response
        assert response["error"]["code"] == -32601

    @pytest.mark.asyncio
    async def test_handle_request_invalid(self, protocol):
        """Test handling invalid request"""
        invalid_request = {"jsonrpc": "2.0"}  # Missing method and id
        response = await protocol.handle_request(invalid_request)

        assert "error" in response
        assert response["error"]["code"] == -32600

    @pytest.mark.asyncio
    async def test_handle_batch(self, protocol):
        """Test handling batch requests"""
        def handler1(params):
            return {"method": "1"}

        def handler2(params):
            return {"method": "2"}

        protocol.register_handler("method1", handler1)
        protocol.register_handler("method2", handler2)

        batch = [
            protocol.create_request("method1", id=1),
            protocol.create_request("method2", id=2),
            protocol.create_notification("event.update"),
        ]

        responses = await protocol.handle_batch(batch)

        assert len(responses) == 2  # Notifications don't get responses
        assert responses[0]["result"]["method"] == "1"
        assert responses[1]["result"]["method"] == "2"

    def test_validate_jsonrpc_message_valid(self):
        """Test validating a valid message"""
        message = {
            "jsonrpc": "2.0",
            "method": "test.method",
            "id": 1
        }
        assert validate_jsonrpc_message(message) is True

    def test_validate_jsonrpc_message_invalid(self):
        """Test validating an invalid message"""
        message = {
            "method": "test.method",
            "id": 1
        }  # Missing jsonrpc version
        assert validate_jsonrpc_message(message) is False

    def test_create_error_response_from_exception(self):
        """Test creating error response from BrowserError"""
        error = NavigationError("Failed to navigate", "https://example.com")
        response = create_error_response(error, request_id=1)

        assert "error" in response
        assert response["error"]["code"] == -32000
        assert response["error"]["data"]["url"] == "https://example.com"

    def test_create_notification_message_wrapper(self):
        """Test convenience function for notification"""
        msg_str = create_notification_message(
            "event.update",
            {"status": "loaded"}
        )

        parsed = json.loads(msg_str)
        assert parsed["method"] == "event.update"
        assert parsed["params"]["status"] == "loaded"
        assert "id" not in parsed


class TestImageData:
    """Test ImageData dataclass"""

    def test_to_dict_all_fields(self):
        """Test converting ImageData to dict with all fields"""
        data = ImageData(
            storage=StorageType.EMBEDDED,
            embedded="data:image/png;base64,iVBORw0KG...",
            filename="test.png",
            mime_type="image/png",
            width=800,
            height=600,
            size=45000,
            alt="Test image"
        )

        result = data.to_dict()

        assert result["storage"] == "embedded"
        assert result["embedded"] == "data:image/png;base64,iVBORw0KG..."
        assert result["filename"] == "test.png"
        assert result["width"] == 800

    def test_to_dict_none_values_filtered(self):
        """Test that None values are filtered from dict"""
        data = ImageData(
            storage=StorageType.URL,
            url="https://example.com/img.jpg"
        )

        result = data.to_dict()

        assert "storage" in result
        assert "url" in result
        assert "embedded" not in result
        assert "width" not in result
