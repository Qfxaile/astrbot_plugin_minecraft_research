from __future__ import annotations

import json

import astrbot.api.message_components as Comp
from astrbot.api import AstrBotConfig, ToolSet, llm_tool, logger
from astrbot.api.event import AstrMessageEvent, ResultContentType, filter
from astrbot.api.provider import ProviderRequest
from astrbot.api.star import Context, Star

from .minecraft_research.access import is_group_enabled
from .minecraft_research.official_pages import OfficialPageService
from .minecraft_research.plain_text import remove_common_markdown
from .minecraft_research.prompts import (
    PLUGIN_PROMPT_MARKER,
    PLUGIN_TOOL_NAMES,
    XIAOXIAXIA_SYSTEM_PROMPT,
)
from .minecraft_research.wiki import MinecraftWikiService


class MinecraftResearchPlugin(Star):
    """将 Minecraft 资料检索核心能力接入 AstrBot。"""

    def __init__(self, context: Context, config: AstrBotConfig):
        super().__init__(context)
        self.config = config
        self._wiki_service = MinecraftWikiService(warning=logger.warning)
        self._official_page_service = OfficialPageService(warning=logger.warning)

    @staticmethod
    def _to_json(payload: dict[str, object]) -> str:
        return json.dumps(payload, ensure_ascii=False)

    @classmethod
    def _blocked_result(cls) -> str:
        return cls._to_json(
            {
                "status": "blocked",
                "message": "当前群未在插件的 enabled_group_ids 中启用。",
            }
        )

    def _is_enabled_group(self, event: AstrMessageEvent) -> bool:
        """检查插件是否应影响当前群组。"""
        return is_group_enabled(
            event.get_group_id(),
            self.config.get("enabled_group_ids", []),
        )

    @filter.on_llm_request()
    async def apply_minecraft_assistant(
        self,
        event: AstrMessageEvent,
        req: ProviderRequest,
    ) -> None:
        """为已配置群组注入助手提示词和工具。

        Args:
            event: 当前 AstrBot 消息事件。
            req: 可变的 LLM 请求。
        """
        if not self._is_enabled_group(event):
            if req.func_tool is not None:
                for tool_name in PLUGIN_TOOL_NAMES:
                    req.func_tool.remove_tool(tool_name)
            return

        if PLUGIN_PROMPT_MARKER not in (req.system_prompt or ""):
            req.system_prompt = (
                f"{req.system_prompt or ''}\n\n{XIAOXIAXIA_SYSTEM_PROMPT}"
            ).strip()

        if req.func_tool is None:
            req.func_tool = ToolSet()
        tool_manager = self.context.get_llm_tool_manager()
        for tool_name in PLUGIN_TOOL_NAMES:
            tool = tool_manager.get_func(tool_name)
            if tool is not None:
                req.func_tool.add_tool(tool)

    @filter.on_decorating_result()
    async def enforce_qq_plain_text(self, event: AstrMessageEvent) -> None:
        """移除目标群 LLM 回复中的常见 Markdown 语法。

        Args:
            event: 当前 AstrBot 消息事件。
        """
        if not self._is_enabled_group(event) or not self.config.get(
            "enforce_plain_text", True
        ):
            return

        result = event.get_result()
        if result is None or result.result_content_type not in {
            ResultContentType.LLM_RESULT,
            ResultContentType.STREAMING_FINISH,
        }:
            return

        result.use_markdown(False)
        for component in result.chain:
            if isinstance(component, Comp.Plain):
                component.text = remove_common_markdown(component.text)

    @llm_tool("minecraft_wiki_search")
    async def minecraft_wiki_search(
        self,
        event: AstrMessageEvent,
        query: str,
        language: str = "zh",
    ) -> str:
        """搜索 Minecraft Wiki 页面，但不提供可直接作答的完整证据。

        Args:
            query(string): 要搜索的原版 Minecraft 主题、物品或机制。
            language(string): Wiki 语言，只能填写 zh 或 en，默认 zh。

        Returns:
            string: 包含候选页面标题、网址和摘要的 JSON 字符串。
        """
        if not self._is_enabled_group(event):
            return self._blocked_result()
        return self._to_json(await self._wiki_service.search(query, language))

    @llm_tool("minecraft_official_page_read")
    async def minecraft_official_page_read(
        self,
        event: AstrMessageEvent,
        url: str,
    ) -> str:
        """读取已确认来源的模组或整合包官方资料正文。

        Args:
            url(string): 官方项目页直接链接的 HTTPS Wiki、文档或仓库页面网址。

        Returns:
            string: 包含最终网址、正文和证据规则的 JSON 字符串。
        """
        if not self._is_enabled_group(event):
            return self._blocked_result()
        payload = await self._official_page_service.read(
            url,
            self.config.get("allowed_domains", []),
        )
        return self._to_json(payload)

    @llm_tool("minecraft_wiki_read")
    async def minecraft_wiki_read(
        self,
        event: AstrMessageEvent,
        title: str,
        language: str = "zh",
    ) -> str:
        """读取 Minecraft Wiki 指定页面的纯文本正文，作为回答证据。

        Args:
            title(string): minecraft_wiki_search 返回的准确页面标题。
            language(string): Wiki 语言，只能填写 zh 或 en，默认 zh。

        Returns:
            string: 包含页面正文、网址、修订版本和证据规则的 JSON 字符串。
        """
        if not self._is_enabled_group(event):
            return self._blocked_result()
        return self._to_json(await self._wiki_service.read(title, language))
