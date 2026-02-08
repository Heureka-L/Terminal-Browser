"""
Protocol Integration Tests for Terminal Browser

Tests JSON-RPC 2.0 protocol implementation
"""
import json
import pytest
from src.protocol.jsonrpc import (
    JSONRPCProtocol,
    JSONRPCRequest,
    JSONRPCResponse,
    create_error_response,
    create_notification_message,
    validate_jsonrpc_message
)
from src.protocol.messages import BrowserError, ErrorCode


class TestJSONRPCProtocolCreation:
    """Test JSON-RPC request/response creation"""

    @pytest.fixture
    def protocol(self):
        """Create a protocol instance"""
        return JSONRPCProtocol()

    def test_create_request(self, protocol):
        """Test creating JSON-RPC requests"""
        request = protocol.create_request(
            method="navigate",
            params={"url": "https://example.com"},
            id=1
        )

        assert request["jsonrpc"] == "2.0"
        assert request["method"] == "navigate"
        assert request["params"]["url"] == "https://example.com"
        assert request["id"] == 1

    def test_create_request_auto_id(self, protocol):
        """Test automatic ID generation"""
        request1 = protocol.create_request("navigate")
        request2 = protocol.create_request("getText")

        assert request1["id"] != request2["id"]
        assert isinstance(request1["id"], int)

    def test_create_response(self, protocol):
        """Test creating success responses"""
        response = protocol.create_response(
            id=1,
            result={"status": "success", "data": "test"}
        )

        assert response["jsonrpc"] == "2.0"
        assert response["result"]["status"] == "success"
        assert response["id"] == 1
        assert "error" not in response

    def test_create_error(self, protocol):
        """Test creating error responses"""
        response = protocol.create_error(
            id=1,
            code=ErrorCode.METHOD_NOT_FOUND.value,
            message="Method not found"
        )

        assert response["jsonrpc"] == "2.0"
        assert response["error"]["code"] == -32601
        assert "result" not in response

    def test_create_notification(self, protocol):
        """Test creating notifications"""
        notification = protocol.create_notification(
            method="navigate",
            params={"url": "https://example.com"}
        )

        assert notification["jsonrpc"] == "2.0"
        assert notification["method"] == "navigate"
        assert "id" not in notification

    def test_create_batch(self, protocol):
        """Test creating batch requests"""
        items = [
            {"method": "navigate", "params": {"url": "https://example.com"}},
            {"method": "getText"}
        ]

        batch = protocol.create_batch(items)
        assert batch == items


class TestJSONRPCMessageDetection:
    """Test message type detection"""

    @pytest.fixture
    def protocol(self):
        """Create a protocol instance"""
        return JSONRPCProtocol()

    def test_is_request(self, protocol):
        """Test request detection"""
        request = protocol.create_request("navigate", id=1)
        notification = protocol.create_notification("navigate")

        assert protocol.is_request(request)
        assert not protocol.is_request(notification)

    def test_is_notification(self, protocol):
        """Test notification detection"""
        request = protocol.create_request("navigate", id=1)
        notification = protocol.create_notification("navigate")

        assert protocol.is_notification(notification)
        assert not protocol.is_notification(request)

    def test_is_response(self, protocol):
        """Test response detection"""
        response = protocol.create_response(id=1, result={"status": "success"})
        error = protocol.create_error(id=1, code=-32601, message="Error")
        request = protocol.create_request("navigate", id=1)

        assert protocol.is_response(response)
        assert protocol.is_response(error)
        assert not protocol.is_response(request)


class TestJSONRPCMessageParsing:
    """Test message parsing"""

    @pytest.fixture
    def protocol(self):
        """Create a protocol instance"""
        return JSONRPCProtocol()

    def test_parse_message_valid_request(self, protocol):
        """Test parsing valid request"""
        json_str = '{"jsonrpc":"2.0","method":"navigate","params":{"url":"https://example.com"},"id":1}'
        message = protocol.parse_message(json_str)

        assert message["method"] == "navigate"
        assert message["params"]["url"] == "https://example.com"

    def test_parse_message_valid_response(self, protocol):
        """Test parsing valid response"""
        json_str = '{"jsonrpc":"2.0","result":{"status":"success"},"id":1}'
        message = protocol.parse_message(json_str)

        assert message["result"]["status"] == "success"

    def test_parse_message_batch(self, protocol):
        """Test parsing batch request"""
        json_str = '[{"jsonrpc":"2.0","method":"navigate","id":1},{"jsonrpc":"2.0","method":"getText","id":2}]'
        message = protocol.parse_message(json_str)

        assert isinstance(message, list)
        assert len(message) == 2

    def test_parse_message_invalid_json(self, protocol):
        """Test parsing invalid JSON"""
        result = protocol.parse_message("not valid json")
        assert result is None

    def test_parse_message_empty_batch(self, protocol):
        """Test parsing empty batch"""
        result = protocol.parse_message("[]")
        assert result is None

    def test_parse_message_invalid_jsonrpc_version(self, protocol):
        """Test parsing message without proper jsonrpc version"""
        json_str = '{"jsonrpc":"1.0","method":"navigate","id":1}'
        result = protocol.parse_message(json_str)
        assert result is None


