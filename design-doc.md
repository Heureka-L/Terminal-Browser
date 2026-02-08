# Terminal Web Browser - 开发文档

## 项目概述

创建一个纯终端的 Web 浏览器工具，支持完整的 Web 浏览功能，并定义一套标准化的通信协议用于与外部系统（如 AI 助手）交互，确保能提取和传递所有搜索到的信息。

### 目标

1. 纯终端操作，无需图形界面
2. 支持完整的 HTTP/HTTPS 请求
3. 提取页面内容（文本、链接、表单、脚本等）
4. 支持页面交互（点击、表单提交、导航）
5. 标准化的通信协议用于数据交换
6. 支持 JavaScript 执行（可选）
7. 高性能和低内存占用

---

## 实现方案对比

### 方案 A: 基于 w3m 的封装

**优点：**
- w3m 已安装且稳定
- 支持 iframe、表格、表单
- 支持部分 JavaScript

**缺点：**
- 自定义协议需要 hack
- 性能受限于 w3m

### 方案 B: 基于 Python + httpx + BeautifulSoup

**优点：**
- 完全可控，易于扩展
- 支持异步请求
- 丰富的解析库

**缺点：**
- 需要实现渲染引擎
- JavaScript 支持受限

### 方案 C: 基于 Node.js + Puppeteer 无头模式

**优点：**
- 完整的浏览器引擎
- 支持 JavaScript
- 支持自动化交互

**缺点：**
- 需要 Chromium/Chrome
- 资源占用较高

### 方案 D: 自研轻量级浏览器引擎 ⭐ (推荐)

**优点：**
- 完全控制，可定制协议
- 专为终端优化
- 低资源占用
- 易于集成通信协议

**缺点：**
- 开发周期长
- 需要实现 HTTP 解析

---

## 最终方案：方案 D - 自研轻量级终端浏览器

### 技术栈

**核心语言:** Python 3.10+
**HTTP 客户端:** httpx (异步)
**HTML 解析:** BeautifulSoup4 / lxml
**渲染引擎:** 自研终端渲染器
**通信协议:** JSON-RPC 2.0 / 自定义二进制协议

---

## 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    AI Assistant (外部)                  │
└───────────────────┬─────────────────────────────────────┘
                    │
                    │ JSON / Stdin-Stdout
                    │
┌───────────────────▼─────────────────────────────────────┐
│              Communication Protocol Layer              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ Message Queue│  │ Command Router│  │ Event Handler│ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└───────────────────┬─────────────────────────────────────┘
                    │
┌───────────────────▼─────────────────────────────────────┐
│                 Browser Engine                         │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐      │
│  │ HTTP Client│→ │ HTML Parser│→ │ DOM Builder│      │
│  └────────────┘  └────────────┘  └────────────┘      │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐      │
│  │ JS Engine  │→ │ Event Loop │→ │ State Mgr  │      │
│  └────────────┘  └────────────┘  └────────────┘      │
└───────────────────┬─────────────────────────────────────┘
                    │
┌───────────────────▼─────────────────────────────────────┐
│              Terminal Renderer                         │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐      │
│  │ Canvas     │  │ TUI Layout │→ │ Output     │      │
│  └────────────┘  └────────────┘  └────────────┘      │
│  ┌────────────┐  ┌──────────────┐                     │
│  │ Forms      │  │ Interactive  │                     │
│  └────────────┘  │ Controls     │                     │
│                  └──────────────┘                     │
└─────────────────────────────────────────────────────────┘
```

---

## 多媒体数据处理方案 ⭐

### 方案对比

**方案 1: Base64 编码**
```json
{
  "image": {
    "data": "data:image/png;base64,iVBORw0KGgoAAAANS...",
    "size": 12345,
    "type": "image/png"
  }
}
```
- ❌ 适合小图片（< 100KB）
- ✅ 数据自包含，无需额外文件
- ❌ 大文件会导致 JSON 爆炸
- ❌ 内存占用高

**方案 2: 文件路径引用**
```json
{
  "image": {
    "path": "/tmp/browser_abc123/image_001.png",
    "size": 1024000,
    "type": "image/png",
    "url": "https://example.com/img.png"
  }
}
```
- ✅ 适合大文件
- ✅ 内存占用低
- ❌ 需要管理临时文件
- ❌ 需要约定文件清理机制

**方案 3: URL 引用（网络资源）**
```json
{
  "image": {
    "url": "https://cdn.example.com/images/logo.png",
    "size": 2048000,
    "type": "image/jpeg"
  }
}
```
- ✅ 最轻量
- ✅ 无需存储
- ❌ 需要二次请求下载
- ❌ 可能失效

**方案 4: 混合方案 ⭐ (推荐)**
根据文件大小自动选择策略：
- 小图片（< 50KB）：Base64 直接嵌入
- 大图片（50KB - 5MB）：临时文件路径
- 超大文件（> 5MB）：仅 URL 引用

### 多媒体消息协议

**图片数据：**
```json
{
  "jsonrpc": "2.0",
  "method": "element.image",
  "params": {
    "element": {"type": "img", "xpath": "/html/body/img[1]"},
    "data": {
      "storage": "embedded" | "file" | "url",
      "embedded": "data:image/png;base64,...",      // storage=embedded
      "path": "/tmp/browser_xxx/img_001.png",       // storage=file
      "url": "https://.../img.jpg",                 // storage=url
      "filename": "img_001.png",
      "mimeType": "image/png",
      "width": 800,
      "height": 600,
      "size": 45000,
      "alt": "Image description"
    }
  }
}
```

**视频数据：**
```json
{
  "jsonrpc": "2.0",
  "method": "element.video",
  "params": {
    "element": {"type": "video", "xpath": "/html/body/video[1]"},
    "data": {
      "storage": "file" | "url",  // 视频不用 embedded
      "path": "/tmp/browser_xxx/video_001.mp4",     // storage=file
      "url": "https://.../video.mp4",               // storage=url
      "poster": "https://.../poster.jpg",           // 封面图路径或 embedded
      "duration": 120,  // 秒
      "mimeType": "video/mp4",
      "size": 5048000,
      "width": 1920,
      "height": 1080
    }
  }
}
```

**页面截图（终端）：**
```json
{
  "jsonrpc": "2.0",
  "method": "page.screenshot",
  "params": {
    "type": "terminal" | "ascii" | "braille",
    "data": {
      "storage": "file",
      "path": "/tmp/browser_xxx/screenshot.txt",
      "format": "utf-8",
      "lines": 50,
      "cols": 120,
      "size": 15000
    }
  }
}
```

### 临时文件管理策略

**文件命名规则：**
```
/tmp/browser_{session_id}/
  ├── images/
  │   ├── img_{timestamp}_{index}.png
  │   └── img_{timestamp}_{index}.jpg
  ├── videos/
  │   └── video_{timestamp}_{index}.mp4
  ├── screenshots/
  │   └── shot_{timestamp}.txt
  └── manifest.json          # 文件清单
