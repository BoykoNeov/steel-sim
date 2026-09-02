"""Integration test for the identifiability demo.

The demo wires the three wall diagnoses into one three-panel artifact. The compute pipeline is the
end-to-end check that the story holds — three walls, each with a term under test and a design fix that
improves it — not brittle exact numbers (those live in ``test_identifiability.py``). The figure is checked
only for "builds without error" (ADR 0002), skipped where the optional viz extra is absent.
"""
import pytest

from steel.demo_identifiability import compute, print_summary


def test_demo_pipeline_three_walls_each_with_a_fix(capsys):
    d = compute()
    assert len(d.walls) == 3
    for w in d.walls:
        # The fix never leaves the term inseparable, and always tightens its would-be SE (Healy's VIF is
        # already ~1, so the fix can only hold it there — the gain shows in the SE).
        assert w.fix.vif_after <= max(w.grade.vif, 1.5)
        assert w.fix.rel_after < w.grade.rel_observed
    print_summary(d)
    out = capsys.readouterr().out
    assert "design fix" in out and "VERDICT" in out


def test_identifiability_figure_builds():
    plt = pytest.importorskip("matplotlib")
    plt.use("Agg")
    from steel.plots import identifiability_figure

    fig = identifiability_figure(compute())
    assert len(fig.axes) == 3                       # one panel per wall
    plt.pyplot.close(fig)
