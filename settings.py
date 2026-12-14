"""Configuration for the standalone local MCP adapter (Python 3.11+)."""

import os
from dataclasses import dataclass
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Settings:
    host: str = "127.0.0.1"
    port: int = 8765
    base_url: str = "https://www.daydaymap.com"
    timeout_seconds: float = 90
    max_response_bytes: int = 8 * 1024 * 1024

    def __post_init__(self):
        parsed = urlsplit(self.base_url)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
            or parsed.path not in ("", "/")
        ):
            raise ValueError("DAYDAYMAP_BASE_URL 必须是 HTTPS 站点根地址，例如 https://www.daydaymap.com")
        if self.host not in ("127.0.0.1", "localhost", "::1"):
            raise ValueError("本地流程验证服务仅支持监听回环地址；K8s 对外部署时需另行配置入口和认证")
        if not 1 <= self.port <= 65535:
            raise ValueError("MCP_PORT 必须在 1~65535 之间")
        if self.timeout_seconds <= 0 or self.max_response_bytes <= 0:
            raise ValueError("超时与响应大小限制必须大于 0")

    @classmethod
    def from_env(cls):
        return cls(
            host=os.getenv("MCP_HOST", "127.0.0.1"),
            port=int(os.getenv("MCP_PORT", "8765")),
            base_url=os.getenv("DAYDAYMAP_BASE_URL", "https://www.daydaymap.com").rstrip("/"),
            timeout_seconds=float(os.getenv("DAYDAYMAP_TIMEOUT_SECONDS", "90")),
            max_response_bytes=int(os.getenv("DAYDAYMAP_MAX_RESPONSE_BYTES", "8388608")),
        )
