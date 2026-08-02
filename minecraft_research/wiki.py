"""Minecraft Wiki 查询服务。"""

from __future__ import annotations

import html
import re
from collections.abc import Callable
from urllib.parse import quote

import aiohttp

from .constants import (
    MAX_CONTENT_CHARS,
    REQUEST_TIMEOUT_SECONDS,
    USER_AGENT,
    WIKI_ENDPOINTS,
)

WarningCallback = Callable[[str], None]


class MinecraftWikiService:
    """搜索并读取中文或英文 Minecraft Wiki 正文。"""

    def __init__(self, warning: WarningCallback | None = None) -> None:
        self._warning = warning

    def _warn(self, message: str) -> None:
        if self._warning is not None:
            self._warning(message)

    async def search(self, query: str, language: str = "zh") -> dict[str, object]:
        """搜索候选 Wiki 页面，但不把摘要作为正文证据。"""
        wiki = WIKI_ENDPOINTS.get(language.strip().lower())
        if wiki is None:
            return {
                "status": "error",
                "message": "language 只能是 zh 或 en。",
            }

        params = {
            "action": "query",
            "list": "search",
            "srsearch": query.strip(),
            "srlimit": 5,
            "format": "json",
            "formatversion": 2,
            "utf8": 1,
        }
        try:
            timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT_SECONDS)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(
                    wiki["api"],
                    params=params,
                    headers={"User-Agent": USER_AGENT},
                ) as response:
                    response.raise_for_status()
                    payload = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as exc:
            message = f"Minecraft Wiki 搜索失败: {exc}"
            self._warn(message)
            return {"status": "error", "message": message}

        results = []
        for item in payload.get("query", {}).get("search", []):
            title = str(item.get("title", "")).strip()
            if not title:
                continue
            snippet = html.unescape(
                re.sub(r"<[^>]+>", "", str(item.get("snippet", "")))
            ).strip()
            results.append(
                {
                    "title": title,
                    "url": f"{wiki['base']}{quote(title.replace(' ', '_'))}",
                    "snippet": snippet,
                }
            )

        return {
            "status": "ok",
            "source": wiki["name"],
            "source_type": "community_wiki_not_mojang_official",
            "query": query,
            "results": results,
            "required_next_step": (
                "选择最匹配的页面标题，并调用 minecraft_wiki_read。"
                "禁止仅根据本搜索结果回答。"
            ),
        }

    async def read(self, title: str, language: str = "zh") -> dict[str, object]:
        """读取指定 Wiki 页面的纯文本正文。"""
        wiki = WIKI_ENDPOINTS.get(language.strip().lower())
        if wiki is None:
            return {
                "status": "error",
                "message": "language 只能是 zh 或 en。",
            }

        params = {
            "action": "query",
            "prop": "extracts|info",
            "titles": title.strip(),
            "redirects": 1,
            "explaintext": 1,
            "inprop": "url",
            "format": "json",
            "formatversion": 2,
            "utf8": 1,
        }
        try:
            timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT_SECONDS)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(
                    wiki["api"],
                    params=params,
                    headers={"User-Agent": USER_AGENT},
                ) as response:
                    response.raise_for_status()
                    payload = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as exc:
            message = f"Minecraft Wiki 正文读取失败: {exc}"
            self._warn(message)
            return {"status": "error", "message": message}

        pages = payload.get("query", {}).get("pages", [])
        if not pages or pages[0].get("missing"):
            return {
                "status": "not_found",
                "message": "没有找到该 Minecraft Wiki 页面。",
            }

        page = pages[0]
        content = str(page.get("extract", "")).strip()
        if not content:
            return {
                "status": "no_content",
                "page_title": page.get("title", title),
                "message": "页面存在，但没有读取到可用正文。",
            }

        truncated = len(content) > MAX_CONTENT_CHARS
        if truncated:
            content = content[:MAX_CONTENT_CHARS]

        page_title = str(page.get("title", title))
        page_url = str(
            page.get(
                "fullurl",
                f"{wiki['base']}{quote(page_title.replace(' ', '_'))}",
            )
        )
        return {
            "status": "ok",
            "source": wiki["name"],
            "source_type": "community_wiki_not_mojang_official",
            "page_title": page_title,
            "url": page_url,
            "last_revision_id": page.get("lastrevid"),
            "content": content,
            "truncated": truncated,
            "evidence_rule": (
                "只能陈述 content 明确支持的事实。"
                "若 content 未出现用户所问结论，必须继续检索或明确无法确认；"
                "不得根据常识、页面标题或网址补全。"
            ),
        }
