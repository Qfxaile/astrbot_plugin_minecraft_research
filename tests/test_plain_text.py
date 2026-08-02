from minecraft_research.plain_text import remove_common_markdown


def test_remove_common_markdown_preserves_readable_content() -> None:
    markdown = (
        "# 标题\n- 项目\n1. 步骤\n[链接](https://example.com)\n**加粗** 和 `代码`"
    )

    assert remove_common_markdown(markdown) == (
        "标题\n项目\n1、步骤\n链接\n加粗 和 代码"
    )


def test_remove_common_markdown_collapses_excess_blank_lines() -> None:
    assert remove_common_markdown("正文\n\n\n\n结尾") == "正文\n\n结尾"
