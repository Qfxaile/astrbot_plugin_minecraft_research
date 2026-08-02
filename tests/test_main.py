from __future__ import annotations

from dataclasses import dataclass

from astrbot_plugin_minecraft_research.main import MinecraftResearchPlugin


@dataclass
class StubEvent:
    group_id: str | None

    def get_group_id(self) -> str | None:
        return self.group_id


def build_plugin(enabled_group_ids: list[object]) -> MinecraftResearchPlugin:
    plugin = object.__new__(MinecraftResearchPlugin)
    plugin.config = {"enabled_group_ids": enabled_group_ids}
    return plugin


def test_enabled_group_accepts_string_equivalent_ids() -> None:
    plugin = build_plugin([12345, " 67890 ", ""])

    assert plugin._is_enabled_group(StubEvent("12345"))
    assert plugin._is_enabled_group(StubEvent("67890"))


def test_enabled_group_rejects_private_or_unconfigured_sessions() -> None:
    plugin = build_plugin(["12345"])

    assert not plugin._is_enabled_group(StubEvent(None))
    assert not plugin._is_enabled_group(StubEvent(""))
    assert not plugin._is_enabled_group(StubEvent("99999"))