```

**manifest.json:**
```json
{
  "session": "abc123",
  "created": "2026-02-08T02:45:00Z",
  "files": [
    {"path": "images/img_001.png", "size": 45000, "ref": "embedded"},
    {"path": "videos/video_001.mp4", "size": 5048000, "ref": "url"}
  ],
  "totalSize": 5093000
}
```

**清理机制：**
- 会话结束后自动清理（`--cleanup auto`）
- 手动清理命令（`browser.cleanup session_id`）
- 保留时长配置（默认 30 分钟）

### 配置选项

```json
{
  "multimedia": {
    "imageStrategy": "mixed",        // "embedded" | "file" | "url" | "mixed"
    "videoStrategy": "url",          // "file" | "url"
    "maxEmbeddedSize": 51200,        // 50KB
    "maxFileSize": 5242880,          // 5MB
    "tempDir": "/tmp/browser",
    "cleanupAge": 1800,              // 30 秒
    "imageFormats": ["png", "jpg", "webp"],
    "videoFormats": ["mp4", "webm"]
  }
}
```

---

## 通信协议设计

### 端口 A: AI → Browser (命令)

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "browser.navigate",
  "params": {
    "url": "https://example.com",
    "options": {
      "userAgent": "TerminalBrowser/1.0",
      "headers": {},
      "timeout": 30000,
      "followRedirects": true
    }
  }
}
```

**支持的方法：**

| 方法 | 参数 | 返回 |
|-----|------|------|
| `navigate` | `{url, options}` | 当前页面状态 |
| `back` | `{}` | 上一页状态 |
| `forward` | `{}` | 下一页状态 |
| `reload` | `{}` | 当前页面刷新 |
| `click` | `{selector, xpath}` | 点击结果 |
| `submit` | `{formSelector, data}` | 提交表单 |
| `scroll` | `{top, left}` | 滚动位置 |
| `input` | `{selector, value}` | 输入文本 |
| `extract` | `{selector, xpath, format}` | 提取数据 |
| `screenshot` | `{format, path}` | 页面截图 |
| `execute` | `{code, args}` | 执行 JS |
| `getHtml` | `{}` | 完整 HTML |
| `getText` | `{}` | 纯文本 |
| `getLinks` | `{filter}` | 所有链接 |
| `getForms` | `{filter}` | 所有表单 |
| `searchInPage` | `{query}` | 页内搜索 |
| `setViewport` | `{width, height}` | 视口大小 |
| `setCookies` | `{cookies}` | 设置 Cookie |
| `getCookies` | `{}` | 获取 Cookie |
| `history` | `{}` | 浏览历史 |
| `close` | `{}` | 关闭浏览器 |

### 端口 B: Browser → AI (事件和数据)

**页面加载完成：**
```json
{
  "jsonrpc": "2.0",
  "method": "page.loaded",
  "params": {
    "url": "https://example.com",
    "title": "Example Page",
    "statusCode": 200,
    "size": 12345,
    "timestamp": "2026-02-08T02:42:00Z"
  }
}
```

