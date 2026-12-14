# DayDayMap MCP

让支持 MCP 的客户端通过 `search_assets` 查询 [DayDayMap](https://www.daydaymap.com) 资产数据。仅用于授权范围内的资产管理。需要 Python 3.11 或更高版本和你自己的 DayDayMap API Key。

## 快速接入（stdio）

1. 下载并解压本仓库，在项目目录执行 `python install.py`。macOS / Linux 可用 `python3 install.py`。
2. 将生成的 `mcp-config.json` 中的 `daydaymap` 配置合并到客户端的 `mcpServers`，在客户端将 `YOUR_DAYDAYMAP_API_KEY` 替换为你的 Key。
3. 重启客户端，确认工具列表出现 `search_assets`。客户端会自动启动服务。

安装脚本会创建独立的虚拟环境，已有的配置文件会保留。请勿提交含有 Key 的配置文件，也不要把 Key 发到对话里。

## 本地 HTTP（可选）

安装后执行 `.venv\Scripts\python.exe server.py`（Windows）或 `.venv/bin/python server.py`（macOS / Linux）。在客户端选择 Streamable HTTP，地址填 `http://127.0.0.1:8765/mcp`，在请求头 `api-key` 中填写自己的 Key。

服务在本机运行。工具发现不扣积分，实际查询按 DayDayMap 账号权限和积分规则计费。超时后请先核对积分再决定是否重试。
