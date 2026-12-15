# DayDayMap MCP · 资产测绘

在 AI 客户端中查询你有权管理的网络资产。DayDayMap MCP 在本机运行，查询时通过 HTTPS 访问 [DayDayMap](https://www.daydaymap.com)，使用你自己的账号权限和积分。

[版本下载](https://github.com/daydaymap-ai/daydaymap.ai/releases/latest) · [更新记录](CHANGELOG.md) · [连接检查](#如何确认接入成功) · [常见问题](#常见问题)

## 选择安装方式

支持 MCPB 0.4 和 UV 的客户端可以直接导入扩展。其他支持本地 STDIO 的客户端请选源码包，需要 Python 3.11 或更高版本。

| 使用的客户端 | 下载 v1.0.0 | 接入方式 |
| --- | --- | --- |
| Claude Desktop 等支持 MCPB 0.4 和 UV 的客户端 | [下载 .mcpb 安装包](https://github.com/daydaymap-ai/daydaymap.ai/releases/download/v1.0.0/daydaymap-mcp-1.0.0.mcpb) | 导入扩展，填写 Key |
| 其他支持本地 MCP（STDIO）的智能体 | [下载 ZIP](https://github.com/daydaymap-ai/daydaymap.ai/archive/refs/tags/v1.0.0.zip) | [导入 JSON 或手动配置](#其他智能体导入方案) |

准备好自己的 **DayDayMap API Key**。首次安装需要联网。请只在客户端的本地设置中填写 Key，不要发到对话、截图或 GitHub Issue 中。

## Claude Desktop

1. 下载上面的 `.mcpb` 文件，**无需解压**。
2. 打开「设置 → 桌面应用 → 扩展 → 管理 → 高级设置 → 安装扩展」，选择下载的文件。
3. 在 **DayDayMap API Key** 输入框填写自己的 Key，保存并启用。

## 其他智能体导入方案

打开智能体的 **MCP 服务器** 设置，查看它支持哪种配置方式。能导入 `mcpServers` 格式的 JSON 就选方式一，能填写命令和参数就选方式二。**两种方式任选一种。**

> 如果界面只能填写服务器 URL，请先确认是否有「本地服务」或「STDIO」选项。仅支持远程 URL 的智能体无法直接使用这份本地配置。

### 本地安装（只需一次）

1. 安装 [Python](https://www.python.org/downloads/) 3.11 或更高版本。
2. 将 ZIP 解压到准备长期保留的目录，进入包含 `install.py` 的文件夹。Windows 用户可以在文件夹地址栏输入 `powershell` 并按回车。
3. 在终端执行 `python install.py`（macOS / Linux 用 `python3 install.py`）。

安装完成后，文件夹里会生成 **`mcp-config.json`**，其中已填好本机路径。同一台电脑上的多个智能体可以共用这份安装目录。配置完成后，智能体会自动启动服务。

### 方式一：导入 JSON 配置

- **首次配置**　在智能体的 MCP 设置中选择「导入配置」，打开 `mcp-config.json`。如果只有 JSON 编辑框，直接粘贴文件内容。
- **已有其他服务**　打开 JSON 编辑框，只将文件中 `mcpServers` 下的 `daydaymap` 项添加到现有的 `mcpServers` 中，保留其他服务。

导入后，在智能体的本地配置中将 `YOUR_DAYDAYMAP_API_KEY` 替换为自己的 Key，保存并启用 `daydaymap`。

**以 WorkBuddy 为例**，打开「插件 → MCP 服务器 → 配置 MCP」，在 JSON 编辑框中按上面的步骤配置。

### 方式二：手动配置 STDIO

选择「添加 MCP 服务器」，将连接方式设为 **STDIO（本地进程）**。打开 `mcp-config.json`，按下表填写并保存。

| 设置项 | 填写内容 |
| --- | --- |
| 名称 | `daydaymap` |
| 命令（Command） | 从 `mcp-config.json` 复制 `command` 对应的 Python 路径 |
| 参数（Args） | 将 `args` 中的 `launch_stdio.py` 完整路径作为一个参数，无需复制方括号和引号 |
| 环境变量 `DAYDAYMAP_API_KEY` | 自己的 DayDayMap API Key |
| 环境变量 `PYTHONIOENCODING` | `utf-8` |

**以 Codex 为例**，打开「设置 → MCP 服务器 → 添加服务器」，选择 STDIO，按表格填写后重启客户端或扩展。

<details>
<summary>Codex CLI 用户可展开查看 TOML 配置示例</summary>

如果已在图形界面配置，无需重复添加。使用命令行时，可以在用户目录的 `.codex/config.toml` 中添加以下配置。下面是 Windows 示例，请替换两处路径和 `YOUR_DAYDAYMAP_API_KEY`。

```toml
[mcp_servers.daydaymap]
command = 'C:\Tools\daydaymap.ai-1.0.0\.venv\Scripts\python.exe'
args = ['C:\Tools\daydaymap.ai-1.0.0\launch_stdio.py']
env = { DAYDAYMAP_API_KEY = 'YOUR_DAYDAYMAP_API_KEY', PYTHONIOENCODING = 'utf-8' }
```

</details>

## 如何确认接入成功

在客户端的 MCP 工具列表中看到 `search_assets`，说明服务已连接。Codex CLI 用户可以在会话里输入 `/mcp` 查看。查看工具列表不扣积分，实际查询时才会校验 Key。

## 常见问题

- **找不到工具**　确认服务已启用。使用本地 STDIO 时，还要检查安装目录是否被移动，以及 Python 和 `launch_stdio.py` 的路径是否正确。
- **Windows 路径怎么填？**　复制整段 JSON 时保留双反斜杠 `\\`。手动填写命令、参数或上面 TOML 的单引号内路径时，使用单个 `\`。
- **提示缺少 Key**　确认已在客户端保存扩展配置或环境变量 `DAYDAYMAP_API_KEY`，然后重新连接。
- **查询超时**　请先核对账号积分消耗，再决定是否重试，避免重复扣费。

[全部版本](https://github.com/daydaymap-ai/daydaymap.ai/releases) · [Claude Desktop 文档](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop) · [WorkBuddy 文档](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/MCP-Guide) · [Codex 文档](https://developers.openai.com/codex/mcp/)