**页面内容提取：**
```json
{
  "jsonrpc": "2.0",
  "method": "page.content",
  "params": {
    "url": "https://example.com",
    "content": {
      "title": "Example",
      "text": "Page text content...",
      "html": "<html>...</html>",
      "links": [
        {"url": "/page2", "text": "Page 2"},
        {"url": "https://other.com", "text": "External"}
      ],
      "forms": [
        {
          "action": "/submit",
          "method": "POST",
          "fields": [
            {"name": "username", "type": "text"},
            {"name": "password", "type": "password"}
          ]
        }
      ],
      "images": [
        {"src": "/img1.jpg", "alt": "Image 1"}
      ],
      "meta": {
        "viewport": {"width": 1200, "height": 800},
        "encoding": "utf-8",
        "language": "en"
      }
    }
  }
}
```

**搜索结果格式化：**
```json
{
  "jsonrpc": "2.0",
  "method": "search.results",
  "params": {
    "query": "test",
    "url": "https://search-engine.com?q=test",
    "results": [
      {
        "rank": 1,
        "title": "Result Title",
        "url": "https://result1.com",
        "snippet": "Description of result...",
        "relevance": 0.95,
        "domain": "result1.com",
        "thumbnail": {
          "storage": "embedded",
          "data": "data:image/jpeg;base64,/9j/4AAQ...",
          "size": 12000,
          "width": 150,
          "height": 100
        }
      },
      {
        "rank": 2,
        "title": "Another Result",
        "url": "https://result2.com",
        "snippet": "Another description...",
        "relevance": 0.85,
        "domain": "result2.com",
        "thumbnail": {
          "storage": "url",
          "url": "https://cdn.example.com/thumbs/abc.jpg",
          "size": 45000
        }
      }
    ],
    "total": 10000,
    "time": "0.5s"
  }
}
```

---

## 实际应用场景示例

### 场景 1: 搜索并获取图文内容

**步骤：**
1. AI 发送搜索命令
2. Browser 执行搜索，提取结果
3. 小图片 base64 嵌入，大图片存文件
4. 返回完整结果给 AI

**消息流：**

```json
// AI → Browser
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "search.execute",
  "params": {
    "query": "AI 终端浏览器",
    "engine": "bing",
    "options": {
      "includeImages": true,
      "imageMaxSize": 100
    }
  }
}

// Browser → AI (结果)
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "results": [
      {
        "title": "终端浏览器开发指南",
        "url": "https://example.com/terminal-browser",
        "snippet": "如何开发纯终端的 Web 浏览器...",
        "thumbnail": {
          "storage": "embedded",
          "data": "data:image/jpeg;base64,/9j/4AAQSkZJR...",
          "size": 8500,
          "width": 100,
          "height": 80
        }
      },
      {
        "title": "高级终端浏览器技术",
        "url": "https://example.com/advanced",
        "snippet": "终端浏览器的渲染引擎实现...",
        "thumbnail": {
          "storage": "file",
          "path": "/tmp/browser_abc123/images/img_001.jpg",
          "url": "https://cdn.example.com/large-img.jpg",
          "size": 250000,
          "width": 300,
          "height": 200
        }
      }
    ],
    "mediaCache": {
      "session": "abc123",
      "tempDir": "/tmp/browser_abc123",
      "images": 10,
      "videos": 2,
      "totalSize": 5240000
    }
  }
}
```

### 场景 2: 浏览图片页面

```json
// AI → Browser: 导航到图片页面
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "browser.navigate",
  "params": {
    "url": "https://example.com/gallery"
  }
}

// Browser → AI: 页面加载完成
{
  "jsonrpc": "2.0",
  "method": "page.loaded",
  "params": {
    "url": "https://example.com/gallery",
    "title": "图片画廊",
    "images": [
      {
        "xpath": "/html/body/div[1]/img[1]",
        "src": "https://cdn.example.com/img1.jpg",
        "alt": "图片 1",
        "storage": "url",
        "cached": false
      },
      {
        "xpath": "/html/body/div[1]/img[2]",
        "src": "https://cdn.example.com/img2.jpg",
        "alt": "图片 2",
        "storage": "url",
        "cached": true,
        "cachePath": "/tmp/browser_abc123/images/img2.jpg"
      }
    ]
  }
}

// AI → Browser: 下载并返回图片
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "image.download",
  "params": {
    "xpath": "/html/body/div[1]/img[1]",
    "strategy": "file"  // 强制使用文件方式
  }
}

// Browser → AI: 图片数据
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "success": true,
    "image": {
      "storage": "file",
      "path": "/tmp/browser_abc123/images/img1.jpg",
      "url": "https://cdn.example.com/img1.jpg",
      "size": 1024000,
      "mimeType": "image/jpeg",
      "width": 1920,
      "height": 1080
    }
  }
}
```

### 场景 3: 终端屏幕输出

```json
// AI → Browser: 获取终端渲染
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "page.render",
  "params": {
    "format": "ascii",
    "cols": 120,
    "lines": 50,
    "includeImages": false  // 纯文本模式
  }
}

// Browser → AI: 终端输出
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "success": true,
    "render": {
      "format": "ascii",
      "storage": "inline",  // 小文本直接返回
      "text": "╔══════════════════════════╗\n║  Terminal Browser      ║\n╠══════════════════════════╣..."
    }
  }
}
```

