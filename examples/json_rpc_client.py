#!/usr/bin/env python3
"""
JSON-RPC Client Example for Terminal Browser

This example demonstrates how to use the JSON-RPC protocol
to control the Terminal Browser remotely.
"""
import json
import socket
from src.protocol.jsonrpc import JSONRPCRequest, JSONRPCResponse


# Default host and port
HOST = 'localhost'
PORT = 8080


class TerminalBrowserClient:
    """Simple JSON-RPC client for Terminal Browser"""

    def __init__(self, host=HOST, port=PORT):
        """Initialize the client"""
        self.host = host
        self.port = port
        self.id_counter = 1

    def _get_next_id(self):
        """Get the next request ID"""
        current_id = self.id_counter
        self.id_counter += 1
        return current_id

    def call_method(self, method, params=None):
        """Call a method via JSON-RPC

        Args:
            method (str): The method name to call
            params (dict): Parameters for the method

        Returns:
            dict: The response from the server
        """
        request = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params or {},
            "id": self._get_next_id()
        }

        request_str = json.dumps(request)
        print(f"Sending request: {method}")
        print(f"  Request: {request_str[:100]}...")

        try:
            # Create socket and connect
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect((self.host, self.port))
                s.sendall(request_str.encode('utf-8'))

                # Receive response
                response_data = b""
                while True:
                    chunk = s.recv(4096)
                    if not chunk:
                        break
                    response_data += chunk

                response_str = response_data.decode('utf-8')
                response = json.loads(response_str)

                print(f"  Received response")
                print(f"  Status: {response.get('result', {}).get('status', 'unknown')}")

                return response

        except ConnectionRefusedError:
            print("  ✗ Connection refused. Make sure the server is running.")
            return {"error": {"code": -32000, "message": "Connection refused"}}
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return {"error": {"code": -32001, "message": str(e)}}


def example_basic_navigation(client):
    """Example: Basic navigation workflow"""
    print("\n" + "=" * 60)
    print("Example 1: Basic Navigation")
    print("=" * 60)

    # Navigate to a page
    response = client.call_method("navigate", {"url": "https://example.com"})
    if "result" in response:
        print(f"  ✓ Current URL: {response['result']['currentUrl']}")

    # Get page text
    response = client.call_method("getText", {})
    if "result" in response:
        text = response["result"]["text"]
        print(f"  ✓ Page text (first 100 chars): {text[:100]}...")

    # Get page HTML
    response = client.call_method("getHtml", {})
    if "result" in response:
        html = response["result"]["html"]
        print(f"  ✓ HTML length: {len(html)} characters")

    # Extract links
    response = client.call_method("extract", {"mode": "links"})
    if "result" in response:
        links = response["result"]["data"]
        print(f"  ✓ Found {len(links)} link(s)")


def example_history_navigation(client):
    """Example: Back and forward navigation"""
    print("\n" + "=" * 60)
    print("Example 2: History Navigation")
    print("=" * 60)

    # Navigate to multiple pages
    urls = ["https://example.com", "https://httpbin.org", "https://httpbin.org/html"]
    for url in urls:
        response = client.call_method("navigate", {"url": url})
        if "result" in response:
            print(f"  ✓ Navigated to: {url}")

    # Go back
    response = client.call_method("back", {})
    if "result" in response:
        print(f"  ✓ Went back to: {response['result']['currentUrl']}")

    # Go forward
    response = client.call_method("forward", {})
    if "result" in response:
        print(f"  ✓ Went forward to: {response['result']['currentUrl']}")


def example_data_extraction(client):
    """Example: Various data extraction operations"""
    print("\n" + "=" * 60)
    print("Example 3: Data Extraction")
    print("=" * 60)

    # Navigate first
    client.call_method("navigate", {"url": "https://httpbin.org"})

    # Extract all
    response = client.call_method("extract", {"mode": "all"})
    if "result" in response:
        data = response["result"]["data"]
        print(f"  ✓ Extracted all data:")
        print(f"    - Links: {len(data.get('links', []))}")
        print(f"    - Images: {len(data.get('images', []))}")
        print(f"    - Forms: {len(data.get('forms', []))}")

    # Get links specifically
    response = client.call_method("getLinks", {})
    if "result" in response:
        links = response["result"]["links"]
        print(f"  ✓ Got {len(links)} link(s)")

    # Get images
    response = client.call_method("getImages", {})
    if "result" in response:
        images = response["result"]["images"]
        print(f"  ✓ Got {len(images)} image(s)")

    # Get forms
    response = client.call_method("getForms", {})
    if "result" in response:
        forms = response["result"]["forms"]
        print(f"  ✓ Got {len(forms)} form(s)")


def example_form_interaction(client):
    """Example: Form interaction"""
    print("\n" + "=" * 60)
    print("Example 4: Form Interaction")
    print("=" * 60)

    # Navigate to a form page
    client.call_method("navigate", {"url": "https://httpbin.org/forms/post"})

    # Get forms
    response = client.call_method("getForms", {})
    if "result" in response:
        forms = response["result"]["forms"]
        print(f"  ✓ Found {len(forms)} form(s)")

        if forms and forms[0].get("fields"):
            field = forms[0]["fields"][0]
            field_name = field.get("name", "")

            # Input a value
            response = client.call_method("input", {
                "selector": f"input[name='{field_name}']",
                "value": "Test Value"
            })
            if "result" in response:
                print(f"  ✓ Input value into field: {field_name}")

            # Submit the form
            response = client.call_method("submit_form", {"formIndex": 0})
            if "result" in response:
                print(f"  ✓ Form submitted")
        else:
            print(f"  ℹ No form fields found")


