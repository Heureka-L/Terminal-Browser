# Terminal Browser API 参考

本文档提供 Terminal Browser 所有公共类和方法的详细参考。

## 目录

- [BrowserEngine](#browserengine)
- [JSONRPCProtocol](#jsonrpcprotocol)
- [错误码](#错误码)

---

## BrowserEngine

主要的浏览器引擎类，提供所有浏览功能。

### 构造函数

```python
BrowserEngine(parser_type="lxml", timeout=30.0)
```

**参数：**
- `parser_type` (str): HTML 解析器类型，可选 `"lxml"` 或 `"bs4"`，默认 `"lxml"`
- `timeout` (float): HTTP 请求超时时间（秒），默认 30.0

**示例：**
```python
from src.browser.engine import BrowserEngine

browser = BrowserEngine()
```

**上下文管理器支持：**
```python
with BrowserEngine() as browser:
    browser.navigate("https://example.com")
# 自动清理
```

---

### 导航方法

#### navigate()

导航到指定 URL。

```python
result = browser.navigate(url: str) -> dict
```

**参数：**
- `url` (str): 要导航的 URL

**返回：**
```python
{
    "status": "success" | "error",
    "currentUrl": str,
    "message": str  # 仅在错误时
}
```

**示例：**
```python
result = browser.navigate("https://example.com")
if result["status"] == "success":
    print(f"导航到: {result['currentUrl']}")
```

#### back()

导航到历史记录中的上一页。

```python
result = browser.back() -> dict
```

**返回：**
```python
{
    "status": "success" | "error",
    "currentUrl": str
}
```

**示例：**
```python
result = browser.back()
print(f"当前URL: {result['currentUrl']}")
```

#### forward()

导航到历史记录中的下一页。

```python
result = browser.forward() -> dict
```

**返回：**
```python
{
    "status": "success" | "error",
    "currentUrl": str
}
```

#### reload()

重新加载当前页面。

```python
result = browser.reload() -> dict
```

**返回：**
```python
{
    "status": "success" | "error",
    "currentUrl": str
}
```

---

### 数据提取方法

#### extract()

从当前页面提取数据。

```python
result = browser.extract(mode: str) -> dict
```

**参数：**
- `mode` (str): 提取模式，可选值：
  - `"all"`: 提取所有数据
  - `"links"`: 仅提取链接
  - `"images"`: 仅提取图片
  - `"forms"`: 仅提取表单
  - `"text"`: 提取文本

**返回：**
```python
{
    "status": "success" | "error",
    "data": dict | list
}
```

**数据结构：**
- **all**: 返回字典
  ```python
  {
      "links": [...],      # 链接数组
      "images": [...],     # 图片数组
      "forms": [...],      # 表单数组
      "headings": [...]    # 标题数组
  }
  ```
- **links**: 返回链接数组
  ```python
  [
      {
          "text": str,     # 链接文本
          "href": str,     # 链接 URL
          "title": str     # 链接标题
      },
      ...
  ]
  ```
- **images**: 返回图片数组
  ```python
  [
      {
          "src": str,      # 图片 URL
          "alt": str,      # 替代文本
          "title": str     # 图片标题
      },
      ...
  ]
  ```
- **forms**: 返回表单数组
  ```python
  [
      {
          "action": str,   # 表单 action
          "method": str,   # 表单方法
          "fields": [...]  # 表单字段
      },
      ...
  ]
  ```

**示例：**
```python
# 提取所有数据
data = browser.extract("all")
for link in data["data"]["links"]:
    print(link["href"])

# 提取链接
links = browser.extract("links")
for link in links["data"]:
    print(link["text"], "->", link["href"])
```

#### getHtml()

获取当前页面的 HTML 内容。

```python
result = browser.getHtml() -> dict
```

**返回：**
```python
{
    "status": "success" | "error",
    "html": str
}
```

**示例：**
```python
result = browser.getHtml()
print(result["html"])
```

#### getText()

获取当前页面的纯文本内容。

```python
result = browser.getText() -> dict
```

**返回：**
```python
{
    "status": "success" | "error",
    "text": str
}
```

**示例：**
```python
result = browser.getText()
print(result["text"])
```

---

### 便捷提取方法

#### getLinks()

获取当前页面所有链接。

```python
result = browser.getLinks() -> dict
```

**返回：**
```python
{
    "status": "success" | "error",
    "links": list
}
```

#### getForms()

获取当前页面所有表单。

```python
result = browser.getForms() -> dict
```

**返回：**
```python
{
    "status": "success" | "error",
    "forms": list
}
```

#### getImages()

获取当前页面所有图片。

```python
result = browser.getImages() -> dict
```

**返回：**
```python
{
    "status": "success" | "error",
    "images": list
}
```

---

### 交互方法

#### click()

点击页面上的元素（通常是链接）。

```python
result = browser.click(selector: str) -> dict
```

**参数：**
- `selector` (str): CSS 选择器

**返回：**
```python
{
    "status": "success" | "error",
    "currentUrl": str
}
```

**示例：**
```python
# 点击第一个链接
result = browser.click("a")
```

#### input()

在输入字段中输入文本。

```python
result = browser.input(selector: str, value: str) -> dict
```

**参数：**
- `selector` (str): CSS 选择器，选择 input 或 textarea 元素
- `value` (str): 要输入的值

**返回：**
```python
{
    "status": "success" | "error",
    "message": str
}
```

**示例：**
```python
result = browser.input("input[name='username']", "my_username")
```

#### submit_form()

提交指定索引的表单。

```python
result = browser.submit_form(form_index: int) -> dict
```

**参数：**
- `form_index` (int): 表单索引（0-based）

**返回：**
```python
{
    "status": "success" | "error",
    "currentUrl": str
}
```

**示例：**
```python
# 提交第一个表单
result = browser.submit_form(0)
```

---

### 页面控制方法

#### scroll()

滚动页面。

```python
result = browser.scroll(direction: str, amount: int = 100) -> dict
```

**参数：**
- `direction` (str): 滚动方向，"up" 或 "down"
- `amount` (int): 滚动像素数，默认 100

**返回：**
```python
{
    "status": "success" | "error",
    "message": str
}
```

**示例：**
```python
browser.scroll("down", 200)
browser.scroll("up", 100)
```

#### searchInPage()

在当前页面中搜索文本。

```python
result = browser.searchInPage(query: str) -> dict
```

**参数：**
- `query` (str): 要搜索的文本

**返回：**
```python
{
    "status": "success" | "error",
    "results": [
        {
            "text": str,
            "position": str
        },
        ...
    ]
}
```

**示例：**
```python
result = browser.searchInPage("Hello")
for match in result["results"]:
    print(f"找到: {match['text']} at {match['position']}")
```

#### setViewport()

设置视口大小。

```python
result = browser.setViewport(width: int, height: int) -> dict
```

**参数：**
- `width` (int): 视口宽度（像素）
- `height` (int): 视口高度（像素）

**返回：**
```python
{
    "status": "success" | "error",
    "message": str
}
```

**示例：**
```python
browser.setViewport(1024, 768)
```

---

### Cookie 和状态管理方法

#### setCookies()

设置 Cookie。

```python
result = browser.setCookies(cookies: list) -> dict
```

**参数：**
- `cookies` (list): Cookie 数组
    ```python
    [
        {
            "name": str,      # Cookie 名字
            "value": str,     # Cookie 值
            "domain": str,    # 域名
            "path": str,      # 路径（可选）
        },
        ...
    ]
    ```

**返回：**
```python
{
    "status": "success" | "error",
    "message": str
}
```

**示例：**
```python
browser.setCookies([
    {"name": "session", "value": "abc123", "domain": ".example.com"}
])
```

#### getCookies()

获取当前域名下的所有 Cookie。

```python
result = browser.getCookies() -> dict
```

**返回：**
```python
{
    "status": "success" | "error",
    "cookies": list
}
```

#### getHistory()

获取浏览历史记录。

```python
result = browser.getHistory() -> dict
```

**返回：**
```python
{
    "status": "success" | "error",
    "history": [str, ...]
}
```

#### getState()

获取当前浏览器状态。

```python
result = browser.getState() -> dict
```

**返回：**
```python
{
    "status": "success" | "error",
    "state": {
        "currentUrl": str,
        "viewport": {
            "width": int,
            "height": int
        }
    }
}
```

---

### 生命周期方法

#### close()

关闭浏览器并释放资源。

```python
browser.close()
```

**示例：**
```python
browser = BrowserEngine()
try:
    browser.navigate("https://example.com")
finally:
    browser.close()
```

---

## JSONRPCProtocol

JSON-RPC 2.0 协议处理器，用于远程控制浏览器。

### 构造函数

```python
JSONRPCProtocol(engine: BrowserEngine)
```

**参数：**
- `engine` (BrowserEngine): 浏览器引擎实例

**示例：**
```python
from src.protocol.jsonrpc import JSONRPCProtocol
from src.browser.engine import BrowserEngine

engine = BrowserEngine()
protocol = JSONRPCProtocol(engine)
```

---

### handle_request()

处理 JSON-RPC 请求。

```python
response = protocol.handle_request(request: dict | str | list) -> dict | list | None
```

**参数：**
- `request`: JSON-RPC 请求，可以是：
  - 单个请求（dict）
  - 批量请求（list）
  - JSON 字符串（str）

**返回：**
- 单个请求: dict
- 批量请求: list
- 通知（无 id）: None

**请求格式：**
```python
{
    "jsonrpc": "2.0",
    "method": str,      # 方法名
    "params": dict,     # 参数（可选）
    "id": int | str     # 请求 ID
}
```

**响应格式：**
```python
{
    "jsonrpc": "2.0",
    "result": dict,     # 或
    "error": {          # 错误时
        "code": int,
        "message": str
    },
    "id": int | str
}
```

**示例：**
```python
# 单个请求
request = {
    "jsonrpc": "2.0",
    "method": "navigate",
    "params": {"url": "https://example.com"},
    "id": 1
}
response = protocol.handle_request(request)

# 批量请求
batch = [
    {"jsonrpc": "2.0", "method": "navigate", "params": {"url": "https://example.com"}, "id": 1},
    {"jsonrpc": "2.0", "method": "getText", "params": {}, "id": 2}
]
responses = protocol.handle_request(batch)

# 通知（无响应）
notification = {
    "jsonrpc": "2.0",
    "method": "navigate",
    "params": {"url": "https://example.com"}
}
# returns None
protocol.handle_request(notification)
```

---

## 错误码

### 通用错误码

| 错误码 | 名称 | 描述 |
|--------|------|------|
| -32700 | Parse error | 无效的 JSON |
| -32600 | Invalid Request | 无效的请求 |
| -32601 | Method not found | 方法不存在 |
| -32602 | Invalid params | 无效的参数 |
| -32603 | Internal error | 内部错误 |

### 应用层错误码

| 错误码 | 名称 | 描述 |
|--------|------|------|
| -32000 | Connection error | 网络连接错误 |
| -32001 | Timeout error | 请求超时 |
| -32002 | Invalid URL | 无效的 URL |
| -32003 | Element not found | 元素未找到 |
| -32004 | No page loaded | 没有加载页面 |
| -32005 | Invalid selector | 无效的选择器 |

---

## 完整方法列表

### BrowserEngine 方法（21 个）

1. `navigate(url)` - 导航到 URL
2. `back()` - 后退
3. `forward()` - 前进
4. `reload()` - 重新加载
5. `extract(mode)` - 提取数据
6. `getHtml()` - 获取 HTML
7. `getText()` - 获取文本
8. `click(selector)` - 点击元素
9. `input(selector, value)` - 输入文本
10. `getLinks()` - 获取链接
11. `getForms()` - 获取表单
12. `getImages()` - 获取图片
13. `submit_form(form_index)` - 提交表单
14. `scroll(direction, amount)` - 滚动页面
15. `setViewport(width, height)` - 设置视口
16. `searchInPage(query)` - 页面搜索
17. `setCookies(cookies)` - 设置 Cookie
18. `getCookies()` - 获取 Cookie
19. `getHistory()` - 获取历史
20. `getState()` - 获取状态
21. `close()` - 关闭浏览器

---

## 使用示例

### 基本导航和提取

```python
from src.browser.engine import BrowserEngine

browser = BrowserEngine()

# 导航到页面
browser.navigate("https://example.com")

# 获取页面文本
text = browser.getText()
print(text["text"])

# 提取所有链接
links = browser.extract("links")
for link in links["data"]:
    print(link["href"])

# 关闭浏览器
browser.close()
```

### 表单提交

```python
browser.navigate("https://example.com/login")

# 填写表单
browser.input("input[name='username']", "user123")
browser.input("input[name='password']", "pass123")

# 提交
browser.submit_form(0)
```

### JSON-RPC 使用

```python
from src.protocol.jsonrpc import JSONRPCProtocol
from src.browser.engine import BrowserEngine
import json

engine = BrowserEngine()
protocol = JSONRPCProtocol(engine)

# 创建请求
request = {
    "jsonrpc": "2.0",
    "method": "navigate",
    "params": {"url": "https://example.com"},
    "id": 1
}

# 发送请求
response = protocol.handle_request(request)

# 处理响应
if "result" in response:
    print(f"成功: {response['result']}")
elif "error" in response:
    print(f"错误: {response['error']}")
```

---

**参考：**
- [用户手册](USER_GUIDE.md)
- [开发者指南](DEVELOPER_GUIDE.md)