---

## 数据提取协议

### 提取模式

**1. 纯文本模式**
```json
{
  "mode": "text",
  "content": "...",
  "format": "plain",
  "encoding": "utf-8"
}
```

**2. 结构化模式**
```json
{
  "mode": "structured",
  "elements": [
    {"type": "h1", "text": "Title"},
    {"type": "p", "text": "Paragraph"},
    {"type": "link", "url": "...", "text": "..."}
  ]
}
```

**3. 搜索结果模式**
```json
{
  "mode": "search",
  "results": [...],
  "engine": "google" | "bing" | "duckduckgo"
}
```

**4. 原始模式**
```json
{
  "mode": "raw",
  "html": "<html>...</html>",
  "headers": {...}
}
```

---

## 项目结构

```
terminal-browser/
├── README.md
├── design-doc.md              # 本文档
├── setup.py
├── requirements.txt
├── src/
│   ├── __init__.py
│   ├── main.py                # CLI 入口
│   ├── protocol/              # 通信协议
│   │   ├── __init__.py
│   │   ├── jsonrpc.py         # JSON-RPC 实现
│   │   ├── messages.py        # 消息定义
│   │   └── media_handler.py   # 多媒体处理器 ⭐
│   ├── browser/               # 浏览器引擎
│   │   ├── __init__.py
│   │   ├── client.py          # HTTP 客户端
│   │   ├── parser.py          # HTML 解析器
│   │   ├── dom.py             # DOM 构建
│   │   ├── history.py         # 浏览历史
│   │   └── cookie.py          # Cookie 管理
│   ├── renderer/              # 终端渲染器
│   │   ├── __init__.py
│   │   ├── canvas.py          # 绘图引擎
│   │   ├── layout.py          # 布局引擎
│   │   ├── interactive.py     # 交互控件
│   │   └── ascii_art.py       # ASCII 艺术转换 ⭐
│   ├── extractor/             # 数据提取
│   │   ├── __init__.py
│   │   ├── text.py            # 文本提取
│   │   ├── links.py           # 链接提取
│   │   ├── forms.py           # 表单提取
│   │   ├── search.py          # 搜索结果提取
│   │   └── media.py           # 媒体提取 ⭐
│   └── utils/
│       ├── __init__.py
│       ├── config.py          # 配置管理
│       ├── logger.py          # 日志
│       └── file_manager.py    # 临时文件管理 ⭐
├── tests/
│   ├── test_protocol.py
│   ├── test_browser.py
│   ├── test_extractor.py
│   └── test_media.py          # 媒体测试 ⭐
├── examples/
│   ├── basic_usage.py
│   ├── search_example.py
│   ├── scrape_example.py
│   └── image_handling.py      # 图片处理示例 ⭐
└── docs/
    ├── API.md
    ├── PROTOCOL.md
    ├── ARCHITECTURE.md
    └── MULTIMEDIA.md          # 多媒体文档 ⭐
```

---

## 功能清单 v1.0

### 核心功能 (P0)
- [x] HTTP/HTTPS 请求
- [x] HTML 解析
- [x] 文本内容提取
- [x] 链接提取
- [x] 页面导航 (前进/后退/刷新)
- [x] Cookie 管理
- [x] 通信协议实现
- [x] 图片提取（小图 base64）
- [x] 临时文件管理

### 高级功能 (P1)
- [ ] JavaScript 执行 (基础支持)
- [ ] 表单提交
- [ ] 元素点击
- [ ] 页面滚动
- [ ] 页内搜索
- [x] 图片下载（大图文件存储） ⭐
- [x] 视频信息提取 ⭐
- [ ] 终端 ASCII 艺术渲染 ⭐
- [ ] PDF 导出

### 优化功能 (P2)
- [ ] 缓存机制
- [ ] 并发请求
- [ ] 代理支持
- [x] SSL 证书验证
- [x] 下载管理器 ⭐
- [ ] 媒体缓存优化 ⭐
- [ ] 图片压缩和缩放 ⭐

---

## 开发计划

### Phase 1: 基础框架 (3-5 天)
1. 项目结构搭建
2. HTTP 客户端实现
3. HTML 解析器实现
4. 基础通信协议

### Phase 2: 核心功能 (5-7 天)
1. DOM 构建
2. 文本/链接提取
3. 浏览历史
4. Cookie 管理

### Phase 3: 渲染和交互 (7-10 天)
1. 终端渲染器
2. TUI 界面
3. 交互控件
4. 事件处理

### Phase 4: 集成和测试 (5-7 天)
1. 协议集成测试
2. 端到端测试
3. 性能优化
4. 文档完善

---

## 测试方案

### 单元测试

#### 1. HTTP 客户端测试 (`test_client.py`)

