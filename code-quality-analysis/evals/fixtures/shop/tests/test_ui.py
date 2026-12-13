from ui import show_preview


def test_show_preview_starts_with_total():
    assert show_preview(100, True).startswith("Total")
