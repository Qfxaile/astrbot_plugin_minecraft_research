"""模组与整合包官方资料读取服务。"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Set
from urllib.parse import urlparse

import aiohttp

from .constants import (
    MAX_CONTENT_CHARS,
    MAX_DOWNLOAD_BYTES,
    REQUEST_TIMEOUT_SECONDS,
    USER_AGENT,
)
from .html_text import extract_visible_text

WarningCallback = Callable[[str], None]
SUPPORTED_TEXT_MEDIA_TYPES = (
    "application/json",
    "text/markdown",
    "text/plain",
    "text/x-markdown",
)


def normalize_allowed_domains(domains: Iterable[object]) -> frozenset[str]:
    """规范化管理员配置的域名白名单。"""
    return frozenset(
        str(domain).strip().lower().rstrip(".")
        for domain in domains
        if str(domain).strip()
    )


def is_allowed_hostname(hostname: str, allowed_domains: Set[str]) -> bool:
    """判断主机名是否精确匹配白名单域名或其子域名。"""
    normalized_hostname = hostname.lower().rstrip(".")
    return any(
        normalized_hostname == domain or normalized_hostname.endswith(f".{domain}")
        for domain in allowed_domains
    )


class OfficialPageService:
    """校验来源白名单并读取官方资料正文。"""

    def __init__(self, warning: WarningCallback | None = None) -> None:
        self._warning = warning

    def _warn(self, message: str) -> None:
        if self._warning is not None:
            self._warning(message)

    async def read(
        self,
        url: str,
        allowed_domains: Iterable[object],
    ) -> dict[str, object]:
        """读取通过 HTTPS 和域名白名单校验的页面正文。"""
        normalized_domains = normalize_allowed_domains(allowed_domains)
        parsed = urlparse(url.strip())
        hostname = (parsed.hostname or "").lower().rstrip(".")
        if parsed.scheme != "https" or not hostname:
            return {
                "status": "blocked",
                "message": "只允许读取有效的 HTTPS 官方资料网址。",
            }
        if hostname == "localhost" or hostname.endswith(".local"):
            return {
                "status": "blocked",
                "message": "禁止读取本地或内网地址。",
            }
        if not is_allowed_hostname(hostname, normalized_domains):
            return {
                "status": "blocked",
                "message": (
                    f"域名 {hostname} 不在插件白名单中。"
                    "请先确认它由模组或整合包官方项目页链接，"
                    "再由管理员加入 allowed_domains。"
                ),
            }

        try:
            timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT_SECONDS)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(
                    url,
                    headers={"User-Agent": USER_AGENT},
                    allow_redirects=True,
                ) as response:
                    response.raise_for_status()
                    final_url = str(response.url)
                    final_hostname = (response.url.host or "").lower().rstrip(".")
                    if not is_allowed_hostname(final_hostname, normalized_domains):
                        return {
                            "status": "blocked",
                            "message": (
                                f"页面跳转到了白名单以外的域名：{final_hostname}"
                            ),
                        }

                    content_type = response.headers.get("Content-Type", "").lower()
                    body = bytearray()
                    download_truncated = False
                    async for chunk in response.content.iter_chunked(65536):
                        body.extend(chunk)
                        if len(body) > MAX_DOWNLOAD_BYTES:
                            del body[MAX_DOWNLOAD_BYTES:]
                            download_truncated = True
                            break
                    charset = response.charset or "utf-8"
                    raw_text = body.decode(charset, errors="replace")
        except (aiohttp.ClientError, TimeoutError, UnicodeError) as exc:
            message = f"官方页面读取失败: {exc}"
            self._warn(f"Minecraft {message}")
            return {"status": "error", "message": message}

        if "text/html" in content_type:
            try:
                content = extract_visible_text(raw_text)
            except Exception as exc:
                message = f"官方页面 HTML 解析失败: {exc}"
                self._warn(f"Minecraft {message}")
                return {"status": "error", "message": message}
        elif any(
            media_type in content_type for media_type in SUPPORTED_TEXT_MEDIA_TYPES
        ):
            content = raw_text.strip()
        else:
            return {
                "status": "unsupported",
                "url": final_url,
                "message": f"不支持的页面类型: {content_type or 'unknown'}",
            }

        if not content:
            return {
                "status": "no_content",
                "url": final_url,
                "message": "页面可访问，但没有提取到可读正文。",
            }

        content_truncated = len(content) > MAX_CONTENT_CHARS
        if content_truncated:
            content = content[:MAX_CONTENT_CHARS]
        return {
            "status": "ok",
            "url": final_url,
            "content_type": content_type,
            "content": content,
            "truncated": download_truncated or content_truncated,
            "provenance_rule": (
                "仅当该网址由模组或整合包官方项目页直接链接时，"
                "才能将此正文视为官方资料。"
            ),
            "evidence_rule": (
                "只能陈述 content 明确支持的事实。"
                "若正文未出现用户所问结论，必须继续检索或明确无法确认。"
            ),
        }