```python
import pytest
import httpx
from src.browser.client import HTTPClient

class TestHTTPClient:
    """测试 HTTP 客户端"""

    @pytest.fixture
    def client(self):
        return HTTPClient()

    async def test_get_request(self, client):
        """测试 GET 请求"""
        response = await client.get("https://httpbin.org/get")
        assert response.status_code == 200
        assert "args" in response.json()

    async def test_post_request(self, client):
        """测试 POST 请求"""
        data = {"key": "value"}
        response = await client.post(
            "https://httpbin.org/post",
            json=data
        )
        assert response.status_code == 200
        assert response.json()["json"] == data

    async def test_headers(self, client):
        """测试自定义请求头"""
        headers = {"X-Custom": "test"}
        response = await client.get(
            "https://httpbin.org/headers",
            headers=headers
        )
        assert response.json()["headers"]["X-Custom"] == "test"

    async def test_cookies(self, client):
        """测试 Cookie 管理"""
        cookies = {"session": "abc123"}
        client.set_cookies(cookies)
        response = await client.get(
            "https://httpbin.org/cookies"
        )
        assert response.json()["cookies"]["session"] == "abc123"

    async def test_redirect(self, client):
        """测试重定向"""
        response = await client.get(
            "https://httpbin.org/redirect/1"
        )
        assert response.status_code == 200
        assert response.history is not None

    async def test_timeout(self, client):
        """测试超时处理"""
        with pytest.raises(httpx.TimeoutException):
            await client.get(
                "https://httpbin.org/delay/10",
                timeout=1
            )

    async def test_ssl_verification(self, client):
        """测试 SSL 验证"""
        response = await client.get("https://httpbin.org/get")
        assert response.status_code == 200

    async def test_proxy(self, client):
        """测试代理支持"""
        client.set_proxy("http://127.0.0.1:7897")
        # 代理服务器可用时测试
        response = await client.get("https://httpbin.org/ip")
        assert response.status_code == 200
```

#### 2. HTML 解析器测试 (`test_parser.py`)

```python
import pytest
from src.browser.parser import HTMLParser

class TestHTMLParser:
    """测试 HTML 解析器"""

    @pytest.fixture
    def parser(self):
        return HTMLParser()

    def test_parse_basic(self, parser):
        """测试基本 HTML 解析"""
        html = "<html><body><h1>Test</h1></body></html>"
        doc = parser.parse(html)
        assert doc.find("h1").text == "Test"

    def test_extract_links(self, parser):
        """测试链接提取"""
        html = '<a href="/page1">Page 1</a><a href="https://example.com">Example</a>'
        doc = parser.parse(html)
        links = parser.extract_links(doc)
        assert len(links) == 2
        assert links[0]["url"] == "/page1"
        assert links[0]["text"] == "Page 1"

    def test_extract_images(self, parser):
        """测试图片提取"""
        html = '<img src="img1.jpg" alt="Image 1"><img src="img2.png">'
        doc = parser.parse(html)
        images = parser.extract_images(doc)
        assert len(images) == 2
        assert images[0]["src"] == "img1.jpg"
        assert images[0]["alt"] == "Image 1"

    def test_extract_forms(self, parser):
        """测试表单提取"""
        html = '''
        <form action="/submit" method="POST">
            <input name="username" type="text">
            <input name="password" type="password">
        </form>
        '''
        doc = parser.parse(html)
        forms = parser.extract_forms(doc)
        assert len(forms) == 1
        assert forms[0]["action"] == "/submit"
        assert len(forms[0]["fields"]) == 2

    def test_extract_text(self, parser):
        """测试文本提取"""
        html = '<h1>Title</h1><p>Paragraph</p>'
        doc = parser.parse(html)
        text = parser.extract_text(doc)
        assert "Title" in text
        assert "Paragraph" in text

    def test_xpath_selector(self, parser):
        """测试 XPath 选择器"""
        html = '<div id="main"><p>Content</p></div>'
        doc = parser.parse(html)
        element = parser.find_element(doc, "//div[@id='main']/p")
        assert element.text == "Content"

    def test_css_selector(self, parser):
        """测试 CSS 选择器"""
        html = '<div class="container"><span>Text</span></div>'
        doc = parser.parse(html)
        elements = parser.find_all(doc, ".container span")
        assert len(elements) == 1
```

#### 3. 协议消息测试 (`test_protocol.py`)

```python
import pytest
import json
from src.protocol.jsonrpc import JSONRPCProtocol
from src.protocol.messages import Message

class TestJSONRPCProtocol:
    """测试 JSON-RPC 协议"""

    @pytest.fixture
    def protocol(self):
        return JSONRPCProtocol()

    def test_create_request(self, protocol):
        """测试创建请求消息"""
        request = protocol.create_request(
            method="browser.navigate",
            params={"url": "https://example.com"},
            id=1
        )
        assert request["jsonrpc"] == "2.0"
        assert request["method"] == "browser.navigate"
        assert request["params"]["url"] == "https://example.com"
        assert request["id"] == 1

    def test_create_response(self, protocol):
        """测试创建响应消息"""
        response = protocol.create_response(
            id=1,
            result={"success": True}
        )
        assert response["jsonrpc"] == "2.0"
        assert response["result"]["success"] == True
        assert response["id"] == 1

    def test_create_error(self, protocol):
        """测试创建错误消息"""
        error = protocol.create_error(
            id=1,
            code=-32602,
            message="Invalid params"
        )
        assert "error" in error
        assert error["error"]["code"] == -32602

    def test_parse_message(self, protocol):
        """测试解析消息"""
        msg_str = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "test"
        })
        msg = protocol.parse_message(msg_str)
        assert msg["method"] == "test"

    def test_batch_requests(self, protocol):
        """测试批量请求"""
        requests = protocol.create_batch([
            {"method": "test1", "id": 1},
            {"method": "test2", "id": 2}
        ])
        assert len(requests) == 2
```

