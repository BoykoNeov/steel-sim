"""The figure layer's house style — layout guards (a figure is reach, not evidence; it still has to be readable).

Each guard here pins a fault the banked figures actually shipped with: titles running off the canvas, labels
printed on top of one another, two y-scales on one plot, phase colours a red-green colour-blind reader could not
tell apart, and a spec line labelled in the wrong unit.
"""
from __future__ import annotations

import importlib

import pytest

plt = pytest.importorskip("matplotlib.pyplot")

from matplotlib.text import Text

from steel import plots


def _labels(fig):
    """Every visible free-standing label with its on-screen box (tick labels excluded)."""
    r = fig.canvas.get_renderer()
    fig.draw(r)
    out = []
    for ax in fig.axes:
        texts = [t for t in [*ax.texts, ax.title, ax.xaxis.label, ax.yaxis.label]
                 if t.get_visible() and t.get_text().strip()]
        # Text's own box: an annotation's would include its arrow, which is meant to reach the data.
        out += [(t.get_text(), Text.get_window_extent(t, r)) for t in texts]
        if ax.get_legend() is not None:
            out.append(("<legend>", ax.get_legend().get_window_extent(r)))
    if fig._suptitle is not None:
        out.append((fig._suptitle.get_text(), fig._suptitle.get_window_extent(r)))
    return out


def _clipped(fig):
    w, h = fig.bbox.width, fig.bbox.height
    return [t for t, b in _labels(fig) if b.x0 < -1 or b.y0 < -1 or b.x1 > w + 1 or b.y1 > h + 1]


def _collisions(fig, slack=2.0):
    items = _labels(fig)
    return [(a, b) for i, (a, p) in enumerate(items) for b, q in items[i + 1:]
            if min(p.x1, q.x1) - max(p.x0, q.x0) > slack and min(p.y1, q.y1) - max(p.y0, q.y0) > slack]


# The cheap demos (a second or so each) that cover the shared layout helpers; one line each to extend.
@pytest.mark.parametrize("module, builder", [
    ("steel.demo_slag", "slag_figure"),
    ("steel.demo_ladle", "ladle_figure"),
    ("steel.demo_wootz", "wootz_figure"),
    ("steel.demo_peritectic", "peritectic_figure"),
    ("steel.demo_impurity_window", "impurity_window_figure"),
    ("steel.demo_sulfide_morphology", "sulfide_morphology_figure"),
    ("steel.demo_slag_ls_validation", "slag_ls_validation_figure"),
    ("steel.demo_reduction", "ellingham_figure"),
    ("game.demo_game_methods", "methods_figure"),
    ("game.demo_arc", "arc_figure"),
])
def test_no_label_is_clipped_or_overprinted(module, builder):
    home = importlib.import_module("game.figures") if module.startswith("game") else plots
    fig = getattr(home, builder)(importlib.import_module(module).compute())
    try:
        assert _clipped(fig) == []
        assert _collisions(fig) == []
    finally:
        plt.close(fig)


def test_a_title_wider_than_the_figure_is_wrapped_inside_it():
    @plots.house_style
    def build():
        fig, ax = plt.subplots(figsize=(5, 3))
        ax.set_title("a panel title that is a good deal wider than the panel it is supposed to sit on top of, honestly")
        fig.suptitle("a figure title that would run off both edges of a canvas this narrow " * 2)
        return fig

    fig = build()
    try:
        assert _clipped(fig) == []
        assert _collisions(fig) == []
    finally:
        plt.close(fig)


def test_house_style_leaves_global_rcparams_alone():
    before = plt.rcParams["axes.spines.top"]
    fig = plots.house_style(lambda: plt.subplots()[0])()
    plt.close(fig)
    assert plt.rcParams["axes.spines.top"] == before


def test_no_figure_carries_two_y_scales():
    """Where two scales cross on one plot is an arbitrary choice, so the figures stack panels instead."""
    import inspect
    assert ".twinx(" not in inspect.getsource(plots)


def test_adjacent_phase_colours_survive_red_green_colour_blindness():
    """Machado et al. (2009) full-severity protan/deutan simulation, OKLab distance ×100 ≥ 8 between neighbours."""
    np = pytest.importorskip("numpy")
    from matplotlib.colors import to_rgb
    sims = {
        "protan": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
        "deutan": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    }

    def oklab(color, matrix):
        c = np.array(to_rgb(color))
        lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        lin = np.clip(np.array(matrix) @ lin, 0.0, 1.0)
        lms = np.cbrt(np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                                [0.2119034982, 0.6806995451, 0.1073969566],
                                [0.0883024619, 0.2817188376, 0.6299787005]]) @ lin)
        return np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                         [1.9779984951, -2.4285922050, 0.4505937099],
                         [0.0259040371, 0.0782717662, -0.8086757660]]) @ lms * 100.0

    order = [plots.PHASE_COLORS[p] for p in ("ferrite", "pearlite", "bainite", "martensite")]
    pairs = [*zip(order, order[1:]), (plots.GOOD_COLOR, plots.WARN_COLOR)]
    for matrix in sims.values():
        for a, b in pairs:
            assert np.linalg.norm(oklab(a, matrix) - oklab(b, matrix)) >= 8.0


def test_the_purity_ramp_labels_its_spec_lines_in_the_axis_unit():
    """The legend once read "≤ 3.500 %P" — the value scaled for the axis, the unit not."""
    from game import demo_game_methods as dm
    from game.figures import methods_figure
    demo = dm.compute()
    fig = methods_figure(demo)
    try:
        for ax, spec in zip(fig.axes, (demo.p_spec, demo.s_spec)):
            line = next(l for l in ax.get_lines() if l.get_linestyle() == "--")
            assert line.get_ydata()[0] == pytest.approx(spec)
            assert f"{spec:.3f} %" in line.get_label()
    finally:
        plt.close(fig)