def example_search_and_scroll(client):
    """Example: Search and scroll operations"""
    print("\n" + "=" * 60)
    print("Example 5: Search and Scroll")
    print("=" * 60)

    # Navigate
    client.call_method("navigate", {"url": "https://httpbin.org/html"})

    # Search in page
    response = client.call_method("searchInPage", {"query": "Herman Melville"})
    if "result" in response:
        results = response["result"]["results"]
        print(f"  ✓ Found {len(results)} match(es)")

    # Scroll down
    response = client.call_method("scroll", {"direction": "down", "amount": 100})
    if "result" in response:
        print(f"  ✓ Scrolled down")

    # Scroll up
    response = client.call_method("scroll", {"direction": "up", "amount": 50})
    if "result" in response:
        print(f"  ✓ Scrolled up")


def example_state_management(client):
    """Example: State and cookie management"""
    print("\n" + "=" * 60)
    print("Example 6: State and Cookie Management")
    print("=" * 60)

    # Set viewport
    response = client.call_method("setViewport", {"width": 1024, "height": 768})
    if "result" in response:
        print(f"  ✓ Viewport set to 1024x768")

    # Set cookies
    response = client.call_method("setCookies", {
        "cookies": [
            {"name": "test_cookie", "value": "test_value", "domain": ".httpbin.org"}
        ]
    })
    if "result" in response:
        print(f"  ✓ Cookie set")

    # Navigate and get cookies
    client.call_method("navigate", {"url": "https://httpbin.org"})
    response = client.call_method("getCookies", {})
    if "result" in response:
        cookies = response["result"]["cookies"]
        print(f"  ✓ Got {len(cookies)} cookie(s)")

    # Get state
    response = client.call_method("getState", {})
    if "result" in response:
        state = response["result"]["state"]
        print(f"  ✓ Current state:")
        print(f"    - URL: {state['currentUrl']}")
        print(f"    - Viewport: {state['viewport']['width']}x{state['viewport']['height']}")

    # Get history
    response = client.call_method("getHistory", {})
    if "result" in response:
        history = response["result"]["history"]
        print(f"  ✓ History entries: {len(history)}")


def example_batch_requests():
    """Example: Sending batch JSON-RPC requests"""
    print("\n" + "=" * 60)
    print("Example 7: Batch Requests")
    print("=" * 60)

    batch = [
        {
            "jsonrpc": "2.0",
            "method": "navigate",
            "params": {"url": "https://example.com"},
            "id": 1
        },
        {
            "jsonrpc": "2.0",
            "method": "getText",
            "params": {},
            "id": 2
        },
        {
            "jsonrpc": "2.0",
            "method": "getLinks",
            "params": {},
            "id": 3
        }
    ]

    print("  Batch request包含了3个操作:")
    for i, req in enumerate(batch, 1):
        print(f"    [{i}] {req['method']}")

    print("  ℹ 批量请求需要服务器支持")
    print("  ℹ 此示例展示JSON-RPC批处理的概念")


def example_error_handling(client):
    """Example: Error handling"""
    print("\n" + "=" * 60)
    print("Example 8: Error Handling")
    print("=" * 60)

    # Try invalid method
    response = client.call_method("invalidMethod", {})
    if "error" in response:
        error = response["error"]
        print(f"  ✓ Invalid method error handled:")
        print(f"    Code: {error['code']}")
        print(f"    Message: {error['message']}")

    # Try missing required params
    response = client.call_method("navigate", {})  # Missing required 'url'
    if "error" in response:
        error = response["error"]
        print(f"  ✓ Missing params error handled:")
        print(f"    Code: {error['code']}")
        print(f"    Message: {error['message']}")


def main():
    """Run all examples"""
    print("\n" + "*" * 60)
    print("Terminal Browser - JSON-RPC Client Examples")
    print("*" * 60)
    print()
    print("Note: These examples require a JSON-RPC server to be running")
    print(f"      on {HOST}:{PORT}")
    print()

    # Create client
    client = TerminalBrowserClient()

    # Try to connect
    print("Attempting to connect to server...")
    try:
        test_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        test_socket.settimeout(1)
        test_socket.connect((HOST, PORT))
        test_socket.close()
        print("✓ Server is running!")
    except Exception as e:
        print(f"✗ Cannot connect to server: {e}")
        print("\nRunning examples in demonstration mode (will show connection errors)...\n")

    # Run examples (in demo mode if server not running)
    try:
        example_basic_navigation(client)
        example_history_navigation(client)
        example_data_extraction(client)
        example_form_interaction(client)
        example_search_and_scroll(client)
        example_state_management(client)
        example_batch_requests()
        example_error_handling(client)
    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user.")

    # Close connection
    if "server" in locals():
        client.call_method("close", {})

    print("\n" + "*" * 60)
    print("Examples completed!")
    print("*" * 60)
    print()


if __name__ == "__main__":
    main()