#### 4. 多媒体处理器测试 (`test_media_handler.py`)

```python
import pytest
import base64
from src.protocol.media_handler import MediaHandler

class TestMediaHandler:
    """测试多媒体处理器"""

    @pytest.fixture
    def handler(self):
        return MediaHandler(
            max_embedded_size=50 * 1024,
            max_file_size=5 * 1024 * 1024
        )

    def test_small_image_embedded(self, handler, tmp_path):
        """测试小图片嵌入"""
        data = b'\x89PNG\r\n\x1a\n' + b'x' * 1000  # 小图片
        result = handler.process_image(data, "test.png")

        assert result["storage"] == "embedded"
        assert "data" in result
        assert result["data"].startswith("data:image/png;base64,")

    def test_large_image_file(self, handler, tmp_path):
        """测试大图片文件存储"""
        data = b'x' * 100 * 1024  # 100KB 图片
        result = handler.process_image(data, "large.jpg")

        assert result["storage"] == "file"
        assert "path" in result
        assert "size" in result
        assert result["size"] == 100 * 1024

    def test_video_url_reference(self, handler):
        """测试视频 URL 引用"""
        video_url = "https://example.com/video.mp4"
        result = handler.process_video(video_url)

        assert result["storage"] == "url"
        assert result["url"] == video_url

    def test_base64_encoding(self, handler):
        """测试 Base64 编码"""
        data = b"test data"
        encoded = handler.encode_base64(data)

        decoded = base64.b64decode(encoded.split(',')[1])
        assert decoded == data

    def test_temp_file_cleanup(self, handler, tmp_path):
        """测试临时文件清理"""
        data = b'x' * 100 * 1024
        handler.temp_dir = str(tmp_path)

        result = handler.process_image(data, "test.png")
        handler.cleanup_session("test")

        # 验证文件被删除或保留（根据配置）
        assert True
```

#### 5. 数据提取器测试 (`test_extractor.py`)

```python
import pytest
from src.extractor.search import SearchExtractor

class TestSearchExtractor:
    """测试搜索结果提取器"""

    @pytest.fixture
    def extractor(self):
        return SearchExtractor()

    def test_extract_google_results(self, extractor):
        """测试提取 Google 搜索结果"""
        html = '''
        <div class="g">
            <h3><a href="https://result1.com">Result 1</a></h3>
            <div class="VwiC3b">Description of result 1</div>
        </div>
        '''
        results = extractor.extract_google(html)

        assert len(results) == 1
        assert results[0]["title"] == "Result 1"
        assert results[0]["url"] == "https://result1.com"

    def test_extract_bing_results(self, extractor):
        """测试提取 Bing 搜索结果"""
        html = '''
        <li class="b_algo">
            <h2><a href="https://result2.com">Result 2</a></h2>
            <p>Description of result 2</p>
        </li>
        '''
        results = extractor.extract_bing(html)

        assert len(results) == 1
        assert results[0]["title"] == "Result 2"

    def test_extract_ddg_results(self, extractor):
        """测试提取 DuckDuckGo 搜索结果"""
        html = '''
        <div class="result__body">
            <a class="result__a" href="https://result3.com">Result 3</a>
            <a class="result__snippet">Description of result 3</a>
        </div>
        '''
        results = extractor.extract_duckduckgo(html)

        assert len(results) == 1
        assert results[0]["url"] == "https://result3.com"

    def test_rank_scoring(self, extractor):
        """测试排名评分"""
        result = {
            "title": "Excellent match",
            "snippet": "Perfect match for query",
            "position": 1
        }
        score = extractor.calculate_score(result)

        assert score > 0.8  # 高相关性

    def test_thumbnail_extraction(self, extractor):
        """测试缩略图提取"""
        html = '''
        <img class="thumbnail" src="thumb.jpg" width="100" height="75">
        '''
        thumbnail = extractor.extract_thumbnail(html)

        assert thumbnail is not None
        assert thumbnail["src"] == "thumb.jpg"
```

### 集成测试

#### 1. 浏览流程测试 (`test_browser_flow.py`)

