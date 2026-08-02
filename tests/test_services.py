from __future__ import annotations

import pytest

from minecraft_research.official_pages import (
    OfficialPageService,
    is_allowed_hostname,
    normalize_allowed_domains,
)
from minecraft_research.wiki import MinecraftWikiService


def test_domain_policy_accepts_exact_domains_and_subdomains() -> None:
    domains = normalize_allowed_domains([" GitHub.COM. ", "docs.fabricmc.net"])

    assert is_allowed_hostname("github.com", domains)
    assert is_allowed_hostname("raw.github.com", domains)
    assert is_allowed_hostname("docs.fabricmc.net", domains)
    assert not is_allowed_hostname("notgithub.com", domains)


@pytest.mark.asyncio
async def test_wiki_service_rejects_unknown_language_without_network() -> None:
    result = await MinecraftWikiService().search("钻石", "de")

    assert result == {
        "status": "error",
        "message": "language 只能是 zh 或 en。",
    }


@pytest.mark.asyncio
async def test_official_page_service_requires_https() -> None:
    result = await OfficialPageService().read(
        "http://github.com/example/docs",
        ["github.com"],
    )

    assert result == {
        "status": "blocked",
        "message": "只允许读取有效的 HTTPS 官方资料网址。",
    }


@pytest.mark.asyncio
async def test_official_page_service_blocks_local_and_unlisted_domains() -> None:
    service = OfficialPageService()

    local_result = await service.read("https://localhost/docs", ["localhost"])
    unlisted_result = await service.read(
        "https://example.com/docs",
        ["github.com"],
    )

    assert local_result["status"] == "blocked"
    assert unlisted_result["status"] == "blocked"
