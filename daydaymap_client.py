"""HTTPS adapter. All account, field and billing decisions stay with DayDayMap."""

import base64
import json
import logging
import time
import uuid

import httpx

from settings import Settings


LOGGER = logging.getLogger("daydaymap_mcp")
DEFAULT_FIELDS = "ip,port,domain,title,service,country,province,city"


class AdapterError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


class DayDayMapClient:
    def __init__(self, settings: Settings, transport=None):
        self.settings = settings
        # A client is shared, credentials are supplied on each individual request.
        # HTTPX does not retry by default, and redirects are intentionally disabled.
        self.http = httpx.AsyncClient(
            timeout=httpx.Timeout(settings.timeout_seconds, connect=10),
            follow_redirects=False,
            verify=True,
            transport=transport,
            limits=httpx.Limits(max_connections=20, max_keepalive_connections=10),
        )

    async def close(self):
        await self.http.aclose()

    async def search(
        self,
        api_key: str,
        keyword: str,
        page: int = 1,
        page_size: int = 10,
        fields: str = DEFAULT_FIELDS,
        exclude_fields: str = "",
    ) -> dict:
        if not api_key or not api_key.strip():
            raise AdapterError(401, "缺少 api-key，请在 MCP 客户端连接配置的 headers 中填写自己的 API Key")
        if any(ord(char) < 32 or ord(char) > 126 for char in api_key):
            raise AdapterError(400, "api-key 格式不正确")
        if not keyword.strip():
            raise AdapterError(400, "keyword 不能为空，请传明文查询语法")
        if type(page) is not int or type(page_size) is not int:
            raise AdapterError(400, "page 和 page_size 必须是整数")
        if not (1 <= page <= 10000 and 1 <= page_size <= 10000) or page * page_size > 10000:
            raise AdapterError(400, "page、page_size 必须为正整数，且 page * page_size 不得超过 10000")
        payload = {
            "keyword": base64.b64encode(keyword.encode("utf-8")).decode("ascii"),
            "page": page,
            "page_size": page_size,
            "fields": fields,
            "exclude_fields": exclude_fields,
        }
        request_id = uuid.uuid4().hex[:12]
        started = time.monotonic()
        received = 0
        status = None
        result_code = None
        LOGGER.info("search begin request_id=%s page=%s page_size=%s", request_id, page, page_size)
        try:
            async with self.http.stream(
                "POST",
                self.settings.base_url + "/api/v1/raymap/search/all",
                headers={"api-key": api_key.strip(), "Accept": "application/json"},
                json=payload,
            ) as response:
                status = response.status_code
                if 300 <= status < 400:
                    raise AdapterError(502, "DayDayMap 返回重定向，已终止请求；请检查服务根地址，不会自动重试")
                if status != 200:
                    raise AdapterError(502, f"DayDayMap HTTP 状态为 {status}，不会自动重试")
                content = bytearray()
                async for chunk in response.aiter_bytes(chunk_size=65536):
                    received += len(chunk)
                    if received > self.settings.max_response_bytes:
                        raise AdapterError(
                            413,
                            "结果超过本地响应大小限制，已停止接收；上游可能已扣分。请减少 page_size 或 fields，不会自动重试",
                        )
                    content.extend(chunk)
            try:
                result = json.loads(content)
            except (ValueError, UnicodeDecodeError):
                raise AdapterError(502, "DayDayMap 未返回有效 JSON，请检查接口或网关；不会自动重试") from None
            if not isinstance(result, dict) or not {"code", "msg", "data"}.issubset(result):
                raise AdapterError(502, "DayDayMap 返回结构不符合 code/msg/data 格式，不会自动重试")
            result_code = result["code"]
            return result
        except httpx.TimeoutException:
            raise AdapterError(
                504, "调用 DayDayMap 超时，上游可能已执行查询并扣分；结果未确认，不会自动重试"
            ) from None
        except httpx.RequestError:
            # Never include exception text: it can contain proxy credentials or URLs.
            raise AdapterError(
                502, "连接 DayDayMap 失败，请检查 DNS、网络代理及 HTTPS 证书；不会自动重试"
            ) from None
        finally:
            LOGGER.info(
                "search end request_id=%s http_status=%s code=%s bytes=%s elapsed_ms=%.0f",
                request_id, status, result_code, received, (time.monotonic() - started) * 1000,
            )