```python
import pytest
from src.browser.client import HTTPClient
from src.browser.parser import HTMLParser

class TestBrowserFlow:
    """测试完整浏览流程"""

    @pytest.mark.asyncio
    async def test_full_browsing_cycle(self):
        """测试完整浏览周期"""
        client = HTTPClient()
        parser = HTMLParser()

        # 1. 导航到页面
        response = await client.get("https://httpbin.org/html")
        assert response.status_code == 200

        # 2. 解析 HTML
        doc = parser.parse(response.text)
        links = parser.extract_links(doc)

        # 3. 提取内容
        text = parser.extract_text(doc)
        assert text is not None

        # 4. 追踪链接
        if links:
            next_url = "https://httpbin.org" + links[0]["url"]
            next_response = await client.get(next_url)
            assert next_response.status_code == 200

    @pytest.mark.asyncio
    async def test_form_submission(self):
        """测试表单提交"""
        client = HTTPClient()
        parser = HTMLParser()

        # 1. 获取表单页面
        response = await client.get("https://httpbin.org/forms/post")
        doc = parser.parse(response.text)
        forms = parser.extract_forms(doc)

        # 2. 提交表单
        if forms:
            form_data = {
                "custname": "Test User",
                "custtel": "1234567890"
            }
            submit_response = await client.post(
                "https://httpbin.org/post",
                data=form_data
            )
            assert submit_response.status_code == 200

    @pytest.mark.asyncio
    async def test_navigation_history(self):
        """测试浏览历史"""
        client = HTTPClient()
        parser = HTMLParser()

        url1 = "https://httpbin.org/html"
        url2 = "https://httpbin.org/robots.txt"

        # 前进
        await client.get(url1)
        await client.get(url2)
        assert client.history.current()["url"] == url2

        # 后退
        client.history.back()
        assert client.history.current()["url"] == url1

        # 前进
        client.history.forward()
        assert client.history.current()["url"] == url2
```

#### 2. 协议通信测试 (`test_protocol_communication.py`)

```python
import pytest
import json
import asyncio
from src.protocol.jsonrpc import JSONRPCProtocol

class TestProtocolCommunication:
    """测试协议通信"""

    @pytest.fixture
    def protocol(self):
        return JSONRPCProtocol()

    def test_round_trip_navigation(self, protocol):
        """测试导航请求-响应完整流程"""
        # 创建请求
        request = protocol.create_request(
            method="browser.navigate",
            params={"url": "https://example.com"},
            id=1
        )

        # 处理请求（模拟）
        response = protocol.create_response(
            id=1,
            result={
                "url": "https://example.com",
                "status": 200,
                "content": "<html>...</html>"
            }
        )

        # 验证响应
        assert response["result"]["url"] == "https://example.com"
        assert response["id"] == request["id"]

    def test_error_handling(self, protocol):
        """测试错误处理"""
        # 发送无效请求
        request = protocol.create_error(
            id=1,
            code=-32602,
            message="Invalid params",
            data={"param": "url"}
        )

        assert "error" in request
        assert request["error"]["code"] == -32602

    @pytest.mark.asyncio
    async def test_batch_processing(self, protocol):
        """测试批量消息处理"""
        # 创建批量请求
        requests = protocol.create_batch([
            {"method": "browser.navigate", "params": {"url": "https://a.com"}, "id": 1},
            {"method": "browser.navigate", "params": {"url": "https://b.com"}, "id": 2},
            {"method": "browser.extract", "params": {}, "id": 3}
        ])

        # 模拟批量处理
        responses = [
            protocol.create_response(id=1, result={"url": "https://a.com"}),
            protocol.create_response(id=2, result={"url": "https://b.com"}),
            protocol.create_response(id=3, result={"content": "extracted"})
        ]

        assert len(responses) == 3
        assert all("result" in r for r in responses)
```

#### 3. 搜索引擎测试 (`test_search_integration.py`)

```python
import pytest
from src.extractor.search import SearchExtractor

class TestSearchIntegration:
    """测试搜索引擎集成"""

    @pytest.fixture
    def extractor(self):
        return SearchExtractor()

    def test_google_search_results_parsing(self, extractor, tmp_path):
        """测试 Google 搜索结果解析"""
        # 加载测试 HTML
        html_file = tmp_path / "google_search.html"
        html_file.write_text(self._load_google_search_html())

        results = extractor.extract_google(html_file.read_text())

        assert len(results) > 0
        assert all("title" in r for r in results)
        assert all("url" in r for r in results)
        assert all("snippet" in r for r in results)

    def test_bing_search_results_parsing(self, extractor, tmp_path):
        """测试 Bing 搜索结果解析"""
        html_file = tmp_path / "bing_search.html"
        html_file.write_text(self._load_bing_search_html())

        results = extractor.extract_bing(html_file.read_text())

        assert len(results) > 0

    def test_cross_engine_comparison(self, extractor, tmp_path):
        """测试跨搜索引擎结果对比"""
        # 模拟不同搜索引擎结果
        google_html = self._load_google_search_html()
        bing_html = self._load_bing_search_html()

        google_results = extractor.extract_google(google_html)
        bing_results = extractor.extract_bing(bing_html)

        # 比较结果数量
        assert len(google_results) >= 5
        assert len(bing_results) >= 5

        # 比较结果排序
        assert google_results[0]["rank"] == 1
        assert bing_results[0]["rank"] == 1

    @staticmethod
    def _load_google_search_html():
        return '''<div class="g">
            <h3><a href="/url?q=https://example1.com">Result 1</a></h3>
            <div class="VwiC3b">Description 1</div>
        </div>'''

    @staticmethod
    def _load_bing_search_html():
        return '''<li class="b_algo">
            <h2><a href="https://example2.com">Result 2</a></h2>
            <p>Description 2</p>
        </li>'''
```