class TestJSONRPCRequestHandling:
    """Test request handling with registered handlers"""

    @pytest.fixture
    def protocol(self):
        """Create a protocol instance with handlers"""
        protocol = JSONRPCProtocol()

        # Register test handlers
        protocol.register_handler("test.add", lambda params: params.get("a", 0) + params.get("b", 0))
        protocol.register_handler("test.echo", lambda params: params.get("message", ""))

        return protocol

    @pytest.mark.asyncio
    async def test_handle_request_success(self, protocol):
        """Test successful request handling"""
        request = protocol.create_request("test.add", {"a": 2, "b": 3}, id=1)
        response = await protocol.handle_request(request)

        assert response["result"] == 5
        assert response["id"] == 1

    @pytest.mark.asyncio
    async def test_handle_request_method_not_found(self, protocol):
        """Test handling of non-existent method"""
        request = protocol.create_request("nonexistent.method", {}, id=1)
        response = await protocol.handle_request(request)

        assert "error" in response
        assert response["error"]["code"] == ErrorCode.METHOD_NOT_FOUND.value

    @pytest.mark.asyncio
    async def test_handle_request_invalid_format(self, protocol):
        """Test handling of invalid request format"""
        request = protocol.create_notification("navigate")  # No id, so it's a notification
        response = await protocol.handle_request(request)

        assert "error" in response
        assert response["error"]["code"] == ErrorCode.INVALID_REQUEST.value

    @pytest.mark.asyncio
    async def test_handle_batch_requests(self, protocol):
        """Test handling batch requests"""
        batch = [
            protocol.create_request("test.add", {"a": 1, "b": 2}, id=1),
            protocol.create_request("test.echo", {"message": "hello"}, id=2),
            protocol.create_notification("test.add", {"a": 3, "b": 4})  # No response expected
        ]

        responses = await protocol.handle_batch(batch)

        # Should have 2 responses (notifications don't get responses)
        assert len(responses) == 2
        assert responses[0]["result"] == 3
        assert responses[1]["result"] == "hello"


class TestJSONRPCSerialization:
    """Test serialization methods"""

    @pytest.fixture
    def protocol(self):
        """Create a protocol instance"""
        return JSONRPCProtocol()

    def test_serialize_message(self, protocol):
        """Test message serialization"""
        message = protocol.create_request("navigate", {"url": "https://example.com"}, 1)
        json_str = protocol.serialize(message)

        assert "navigate" in json_str
        assert "https://example.com" in json_str

        # Should be valid JSON
        parsed = json.loads(json_str)
        assert parsed["method"] == "navigate"

    def test_serialize_batch(self, protocol):
        """Test batch serialization"""
        batch = [
            protocol.create_request("navigate", id=1),
            protocol.create_request("getText", id=2)
        ]
        json_str = protocol.serialize(batch)

        # Should be valid JSON array
        parsed = json.loads(json_str)
        assert len(parsed) == 2


class TestJSONRPCRequestDataclass:
    """Test JSONRPCRequest dataclass"""

    def test_request_dataclass_creation(self):
        """Test creating request using dataclass"""
        request = JSONRPCRequest(
            jsonrpc="2.0",
            method="navigate",
            params={"url": "https://example.com"},
            id=1
        )

        assert request.jsonrpc == "2.0"
        assert request.method == "navigate"
        assert request.params["url"] == "https://example.com"
        assert request.id == 1

    def test_request_to_dict(self):
        """Test converting request to dict"""
        request = JSONRPCRequest(
            method="navigate",
            params={"url": "https://example.com"},
            id=1
        )

        result = request.to_dict()
        assert result["jsonrpc"] == "2.0"
        assert result["method"] == "navigate"
        assert result["id"] == 1

    def test_request_without_params(self):
        """Test request without parameters"""
        request = JSONRPCRequest(method="getState", id=1)
        result = request.to_dict()

        assert "params" not in result

    def test_request_without_id(self):
        """Test request without id (notification)"""
        request = JSONRPCRequest(
            method="navigate",
            params={"url": "https://example.com"}
        )
        result = request.to_dict()

        assert "id" not in result


class TestJSONRPCResponseDataclass:
    """Test JSONRPCResponse dataclass"""

    def test_response_dataclass_creation(self):
        """Test creating response using dataclass"""
        response = JSONRPCResponse(
            jsonrpc="2.0",
            result={"status": "success"},
            id=1
        )

        assert response.jsonrpc == "2.0"
        assert response.result["status"] == "success"
        assert response.id == 1

    def test_response_to_dict(self):
        """Test converting response to dict"""
        response = JSONRPCResponse(
            result={"status": "success"},
            id=1
        )

        result = response.to_dict()
        assert result["jsonrpc"] == "2.0"
        assert result["result"]["status"] == "success"

    def test_error_response_to_dict(self):
        """Test error response to dict"""
        response = JSONRPCResponse(
            error={"code": -32601, "message": "Method not found"},
            id=1
        )

        result = response.to_dict()
        assert "error" in result
        assert "result" not in result


