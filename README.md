# Mac 端文献下载

通过校园/机构网络批量下载学术论文全文的工具集。配合 [Kimi WebBridge](https://www.kimi.com/features/webbridge) 浏览器插件，利用真实 Chrome 浏览器的认证 Cookie 绕过出版商的 Cloudflare 防护和 JS 挑战。

## 功能

- **网页全文提取** — 打开论文网页，提取正文文字保存为 `.txt`（适用所有出版商，最可靠）
- **PDF 直接下载** — 对 Wiley 等支持同源 fetch 的出版商，直接下载 PDF
- **出版商智能路由** — 根据 DOI 前缀自动选择最优策略

## 安装

```bash
# 安装到 WorkBuddy 用户技能目录
cp -r paper-downloader ~/.workbuddy/skills/
```

## 前置条件

- [Kimi Desktop App](https://www.kimi.com/)（含 WebBridge 守护进程）
- Kimi WebBridge Chrome 扩展已安装并连接
- 浏览器需已通过校园/机构网络认证（IP 或 Shibboleth）
- Python 3.12+（服务端接收文件用）

## 使用

### 1. 启动接收服务器

```bash
python3 scripts/server.py
# → 监听 http://127.0.0.1:8765
```

### 2. 准备论文列表 CSV

| PMID | DOI | title | score | status |
|------|-----|-------|-------|--------|
| 12345678 | 10.1002/xxx | Paper Title | 5 | unpaywall_no_oa |

### 3. 运行提取

```bash
python3 scripts/extract_text.py papers.csv ./output/
```

脚本会自动：
- 按 DOI 前缀识别出版商
- 通过 Kimi WebBridge 导航到论文页面
- 提取正文或下载 PDF
- 保存到指定目录

## 策略对照

| DOI 前缀 | 出版商 | 策略 |
|----------|--------|------|
| 10.1002, 10.1111 | Wiley | 同源 fetch PDF |
| 10.1016, 10.1053 | Elsevier | 网页文本提取 |
| 10.1158 | AACR | 导航 + 查找 PDF 链接 |
| 10.1007 | Springer | 直接 PDF URL |
| 10.1021 | ACS | 直接 PDF URL |
| 10.1080 | Taylor & Francis | 直接 PDF URL |
| 10.1038 | Nature | 直接 PDF URL |
| 其他 | 通用 | DOI 导航 + 兜底文本提取 |

## 架构

```
Kimi WebBridge (真实 Chrome)         本地 Python 服务
      │                                    │
      ├─ navigate(DOI) ──────────────────→ │
      ├─ evaluate(JS) ← 提取页面文本       │
      ├─ fetch(PDF) ← 同源下载             │
      └─ POST /save ──→ base64 PDF ──────→ server.py → 保存 .pdf
                         text ────────────→ extract_text.py → 保存 .txt
```

## 踩坑记录

| 问题 | 原因 | 解决 |
|------|------|------|
| Python requests 返回 403 | Cloudflare 检测非浏览器 UA | 用 Kimi WebBridge 浏览器发送请求 |
| Elsevier pdfft fetch 返回 HTML | ScienceDirect JS 挑战 | 改为网页文本提取 |
| 无法点击 Chrome PDF 查看器按钮 | chrome-extension 页面禁止脚本 | 开启 Chrome "下载 PDF" 设置 |
| 大 PDF base64 编码栈溢出 | String.fromCharCode 参数过多 | 用 FileReader.readAsDataURL |
| Python 3.13 import cgi 失败 | cgi 模块已移除 | 用 JSON + base64 替代 multipart |

## License

MIT
