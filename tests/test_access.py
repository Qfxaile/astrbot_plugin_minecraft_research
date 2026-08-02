from minecraft_research.access import is_group_enabled


def test_group_access_normalizes_configured_ids() -> None:
    assert is_group_enabled(" 12345 ", [12345, " 67890 ", ""])
    assert is_group_enabled(67890, [12345, " 67890 ", ""])


def test_group_access_rejects_empty_and_unknown_ids() -> None:
    assert not is_group_enabled(None, ["12345"])
    assert not is_group_enabled("", ["12345"])
    assert not is_group_enabled("99999", ["12345"])
