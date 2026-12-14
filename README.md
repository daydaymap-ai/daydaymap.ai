# DayDayMap MCP

在 AI 客户端中使用 `search_assets` 查询你有权管理的资产。服务在本机运行，查询请求会发送到 [DayDayMap](https://www.daydaymap.com)，按你自己的账号权限和积分规则执行。

| 使用的客户端 | 下载 v1.0.0 | 接入方式 |
| --- | --- | --- |
| Claude Desktop 等支持 MCPB 0.4 和 UV 的客户端 | [下载 .mcpb 安装包](https://github.com/daydaymap-ai/daydaymap.ai/releases/download/v1.0.0/daydaymap-mcp-1.0.0.mcpb) | 导入扩展，填写 Key |
| WorkBuddy、Codex | [下载 ZIP](https://github.com/daydaymap-ai/daydaymap.ai/archive/refs/tags/v1.0.0.zip) | 本地安装一次，再按下方说明配置 |

准备好自己的 **DayDayMap API Key**。首次安装需要联网。请只在客户端的本地设置中填写 Key，不要发到对话、截图或 GitHub Issue 中。

## Claude Desktop

1. 下载上面的 `.mcpb` 文件，**无需解压**。
2. 打开「设置 → 桌面应用 → 扩展 → 管理 → 高级设置 → 安装扩展」，选择下载的文件。
3. 在 **DayDayMap API Key** 输入框填写自己的 Key，保存并启用。

## WorkBuddy 和 Codex

### 先安装一次

1. 安装 [Python](https://www.python.org/downloads/) 3.11 或更高版本。
2. 将 ZIP 解压到准备长期保留的目录，进入包含 `install.py` 的文件夹。Windows 用户可以在文件夹地址栏输入 `powershell` 并按回车。
3. 在终端执行 `python install.py`（macOS / Linux 用 `python3 install.py`）。

安装完成后会生成 `mcp-config.json`，其中已填好本机路径。两个客户端可以共用这份安装目录，由客户端自动启动服务，无需手动运行 `server.py`。

### WorkBuddy

1. 打开「插件 → MCP 服务器 → 配置 MCP」。
2. 打开安装时生成的 `mcp-config.json`。首次配置可复制文件全部内容到 WorkBuddy。已有其他服务时，只把 `mcpServers` 下的 `daydaymap` 项合并进去，保留原有服务。
3. 在 WorkBuddy 配置里将 `YOUR_DAYDAYMAP_API_KEY` 替换为自己的 Key，保存并确认连接状态变为绿色。

### Codex

在「设置 → MCP 服务器 → 添加服务器」中选择 **STDIO**，按下表填写，保存后重启客户端或扩展。

| 设置项 | 填写内容 |
| --- | --- |
| 名称 | `daydaymap` |
| 命令（Command） | 从 `mcp-config.json` 复制 `command` 对应的 Python 路径 |
| 参数（Args） | 将 `args` 中的 `launch_stdio.py` 完整路径作为一个参数 |
| 环境变量（Env） | `DAYDAYMAP_API_KEY` 填自己的 Key，`PYTHONIOENCODING` 填 `utf-8` |

如果使用 Codex CLI，也可以在用户目录的 `.codex/config.toml` 中添加以下配置。下面是 Windows 示例，请替换两处路径和 `YOUR_DAYDAYMAP_API_KEY`。**两种方式选一种即可。**

```toml
[mcp_servers.daydaymap]
command = 'C:\Tools\daydaymap.ai-1.0.0\.venv\Scripts\python.exe'
args = ['C:\Tools\daydaymap.ai-1.0.0\launch_stdio.py']
env = { DAYDAYMAP_API_KEY = 'YOUR_DAYDAYMAP_API_KEY', PYTHONIOENCODING = 'utf-8' }
```

## 如何确认接入成功

在客户端的 MCP 工具列表中看到 `search_assets`，说明服务已连接。Codex CLI 用户可以在会话里输入 `/mcp` 查看。查看工具列表不扣积分，实际查询时才会校验 Key。

## 常见问题

- **找不到工具**　确认服务已启用。WorkBuddy 和 Codex 用户还要检查安装目录是否被移动，以及 Python 和 `launch_stdio.py` 的路径是否正确。
- **Windows 路径怎么填？**　复制整段 JSON 到 WorkBuddy 时保留双反斜杠 `\\`。填入 Codex 图形界面或上面 TOML 的单引号内时，使用单个 `\`。
- **提示缺少 Key**　确认已在客户端保存扩展配置或环境变量 `DAYDAYMAP_API_KEY`，然后重新连接。
- **查询超时**　请先核对账号积分消耗，再决定是否重试，避免重复扣费。

[全部版本](https://github.com/daydaymap-ai/daydaymap.ai/releases) · [Claude Desktop 文档](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop) · [WorkBuddy 文档](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/MCP-Guide) · [Codex 文档](https://developers.openai.com/codex/mcp/)
