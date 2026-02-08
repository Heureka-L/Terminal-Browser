# Terminal Browser 用户手册

欢迎使用 Terminal Browser - 一个功能强大的纯终端网页浏览解决方案。

## 目录

- [安装指南](#安装指南)
- [快速开始](#快速开始)
- [基本操作](#基本操作)
- [高级功能](#高级功能)
- [故障排除](#故障排除)
- [FAQ](#faq)

## 安装指南

### 系统要求

- Python 3.12 或更高版本
- Linux、macOS 或 Windows (WSL2)
- 终端支持 ANSI 颜色代码

### 安装步骤

1. **克隆或下载项目**
```bash
cd ~/.openclaw/workspace/terminal-browser
```

2. **创建虚拟环境**
```bash
python3 -m venv venv
```

3. **激活虚拟环境**

Linux/macOS:
```bash
source venv/bin/activate
```

Windows:
```cmd
venv\Scripts\activate
```

4. **安装依赖**
```bash
pip install -r requirements.txt
```

5. **验证安装**
```bash
python -m pytest tests/ -v
```

所有测试应该通过（应该看到 224+ 个测试通过）。

## 快速开始

### 基本使用

```python
from src.browser.engine import BrowserEngine

# 创建浏览器实例
browser = BrowserEngine()

# 导航到网站
browser.navigate("https://example.com")

# 获取页面文本
text = browser.getText()
print(text["text"])

# 关闭浏览器
browser.close()
```

### 运行示例

项目提供了几个示例脚本：

```bash
# 基本浏览示例
python examples/basic_browsing.py

# 高级数据提取示例
python examples/advanced_extraction.py

# JSON-RPC 客户端示例
python examples/json_rpc_client.py
```

## 基本操作

### 导航

#### 导航到 URL
```python
result = browser.navigate("https://example.com")
# {"status": "success", "currentUrl": "https://example.com"}
```

#### 后退
```python
result = browser.back()
```

#### 前进
```python
result = browser.forward()
```

#### 重新加载
```python
result = browser.reload()
```

### 获取页面内容

#### 获取 HTML
```python
html = browser.getHtml()
print(html["html"])
```

#### 获取纯文本
```python
text = browser.getText()
print(text["text"])
```

### 数据提取

#### 提取所有数据
```python
data = browser.extract("all")
# data["data"] 包含: links, images, forms, headings
```

#### 提取链接
```python
links = browser.extract("links")
for link in links["data"]:
    print(f"{link['text']}: {link['href']}")
```

#### 提取图片
```python
images = browser.extract("images")
for img in images["data"]:
    print(f"{img.get('alt', 'no-alt')}: {img['src']}")
```

#### 提取表单
```python
forms = browser.extract("forms")
for form in forms["data"]:
    print(f"Form: {form['action']} ({form['method']})")
```

### 便捷方法

#### 获取所有链接
```python
result = browser.getLinks()
links = result["links"]
```

#### 获取所有图片
```python
result = browser.getImages()
images = result["images"]
```

#### 获取所有表单
```python
result = browser.getForms()
forms = result["forms"]
```

## 高级功能

### 搜索页面

```python
# 在页面中搜索文本
result = browser.searchInPage("search term")
for match in result["results"]:
    print(f"Found at {match['position']}: {match['text']}")
```

### 点击链接

```python
result = browser.click("a")
# 点击第一个链接
```

### 填写表单

```python
# 输入文本到字段
result = browser.input("input[name='username']", "my_username")

# 提交表单
result = browser.submit_form(0)  # 提交第 0 个表单
```

### 页面滚动

```python
# 向下滚动
browser.scroll("down", 100)

# 向上滚动
browser.scroll("up", 50)
```

### 视口设置

```python
# 设置视口大小
browser.setViewport(1024, 768)
```

### Cookie 管理

```python
# 设置 Cookie
browser.setCookies([
    {"name": "session", "value": "abc123", "domain": ".example.com"}
])

# 获取 Cookie
cookies = browser.getCookies()
for cookie in cookies["cookies"]:
    print(f"{cookie['name']}: {cookie['value']}")
```

### 历史记录

```python
# 获取历史记录
history = browser.getHistory()
for entry in history["history"]:
    print(entry)
```

### 浏览器状态

```python
# 获取当前状态
state = browser.getState()
browser_state = state["state"]
print(f"URL: {browser_state['currentUrl']}")
print(f"Viewport: {browser_state['viewport']}")
```

## 常见工作流程

### 抓取页面所有链接

```python
browser.navigate("https://example.com")
links = browser.extract("links")

for link in links["data"]:
    url = link.get("href", "")
    text = link.get("text", "").strip()
    if url and not url.startswith("#"):
        print(f"{text}: {url}")
```

### 登录流程

```python
# 导航到登录页
browser.navigate("https://example.com/login")

# 填写表单
browser.input("input[name='username']", "my_username")
browser.input("input[name='password']", "my_password")

# 提交表单
browser.submit_form(0)

# 验证登录
state = browser.getState()
print(f"当前URL: {state['state']['currentUrl']}")
```

### 批量抓取多个页面

```python
urls = [
    "https://example.com/page1",
    "https://example.com/page2",
    "https://example.com/page3",
]

for url in urls:
    browser.navigate(url)
    data = browser.extract("all")
    # 处理数据...
    print(f"从 {url} 提取了 {len(data['data']['links'])} 个链接")
```

### 导航历史回溯

```python
# 访问多个页面
browser.navigate("https://example.com")
browser.navigate("https://example.com/about")
browser.navigate("https://example.com/contact")

# 回溯
browser.back()  # 回到 about
browser.back()  # 回到 example.com

# 前进
browser.forward()  # 前进到 about
```

## 故障排除

### 问题：无法连接到网站

**症状：**
```
{"status": "error", "message": "Connection error"}
```

**解决方案：**
1. 检查网络连接
2. 验证 URL 格式正确
3. 检查防火墙设置

### 问题：页面加载超时

**症状：**
请求挂起很长时间

**解决方案：**
1. 检查网络速度
2. 尝试使用更简单的页面
3. 增加超时设置（如果支持）

### 问题：无法找到元素

**症状：**
```
{"status": "error", "message": "Element not found"}
```

**解决方案：**
1. 先检查页面是否成功加载
2. 验证选择器表达式
3. 使用 `extract()` 查看页面结构

### 问题：Cookie 不持久

**症状：**
设置 Cookie 后无法获取

**解决方案：**
1. 确保域名匹配（注意点号 .example.com）
2. 导航到该域名后再获取
3. 检查 Cookie 路径设置

### 问题：性能问题

**症状：**
操作缓慢或内存占用高

**解决方案：**
1. 减少重复创建 BrowserEngine 实例
2. 关闭不再使用的浏览器实例
3. 使用 `close()` 释放资源

## FAQ

### Q: Terminal Browser 可以运行 JavaScript 吗？

A: 不可以。Terminal Browser 是一个纯 HTML/CSS 浏览器，不执行 JavaScript。它适合静态内容抓取和浏览。

### Q: 可以浏览 HTTPS 网站吗？

A: 可以。Terminal Browser 使用 httpx 库，支持 HTTP 和 HTTPS。

### Q: 支持哪些选择器？

A: 目前支持 CSS 选择器。你可以使用标准的 CSS 选择器语法，如 `a`、`div.class-name`、`#id-name` 等。

### Q: 如何处理重定向？

A: Terminal Browser 自动处理 HTTP 重定向（301, 302, 303, 307, 308）。

### Q: 可以设置自定义 User-Agent 吗？

A: 当前版本不支持，但可以在代码中扩展 BrowserEngine 类来添加这个功能。

### Q: 适合哪些使用场景？

A:
- Web 抓取和数据提取
- 自动化测试
- 终端环境下的网页浏览
- 批量页面分析
- 不需要 JavaScript 的简单浏览

### Q: 性能如何？

A:
- 首次页面加载：< 2 秒
- 数据提取：< 0.5 秒
- 内存占用：< 200MB
- 支持多个并发实例

### Q: 如何报告问题或请求新功能？

A: 请通过项目的 GitHub Issues 或其他适当的渠道报告。

## 最佳实践

1. **使用上下文管理器**
```python
with BrowserEngine() as browser:
    browser.navigate("https://example.com")
    # 自动清理
```

2. **重用浏览器实例**
```python
# 好的做法
browser = BrowserEngine()
for url in urls:
    browser.navigate(url)
    # 处理...
browser.close()

# 不好的做法
for url in urls:
    browser = BrowserEngine()  # 每次都创建
    browser.navigate(url)
    # 处理...
```

3. **错误处理**
```python
result = browser.navigate(url)
if result["status"] != "success":
    print(f"导航失败: {result.get('message', '未知错误')}")
    # 处理错误
```

4. **资源清理**
```python
try:
    browser = BrowserEngine()
    # 使用浏览器
finally:
    browser.close()  # 确保关闭
```

## 相关资源

- [API 参考](API_REFERENCE.md)
- [开发者指南](DEVELOPER_GUIDE.md)
- [示例代码](../examples/)
- [测试](../tests/)

---

享受使用 Terminal Browser！
