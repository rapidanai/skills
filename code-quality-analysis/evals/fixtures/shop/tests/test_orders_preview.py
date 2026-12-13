from orders import preview_total


def test_preview_total_runs():
    result = preview_total(100, True)
    assert result is not None
