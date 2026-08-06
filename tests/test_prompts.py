from minecraft_research.prompts import XIAOXIAXIA_SYSTEM_PROMPT


def test_system_prompt_requires_complete_acquisition_chain() -> None:
    required_rules = (
        "从零开始的生存玩家",
        "关键前置条件",
        "首次获取",
        "后续量产",
    )

    for rule in required_rules:
        assert rule in XIAOXIAXIA_SYSTEM_PROMPT


def test_system_prompt_stops_at_basic_actions_without_sacrificing_completeness() -> (
    None
):
    assert "常见基础材料和常规操作" in XIAOXIAXIA_SYSTEM_PROMPT
    assert "完整、可执行优先" in XIAOXIAXIA_SYSTEM_PROMPT
