"""Local MCP adapter supporting Streamable HTTP and agent-managed stdio."""

import argparse
import json
import logging
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from mcp.types import CallToolResult, TextContent, ToolAnnotations
from pydantic import Field
from starlette.requests import Request
from starlette.responses import JSONResponse

from daydaymap_client import AdapterError, DEFAULT_FIELDS, DayDayMapClient
from settings import Settings


def tool_result(payload: dict, error: bool = False) -> CallToolResult:
    return CallToolResult(
        structuredContent=payload,
        content=[TextContent(type="text", text=json.dumps(payload, ensure_ascii=False))],
        isError=error,
    )


def create_server(
    settings: Settings | None = None, transport=None, *,
    mode: str = "streamable-http", stdio_api_key: str | None = None,
) -> FastMCP:
    if mode not in ("stdio", "streamable-http"):
        raise ValueError("Unsupported MCP transport")
    settings = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(_server):
        client = DayDayMapClient(settings, transport=transport)
        try:
            yield {"daydaymap_client": client}
        finally:
            await client.close()

    mcp = FastMCP(
        "DayDayMap",
        instructions=(
            "DayDayMap 资产检索。search_assets 接收明文查询语法。查询会按平台现有规则消耗当前用户积分，"
            "会员字段权限及脱敏由 DayDayMap 决定。先选择必要字段和少量结果，不要自动翻页或重试失败查询。"
        ),
        host=settings.host,
        port=settings.port,
        streamable_http_path="/mcp",
        stateless_http=True,
        json_response=True,
        lifespan=lifespan,
    )

    @mcp.custom_route("/health", methods=["GET"])
    async def health(_request: Request):
        # Liveness only; no remote query and no account/credit consumption.
        return JSONResponse({"status": "ok", "service": "daydaymap-mcp"})

    @mcp.tool(
        name="search_assets",
        annotations=ToolAnnotations(
            readOnlyHint=False,  # Search consumes credits despite not modifying assets.
            destructiveHint=False,
            idempotentHint=False,
            openWorldHint=True,
        ),
        structured_output=False,
    )
    async def search_assets(
        ctx: Context,
        keyword: Annotated[str, Field(min_length=1, description='明文查询语法；不要 Base64 编码')],
        page: Annotated[int, Field(ge=1, le=10000, strict=True)] = 1,
        page_size: Annotated[int, Field(ge=1, le=10000, strict=True)] = 10,
        fields: Annotated[str, Field(description="逗号分隔的返回字段；显式传空字符串时沿用 API 的全部有权限字段")] = DEFAULT_FIELDS,
        exclude_fields: Annotated[str, Field(description="逗号分隔的排除字段；优先级沿用原 API")] = "",
    ) -> CallToolResult:
        """检索 DayDayMap 网络资产，调用线上 /search/all，会按用户积分规则扣分。

        API Key 由客户端连接配置提供，不能在工具参数里填写。
        page * page_size 不得超过 10000。Plus 专属字段由上游校验，默认只取常用字段。
        返回保留原 API 的 code、msg、data，非 200 业务码标为工具错误。
        超时或接收大结果失败时可能已扣分，请勿自动重试或自动翻页。
        """
        current_request = ctx.request_context.request
        # Even if hosted via HTTP accidentally, never fall back to a process key.
        if current_request is not None:
            api_key = current_request.headers.get("api-key", "")
        elif mode == "stdio":
            api_key = stdio_api_key or ""
        else:
            api_key = ""
        if not api_key.strip():
            location = "env.DAYDAYMAP_API_KEY" if mode == "stdio" and current_request is None else "headers.api-key"
            return tool_result({
                "code": 401, "msg": f"缺少 API Key，请在智能体的 MCP 连接配置 {location} 中填写自己的 API Key", "data": {},
            }, error=True)
        client = ctx.request_context.lifespan_context["daydaymap_client"]
        try:
            payload = await client.search(api_key, keyword, page, page_size, fields, exclude_fields)
        except AdapterError as exc:
            return tool_result({"code": exc.code, "msg": str(exc), "data": {}}, error=True)
        return tool_result(payload, error=payload["code"] != 200)

    return mcp


def main(default_transport: str = "streamable-http"):
    parser = argparse.ArgumentParser(description="DayDayMap MCP: stdio / Streamable HTTP")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default=default_transport)
    args = parser.parse_args()
    load_dotenv(Path(__file__).with_name(".env"), encoding="utf-8")
    logging.basicConfig(level=logging.INFO, stream=sys.stderr,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    settings = Settings.from_env()
    if args.transport == "streamable-http":
        logging.getLogger("daydaymap_mcp").info(
            "Starting local MCP at http://%s:%s/mcp; upstream=%s",
            settings.host, settings.port, settings.base_url,
        )
    create_server(settings, mode=args.transport,
                  stdio_api_key=os.getenv("DAYDAYMAP_API_KEY") if args.transport == "stdio" else None).run(
        transport=args.transport,
    )


if __name__ == "__main__":
    main()