class TestBrowserErrors:
    """Test BrowserError integration"""

    def test_browser_error_creation(self):
        """Test BrowserError exception creation"""
        error = BrowserError("Navigation failed", ErrorCode.NAVIGATION_ERROR)

        assert error.code == ErrorCode.NAVIGATION_ERROR
        assert str(error) == "Navigation failed"
        assert error.data == {}

    def test_browser_error_with_data(self):
        """Test BrowserError with additional data"""
        error = BrowserError(
            "Navigation failed",
            ErrorCode.NAVIGATION_ERROR,
            {"url": "https://example.com"}
        )

        assert error.data["url"] == "https://example.com"


class TestConvenienceFunctions:
    """Test convenience functions"""

    def test_create_error_response(self):
        """Test create_error_response function"""
        error = BrowserError("Test error", ErrorCode.INTERNAL_ERROR, {"key": "value"})
        response = create_error_response(error, 1)

        assert response["error"]["code"] == ErrorCode.INTERNAL_ERROR.value
        assert response["error"]["message"] == "Test error"
        assert response["error"]["data"]["key"] == "value"
        assert response["id"] == 1

    def test_create_notification_message(self):
        """Test create_notification_message function"""
        message_str = create_notification_message(
            "navigate",
            {"url": "https://example.com"}
        )

        message = json.loads(message_str)
        assert message["jsonrpc"] == "2.0"
        assert message["method"] == "navigate"
        assert "id" not in message

    def test_validate_jsonrpc_message_request(self):
        """Test validating a valid request message"""
        message = {
            "jsonrpc": "2.0",
            "method": "navigate",
            "params": {"url": "https://example.com"},
            "id": 1
        }

        assert validate_jsonrpc_message(message) is True

    def test_validate_jsonrpc_message_notification(self):
        """Test validating a valid notification message"""
        message = {
            "jsonrpc": "2.0",
            "method": "navigate",
            "params": {"url": "https://example.com"}
        }

        assert validate_jsonrpc_message(message) is True

    def test_validate_jsonrpc_message_response(self):
        """Test validating a valid response message"""
        message = {
            "jsonrpc": "2.0",
            "result": {"status": "success"},
            "id": 1
        }

        assert validate_jsonrpc_message(message) is True

    def test_validate_jsonrpc_message_invalid(self):
        """Test validating invalid messages"""
        invalid_messages = [
            {},  # Empty
            {"method": "navigate"},  # Missing jsonrpc
            {"jsonrpc": "2.0"},  # Missing everything else
            {"jsonrpc": "1.0", "method": "navigate"}  # Wrong version
        ]

        for message in invalid_messages:
            assert validate_jsonrpc_message(message) is False


class TestJSONRPCProtocolEdgeCases:
    """Test edge cases"""

    @pytest.fixture
    def protocol(self):
        """Create a protocol instance"""
        return JSONRPCProtocol()

    def test_special_characters_in_params(self, protocol):
        """Test handling of special characters in params"""
        special_data = {
            "text": "Hello 世界 🌍",
            "unicode": "\u4e2d\u6587",
            "escaped": "Line1\nLine2\tTab"
        }

        request = protocol.create_request("navigate", special_data, id=1)

        # Should preserve special characters
        assert request["params"]["text"] == "Hello 世界 🌍"
        assert request["params"]["unicode"] == "中文"

    def test_large_payload_serialization(self, protocol):
        """Test large payload serialization"""
        large_data = {"data": "x" * 10000}
        request = protocol.create_request("navigate", large_data, id=1)

        json_str = protocol.serialize(request)
        assert len(json_str) > 10000

        # Should deserialize correctly
        parsed = json.loads(json_str)
        assert parsed["params"]["data"] == "x" * 10000

    def test_nested_data_structure(self, protocol):
        """Test nested data structure in params"""
        nested_data = {
            "level1": {
                "level2": {
                    "level3": {
                        "value": [1, 2, 3],
                        "text": "nested"
                    }
                }
            }
        }

        request = protocol.create_request("test.nested", nested_data, id=1)
        json_str = protocol.serialize(request)
        parsed = json.loads(json_str)

        assert parsed["params"]["level1"]["level2"]["level3"]["value"] == [1, 2, 3]

    def test_boolean_and_null_values(self, protocol):
        """Test boolean and null values"""
        data = {
            "flag": True,
            "nothing": None,
            "empty_string": ""
        }

        request = protocol.create_request("test.types", data, id=1)

        assert request["params"]["flag"] is True
        assert request["params"]["nothing"] is None
        assert request["params"]["empty_string"] == ""

    def test_array_params(self, protocol):
        """Test array parameters"""
        array_data = {
            "items": [1, 2, 3, 4, 5],
            "names": ["Alice", "Bob", "Charlie"]
        }

        request = protocol.create_request("test.array", array_data, id=1)

        assert isinstance(request["params"]["items"], list)
        assert len(request["params"]["items"]) == 5
        assert request["params"]["names"][0] == "Alice"
