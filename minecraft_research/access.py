"""会话访问范围规则。"""

from __future__ import annotations

from collections.abc import Iterable


def is_group_enabled(
    group_id: object | None,
    enabled_group_ids: Iterable[object],
) -> bool:
    """判断群组是否在启用列表中。"""
    normalized_group_id = str(group_id or "").strip()
    normalized_enabled_ids = {
        str(item).strip() for item in enabled_group_ids if str(item).strip()
    }
    return bool(normalized_group_id and normalized_group_id in normalized_enabled_ids)
