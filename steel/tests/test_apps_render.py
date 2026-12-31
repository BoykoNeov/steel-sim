"""The three what-if apps actually render: run each script headless and check it raises nothing.

The helpers behind the apps are tested one by one elsewhere; this is the only guard on ``main()`` itself — a
misspelt widget argument or a renamed readout key shows up here and nowhere else.
"""
from __future__ import annotations

from pathlib import Path

import pytest

pytest.importorskip("matplotlib")
AppTest = pytest.importorskip("streamlit.testing.v1").AppTest

STEEL = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("script, n_tabs", [
    ("app.py", 11), ("app_making.py", 9), ("app_consequences.py", 9),
])
def test_app_runs_without_an_exception(script, n_tabs, monkeypatch):
    # Only the page logic is under test: rasterizing a couple of dozen figures would be most of the run time.
    from steel import plots
    monkeypatch.setattr(plots, "figure_png", lambda fig, **kw: _ONE_PIXEL)
    at = AppTest.from_file(str(STEEL / script), default_timeout=120).run()
    assert not at.exception
    assert len(at.tabs) == n_tabs
    assert all(len(tab.children) > 0 for tab in at.tabs)       # no tab left empty by a mis-filed section


_ONE_PIXEL = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360606060000000"
    "0500010d0a2db40000000049454e44ae426082")
