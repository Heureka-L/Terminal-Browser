# Terminal Browser 开发者指南

本指南为想要贡献、扩展或深入了解 Terminal Browser 内部机制的开发者提供详细信息。

## 目录

- [架构设计](#架构设计)
- [代码结构](#代码结构)
- [核心组件](#核心组件)
- [扩展指南](#扩展指南)
- [测试指南](#测试指南)
- [贡献指南](#贡献指南)

---

## 架构设计

### 整体架构

```
Terminal Browser
│
├─ BrowserEngine (核心引擎)
│  ├─ HTTP Client (httpx)
│  ├─ HTML Parser (lxml/BeautifulSoup)
│  └─ State Management
│
├─ Protocol Layer (协议层)
│  ├─ JSON-RPC 2.0
│  └─ Message Handling
│
├─ Renderer Layer (渲染层)
│  ├─ Text Renderer
│  ├─ ASCII Art
│  └─ TUI
│
└─ Extractor Layer (提取层)
   ├─ Link Extractor
   ├─ Image Extractor
   └─ Form Extractor
```

### 设计原则

1. **模块化**: 每个组件独立，低耦合
2. **可扩展**: 易于添加新功能和渲染器
3. **可测试**: 所有组件都可独立测试
4. **协议无关**: 核心逻辑与协议层分离

---

## 代码结构

```
terminal-browser/
│
├─ src/
│  ├─ browser/              # 浏览器核心
│  │  ├─ __init__.py
│  │  ├─ engine.py          # BrowserEngine 类
│  │  ├─ client.py          # HTTP 客户端
│  │  └─ parser.py          # HTML 解析器
│  │
│  ├─ protocol/             # 协议处理
│  │  ├─ __init__.py
│  │  ├─ jsonrpc.py         # JSON-RPC 2.0
│  │  └─ messages.py        # 消息定义
│  │
│  ├─ renderer/             # 渲染
│  │  ├─ __init__.py
│  │  ├─ text_renderer.py   # 文本渲染
│  │  ├─ ascii_art.py       # ASCII 艺术
│  │  ├─ tui.py            # TUI 界面
│  │  ├─ browser_window.py # 浏览器窗口
│  │  └─ interactive.py    # 交互元素
│  │
│  ├─ extractor/            # 数据提取
│  │  └─ __init__.py
│  │
│  └─ utils/                # 工具函数
│     └─ __init__.py
│
├─ tests/                   # 测试
│  ├─ test_browser.py
│  ├─ test_engine.py
│  ├─ test_parser.py
│  ├─ test_protocol.py
│  ├─ test_renderer.py
│  ├─ integration/          # 集成测试
│  │  ├─ test_protocol_integration.py
│  │  └─ test_e2e.py
│  └─ performance/          # 性能测试
│     ├─ test_rendering_speed.py
│     ├─ test_memory_usage.py
│     └─ test_concurrent_requests.py
│
├─ examples/                # 示例代码
│  ├─ basic_browsing.py
│  ├─ advanced_extraction.py
│  └─ json_rpc_client.py
│
├─ docs/                    # 文档
│  ├─ USER_GUIDE.md
│  ├─ API_REFERENCE.md
│  └─ DEVELOPER_GUIDE.md
│
├─ venv/                    # 虚拟环境
├─ requirements.txt
└─ setup.py
```

---

## 核心组件

### BrowserEngine

**文件**: `src/browser/engine.py`

BrowserEngine 是整个浏览器的核心，负责协调所有组件。

**主要职责：**
- 管理浏览器状态
- 协调 HTTP 客户端和解析器
- 实现 21 种浏览器方法
- 处理历史记录和 Cookie

**关键方法：**
```python
class BrowserEngine:
    def __init__(self, parser_type="lxml", timeout=30.0):
        self.browserState = BrowserState(...)
        self.client = HTTPClient(...)
        self.parser = HTMLParser(...)

    def navigate(self, url: str) -> dict:
        # 实现导航逻辑

    def extract(self, mode: str) -> dict:
        # 实现数据提取
```

### HTTP 客户端

**文件**: `src/browser/client.py`

使用 httpx 库实现 HTTP/HTTPS 请求。

**特性：**
- 支持 HTTP/HTTPS
- 自动处理重定向
- Cookie 持久化
- 自定义超时

**扩展点：**
- 添加自定义 User-Agent
- 实现代理支持
- 添加请求重试逻辑

### HTML 解析器

**文件**: `src/browser/parser.py`

支持两种解析引擎：
- lxml（默认，性能好）
- BeautifulSoup4（更灵活）

**接口：**
```python
class HTMLParser:
    def parse(self, html: str) -> Any:
        # 解析 HTML
        pass

    def extract_links(self) -> list:
        # 提取链接
        pass

    def extract_forms(self) -> list:
        # 提取表单
        pass
```

### JSON-RPC 协议

**文件**: `src/protocol/jsonrpc.py`

实现 JSON-RPC 2.0 协议规范。

**功能：**
- 请求/响应序列化
- 批量请求处理
- 错误处理
- 方法路由

**添加新方法：**
```python
def my_new_method(self, params):
    # 实现方法逻辑
    return {"status": "success", "data": ...}

# 注册到方法映射
METHOD_MAP = {
    "navigate": self._navigate,
    "myNewMethod": self.my_new_method,  # 添加新方法
}
```

---

## 扩展指南

### 添加新的浏览器方法

1. **在 BrowserEngine 中实现方法**

```python
# src/browser/engine.py

def myCustomMethod(self, param1: str, param2: int = 10) -> dict:
    """
    My custom method description.

    Args:
        param1: First parameter
        param2: Second parameter (default 10)

    Returns:
        dict: Response with status and data
    """
    try:
        # 实现逻辑
        result = do_something(param1, param2)

        return {
            "status": "success",
            "data": result
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
```

2. **在 JSON-RPC 协议中注册**

```python
# src/protocol/jsonrpc.py

METHOD_MAP = {
    "navigate": self._navigate,
    # ... other methods ...
    "myCustomMethod": self._my_custom_method,  # 添加
}

def _my_custom_method(self, params):
    return self.engine.myCustomMethod(
        param1=params.get("param1"),
        param2=params.get("param2", 10)
    )
```

3. **添加单元测试**

```python
# tests/test_engine.py

def test_my_custom_method(self, engine):
    result = engine.myCustomMethod("test", 20)
    assert result["status"] == "success"
    assert "data" in result
```

### 添加新的提取器

1. **创建提取器类**

```python
# src/extractor/custom_extractor.py

class CustomExtractor:
    def __init__(self, parsed_html):
        self.html = parsed_html

    def extract(self):
        """提取自定义数据"""
        # 实现提取逻辑
        items = self.html.select(".custom-selector")
        return [
            {
                "name": item.text,
                "value": item.get("data-value")
            }
            for item in items
        ]
```

2. **集成到 BrowserEngine**

```python
# src/browser/engine.py

from src.extractor.custom_extractor import CustomExtractor

def extract_custom(self):
    """提取自定义数据"""
    if not self.browserState.parsedHtml:
        return {"status": "error", "message": "No page loaded"}

    extractor = CustomExtractor(self.browserState.parsedHtml)
    data = extractor.extract()

    return {
        "status": "success",
        "data": data
    }
```

### 添加新的渲染器

1. **创建渲染器类**

```python
# src/renderer/custom_renderer.py

class CustomRenderer:
    def __init__(self, browser_state):
        self.state = browser_state

    def render(self):
        """渲染页面"""
        # 实现渲染逻辑
        output = []
        output.append(f"Title: {self.state.getText()[:50]}")
        output.append(f"URL: {self.state.currentUrl}")
        return "\n".join(output)
```

2. **使用渲染器**

```python
from src.renderer.custom_renderer import CustomRenderer

renderer = CustomRenderer(browser.browserState)
output = renderer.render()
print(output)
```

### 添加新的协议

除了 JSON-RPC，你可以添加其他协议支持：

1. **创建协议处理器**

```python
# src/protocol/gql.py (GraphQL 示例)

class GraphQLProtocol:
    def __init__(self, engine):
        self.engine = engine

    def handle_request(self, request):
        """处理 GraphQL 请求"""
        # 实现 GraphQL 逻辑
        pass
```

---

## 测试指南

### 运行测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定文件
pytest tests/test_engine.py -v

# 运行特定测试
pytest tests/test_engine.py::TestBrowserEngine::test_navigate -v

# 运行集成测试
pytest tests/integration/ -v

# 运行性能测试
pytest tests/performance/ -v -m performance

# 生成覆盖率报告
pytest --cov=src --cov-report=html tests/
```

### 编写单元测试

```python
import pytest
from src.browser.engine import BrowserEngine

class TestMyFeature:
    @pytest.fixture
    def browser(self):
        engine = BrowserEngine()
        yield engine
        engine.close()

    def test_basic_case(self, browser):
        result = browser.someMethod("test")
        assert result["status"] == "success"

    def test_error_case(self, browser):
        result = browser.someMethod("")
        assert result["status"] == "error"

    def test_edge_case(self, browser):
        # 测试边界条件
        pass
```

### 编写集成测试

```python
@pytest.mark.integration
class TestMyIntegration:
    def test_end_to_end_workflow(self):
        browser = BrowserEngine()

        # 完整工作流测试
        browser.navigate("https://example.com")
        data = browser.extract("all")
        assert data["status"] == "success"

        browser.close()
```

### 编写性能测试

```python
@pytest.mark.performance
class TestMyPerformance:
    def test_speed(self):
        browser = BrowserEngine()

        start = time.time()
        browser.navigate("https://httpbin.org")
        elapsed = time.time() - start

        assert elapsed < 2.0  # 应在 2 秒内完成

        browser.close()
```

### 测试最佳实践

1. **使用 fixtures** 重用测试对象
2. **清理资源** 使用 `yield` 和 `finally`
3. **模拟外部依赖** 使用 `unittest.mock`
4. **测试边界情况** 空输入、大输入、错误输入
5. **独立运行** 测试不应相互依赖

---

## 贡献指南

### 开发流程

1. **Fork 项目**
2. **创建功能分支**
   ```bash
   git checkout -b feature/my-feature
   ```

3. **编写代码和测试**
   - 遵循 PEP 8 代码风格
   - 添加文档字符串
   - 编写测试（覆盖率 > 90%）

4. **运行测试**
   ```bash
   pytest tests/ -v
   mypy src/
   ```

5. **提交更改**
   ```bash
   git add .
   git commit -m "feat: add my new feature"
   ```

6. **推送并创建 Pull Request**

### 代码风格

遵循 PEP 8 规范：

```bash
# 代码风格检查
flake8 src/

# 类型检查
mypy src/
```

### 提交信息规范

使用 [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: 添加新功能
fix: 修复 bug
docs: 更新文档
test: 添加测试
refactor: 重构代码
perf: 性能优化
```

### 文档更新

- 更新 API 文档如果添加了新方法
- 更新用户指南如果改变了用户接口
- 添加示例代码

### Pull Request 要求

1. 通过所有测试
2. 代码覆盖率不降低
3. 通过代码风格检查
4. 更新相关文档
5. 添加适当的测试

---

## 调试技巧

### 启用详细日志

```python
import logging

logging.basicConfig(level=logging.DEBUG)
```

### 使用 pdb 调试

```python
import pdb; pdb.set_trace()
```

### 查看中间状态

```python
# 在方法中添加调试输出
print(f"Current URL: {self.browserState.currentUrl}")
print(f"Parsed HTML: {self.browserState.parsedHtml}")
```

### 模拟网络请求

```python
from unittest.mock import Mock, patch

with patch('httpx.Client.get') as mock_get:
    mock_get.return_value = Mock(
        status_code=200,
        text="<html>...</html>"
    )
    # 测试代码
```

---

## 性能优化建议

1. **使用 lxml 解析器**（比 BeautifulSoup 快）
2. **复用 BrowserEngine 实例**（不要频繁创建）
3. **缓存解析结果**（如果没有变化）
4. **使用连接池**（httpx 默认支持）
5. **避免过多的 DOM 查询**（一次性提取所有数据）

---

## 常见问题

### Q: 如何支持 JavaScript？

A: Terminal Browser 不执行 JavaScript。如需支持，考虑集成无头浏览器如 Playwright 或 Selenium。

### Q: 如何处理认证？

A: 在 BrowserEngine 中添加认证逻辑：

```python
def set_auth(self, username, password):
    self.client.auth = (username, password)
```

### Q: 如何支持代理？

A: 在 HTTP 客户端中添加代理：

```python
client.proxies = {
    "http://": "http://proxy.example.com:8080",
    "https://": "http://proxy.example.com:8080",
}
```

---

## 参考资源

- [Python 风格指南 PEP 8](https://peps.python.org/pep-0008/)
- [pytest 文档](https://docs.pytest.org/)
- [JSON-RPC 2.0 规范](https://www.jsonrpc.org/specification)
- [httpx 文档](https://www.python-httpx.org/)
- [lxml 文档](https://lxml.de/)

---

感谢你对 Terminal Browser 项目的贡献！

如有问题，请通过项目的 Issues 或其他适当渠道联系我们。