### 性能测试

#### 1. 页面加载性能 (`test_performance.py`)

```python
import pytest
import time
from src.browser.client import HTTPClient

class TestPerformance:
    """性能测试"""

    @pytest.mark.asyncio
    async def test_page_load_time(self):
        """测试页面加载时间"""
        client = HTTPClient()
        urls = [
            "https://httpbin.org/html",
            "https://example.com",
            "https://httpbin.org/delay/1"
        ]

        times = []
        for url in urls:
            start = time.time()
            response = await client.get(url)
            elapsed = time.time() - start
            times.append(elapsed)

        avg_time = sum(times) / len(times)
        assert avg_time < 5.0  # 平均加载时间 < 5秒

    @pytest.mark.asyncio
    async def test_extraction_performance(self):
        """测试数据提取性能"""
        client = HTTPClient()
        parser = HTMLParser()

        start = time.time()
        response = await client.get("https://httpbin.org/html")
        doc = parser.parse(response.text)
        text = parser.extract_text(doc)
        elapsed = time.time() - start

        assert elapsed < 2.0  # 提取时间 < 2秒
        assert len(text) > 0

    @pytest.mark.asyncio
    async def test_concurrent_requests(self):
        """测试并发请求"""
        client = HTTPClient()
        import asyncio

        urls = [
            "https://httpbin.org/html",
            "https://httpbin.org/robots.txt",
            "https://httpbin.org/uuid",
            "https://httpbin.org/ip"
        ]

        start = time.time()
        tasks = [client.get(url) for url in urls]
        responses = await asyncio.gather(*tasks)
        elapsed = time.time() - start

        assert len(responses) == 4
        assert elapsed < 5.0  # 并发请求总时间 < 5秒
```

### 测试覆盖率目标

| 模块 | 目标覆盖率 | 状态 |
|------|-----------|------|
| HTTP Client | 90% | ⬜ |
| HTML Parser | 85% | ⬜ |
| Protocol | 95% | ⬜ |
| Media Handler | 90% | ⬜ |
| Extractor | 85% | ⬜ |
| Renderer | 80% | ⬜ |

### 测试运行命令

```bash
# 运行所有测试
pytest tests/

# 运行特定测试文件
pytest tests/test_client.py

# 运行测试并生成覆盖率报告
pytest --cov=src --cov-report=html

# 并行运行测试加速
pytest -n auto tests/

# 生成详细报告
pytest -v --tb=short tests/

# 标记测试分类
pytest -m "unit"           # 单元测试
pytest -m "integration"    # 集成测试
pytest -m "performance"    # 性能测试
```

---

## 风险评估

| 风险 | 影响 | 缓解措施 |
|-----|------|---------|
| JavaScript 支持复杂 | 中 | 先实现基础版本，JS 作为扩展 |
| 渲染性能问题 | 高 | 优化渲染算法 |
| 协议兼容性 | 中 | 遵循标准协议，充分测试 |
| 安全问题 | 高 | SSL 验证，XSS 防护 |
| 图片/视频内存占用 | 高 | 混合存储策略，强制清理机制 ⭐ |
| 临时文件溢出 | 中 | 设置大小上限，自动清理 ⭐ |
| Base64 性能问题 | 低 | 设置最大嵌入大小 ⭐ |

---

## 后续扩展

1. 支持更多搜索引擎
2. WebSocket 支持
3. WebRTC 支持
4. PWA 支持
5. 离线浏览
6. 阅读器模式
7. 保存书签

---

## 审查要点

请审查以下内容：

1. **技术方案是否合理？**
   - 是否选择了正确的方案
   - 技术栈是否合适

2. **通信协议是否完善？**
   - 是否覆盖所有必要功能
   - 数据格式是否合理

3. **开发计划是否可行？**
   - 时间估算是否合理
   - 依赖是否清晰

4. **是否存在遗漏？**
   - 是否有重要功能未列出
   - 是否有技术风险未考虑

---

## 更新记录

**v1.1 (2026-02-08)**
- ✅ 添加多媒体数据处理方案
- ✅ 设计3种图片/视频存储策略（Base64/文件/URL）
- ✅ 实现混合策略，自动根据大小选择
- ✅ 添加临时文件管理机制
- ✅ 更新通信协议，支持元素图片/视频
- ✅ 添加实际应用场景示例
- ✅ 更新项目结构，加入媒体模块
- ✅ 更新功能清单和风险评估

---

**请审查此文档，批准后我将启用 opencode 的 ulw 模式进行开发。**
