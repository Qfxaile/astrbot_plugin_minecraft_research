"""HTML 可见正文提取。"""

from __future__ import annotations

import html
import re
from html.parser import HTMLParser

SKIPPED_TAGS = frozenset({"script", "style", "noscript", "svg"})
START_BLOCK_TAGS = frozenset(
    {
        "article",
        "br",
        "div",
        "h1",
        "h2",
        "h3",
        "h4",
        "li",
        "main",
        "p",
        "section",
        "tr",
    }
)
END_BLOCK_TAGS = frozenset(
    {
        "article",
        "div",
        "li",
        "main",
        "p",
        "section",
        "tr",
    }
)


class VisibleTextParser(HTMLParser):
    """提取可见文本，并忽略脚本、样式等非正文元素。"""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip_depth = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in SKIPPED_TAGS:
            self.skip_depth += 1
        elif not self.skip_depth and tag in START_BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in SKIPPED_TAGS and self.skip_depth:
            self.skip_depth -= 1
        elif not self.skip_depth and tag in END_BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.skip_depth and data.strip():
            self.parts.append(data)

    def get_text(self) -> str:
        """返回已规范化的可见文本。"""
        text = html.unescape(" ".join(self.parts))
        text = re.sub(r"[ \t]+", " ", text)
        return re.sub(r"\n\s*\n(?:\s*\n)+", "\n\n", text).strip()


def extract_visible_text(raw_html: str) -> str:
    """从 HTML 字符串中提取规范化的可见正文。"""
    parser = VisibleTextParser()
    parser.feed(raw_html)
    return parser.get_text()
