from __future__ import annotations

from dataclasses import dataclass

import pytest
from astrbot.api import FunctionTool, ToolSet
from astrbot.api.provider import ProviderRequest
from astrbot_plugin_minecraft_research.main import MinecraftResearchPlugin
from astrbot_plugin_minecraft_research.minecraft_research.prompts import (
    PLUGIN_TOOL_NAMES,
)


@dataclass
class StubEvent:
    group_id: str | None

    def get_group_id(self) -> str | None:
        return self.group_id


def build_plugin(enabled_group_ids: list[object]) -> MinecraftResearchPlugin:
    plugin = object.__new__(MinecraftResearchPlugin)
    plugin.config = {"enabled_group_ids": enabled_group_ids}
    return plugin


def build_tool(name: str) -> FunctionTool:
    return FunctionTool(
        name=name,
        description="测试工具",
        parameters={"type": "object", "properties": {}},
    )


def test_enabled_group_accepts_string_equivalent_ids() -> None:
    plugin = build_plugin([12345, " 67890 ", ""])

    assert plugin._is_enabled_group(StubEvent("12345"))
    assert plugin._is_enabled_group(StubEvent("67890"))


def test_enabled_group_rejects_private_or_unconfigured_sessions() -> None:
    plugin = build_plugin(["12345"])

    assert not plugin._is_enabled_group(StubEvent(None))
    assert not plugin._is_enabled_group(StubEvent(""))
    assert not plugin._is_enabled_group(StubEvent("99999"))


@pytest.mark.asyncio
async def test_disabled_group_removes_only_minecraft_tools_from_request() -> None:
    plugin = build_plugin(["12345"])
    request = ProviderRequest(
        system_prompt="原有提示词",
        func_tool=ToolSet(
            [
                *(build_tool(name) for name in PLUGIN_TOOL_NAMES),
                build_tool("unrelated_tool"),
            ]
        ),
    )

    await plugin.apply_minecraft_assistant(StubEvent("99999"), request)

    assert request.func_tool is not None
    assert request.func_tool.names() == ["unrelated_tool"]
    assert request.system_prompt == "原有提示词"


@pytest.mark.asyncio
async def test_disabled_group_does_not_create_empty_tool_set() -> None:
    plugin = build_plugin(["12345"])
    request = ProviderRequest(func_tool=None)

    await plugin.apply_minecraft_assistant(StubEvent("99999"), request)

    assert request.func_tool is None
