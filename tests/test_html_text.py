from minecraft_research.html_text import VisibleTextParser, extract_visible_text


def test_visible_text_parser_extracts_structured_text() -> None:
    parser = VisibleTextParser()
    parser.feed("<main><h1>标题</h1><p>第一段</p><p>第二段</p></main>")

    text = parser.get_text()

    assert "标题" in text
    assert "第一段" in text
    assert "第二段" in text


def test_extract_visible_text_ignores_non_visible_elements() -> None:
    text = extract_visible_text(
        "<div>保留内容<script>删除脚本</script>"
        "<style>删除样式</style><noscript>删除备用内容</noscript></div>"
    )

    assert "保留内容" in text
    assert "删除脚本" not in text
    assert "删除样式" not in text
    assert "删除备用内容" not in text


def test_self_closing_break_adds_only_one_separator() -> None:
    text = extract_visible_text("前文<br/>后文")

    assert text.count("\n") == 1
