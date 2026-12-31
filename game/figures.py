"""``game.figures`` — the figure layer (matplotlib imported lazily; the ``app.py`` three-layer idiom).

The **blow τ-curve** figure (``game.md`` §6, Slice 0): the value-selection surface for the one knob,
drawn over the validated F2 refining engine (:mod:`game.knobs`) — *not* a figure that invents physics.
Two stacked panels make the verified/flavor split visible:

* **Top (flavor, labelled).** The blow *trajectory* — carbon falling first-order with blow progress
  toward the chosen endpoint. The *shape* is game feel (Tier-3 kinetics, not a validated rate); both ends
  it runs between are real.
* **Bottom (validated).** Dissolved oxygen vs carbon endpoint — the C–O coupling
  (:func:`steel.refining.equilibrium_oxygen`), monotone-climbing as carbon falls. The cited grade window
  is shaded (the aim), the over-blow region flagged, and the player's endpoint marked: the "flame-drop"
  as a **position** on the curve, not a clock (``game.md`` §3.3).

This module imports matplotlib **only inside** its functions, so the package imports on a bare core
install and the logic layers stay headless. It invents no validated physics — every datum is a
:mod:`game.knobs` read (which is a pass-through to the sealed engine).
"""
from __future__ import annotations

import functools
from pathlib import Path
from typing import TYPE_CHECKING

from . import knobs as kn
from steel.demo_capstone import REF_CARBON

if TYPE_CHECKING:
    from .demo_game_methods import MethodsDemo

_REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_FIGURE = _REPO_ROOT / "docs" / "figures" / "steel-game-blow.png"
OUTPUT_FIGURE = _REPO_ROOT / "outputs" / "steel-game-blow.png"

# Zone → endpoint marker colour (on-aim good, off the window bad) — display only, not physics.
GOOD, BAD, INK = "#1a8f7a", "#c0392b", "#1f2a44"          # the same pass/fail pair steel.plots uses
_ZONE_COLOR = {"on-aim": GOOD, "over-blow": BAD, "under-blow": "#b9770e"}


def _house_style(builder):
    """:func:`steel.plots.house_style`, resolved at call time so importing this module needs no matplotlib."""
    @functools.wraps(builder)
    def styled(*args, **kwargs):
        from steel.plots import house_style
        return house_style(builder)(*args, **kwargs)
    return styled


@_house_style
def blow_curve_figure(carbon_target: float = REF_CARBON):
    """Build the blow τ-curve figure for a chosen endpoint — flavor trajectory + validated C–O readout.

    Returns a matplotlib ``Figure`` (caller renders or saves). The endpoint marker is coloured by zone
    (on-aim / over-blow / under-blow) and the validated dissolved-oxygen value at the endpoint is
    annotated — all read live from :mod:`game.knobs`.
    """
    import matplotlib.pyplot as plt

    pos = kn.endpoint_position(carbon_target)
    lo, hi = pos.window
    color = _ZONE_COLOR.get(pos.zone, "#888888")

    fig, (ax_t, ax_o) = plt.subplots(2, 1, figsize=(7.5, 7.0), height_ratios=[1.0, 1.4])

    # --- top: the flavor trajectory (carbon vs blow progress) ----------------------------------------- #
    progress, carbons = kn.blow_trajectory(carbon_target)
    ax_t.plot([p * 100 for p in progress], carbons, color="#2471a3", lw=2.4)
    ax_t.axhline(carbon_target, color=color, ls="--", lw=1.4)
    ax_t.axhspan(lo, hi, color=GOOD, alpha=0.12)
    ax_t.set_xlabel("blow progress (%)  —  shape is game feel, not a validated rate")
    ax_t.set_ylabel("carbon (wt %)")
    ax_t.set_title("The blow trajectory  ·  flavor (plausible, not validated)", fontsize=11)
    ax_t.annotate(f"endpoint {carbon_target:.2f} %C", xy=(100, carbon_target),
                  xytext=(-6, 6), textcoords="offset points", ha="right", color=color, fontsize=9)

    # --- bottom: the validated C–O readout (dissolved O vs carbon endpoint) ---------------------------- #
    cs, os_ = kn.oxygen_curve()
    ax_o.plot(cs, os_, color="#1f2a44", lw=2.4, zorder=3)
    ax_o.axvspan(lo, hi, color=GOOD, alpha=0.16, label=f"grade window {lo:.2f}–{hi:.2f} %C (aim)")
    ax_o.axvspan(kn.BLOW_C_MIN, lo, color=BAD, alpha=0.10, label="over-blow (off-grade + O climbing)")
    ax_o.axvline(carbon_target, color=color, ls="--", lw=1.6, zorder=4)
    ax_o.scatter([carbon_target], [pos.oxygen_ppm], color=color, s=60, zorder=5, edgecolor="k", linewidth=0.5)
    ax_o.annotate(f"{pos.oxygen_ppm:.0f} ppm O", xy=(carbon_target, pos.oxygen_ppm),
                  xytext=(-9, 9), textcoords="offset points", ha="right", color=color, fontsize=10, fontweight="bold")
    ax_o.invert_xaxis()                                   # blow runs left→right as carbon falls
    ax_o.set_xlabel("blow endpoint — carbon (wt %)   more blow ▶")
    ax_o.set_ylabel("dissolved oxygen (ppm)")
    ax_o.set_title(
        f"Dissolved oxygen climbs as you over-blow  ·  validated (C–O product ≈ {kn.carbon_oxygen_product():.4f})",
        fontsize=11,
    )
    ax_o.legend(loc="upper left", fontsize=8.8)
    ax_o.grid(True, axis="y", alpha=0.3)
    ax_t.grid(True, axis="y", alpha=0.3)

    fig.suptitle(f"Set the blow endpoint  —  {pos.zone.replace('-', ' ')}", fontsize=13, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    return fig


@_house_style
def methods_figure(demo: "MethodsDemo"):
    """Build the purity-ramp figure (``game.md`` §6 Slice 2) — residual P and S down the era tech tree.

    Two stacked panels for the **phosphoric** ore (the "hard mode" that needs the full chain): residual
    phosphorus (top) and sulfur (bottom) after each era, with the cleanliness spec lines drawn. Each era's
    point is coloured by whether that run came out sound, so the eye reads the ramp directly — phosphorus
    drops below spec at Thomas (the basic slag), sulfur only at the modern ladle. Every datum is a played run
    (:func:`game.demo_game_methods.compute`), i.e. the sealed engines' own output — the figure invents nothing.
    """
    import matplotlib.pyplot as plt

    # The phosphoric ore is the informative column (the clean ore is sound everywhere — nothing to ramp).
    ore = next((o for o in demo.outcomes if o.P > 0.05), demo.outcomes[0]).ore
    row = [o for o in demo.outcomes if o.ore == ore]
    labels = [f"{o.method.year}\n{o.method.name}" for o in row]
    x = list(range(len(row)))
    good, bad = GOOD, BAD
    # Colour each panel by THAT tramp's own spec status (not the whole run's verdict): so the phosphorus
    # panel goes green exactly when phosphorus is conquered (Thomas), the sulfur panel when sulfur is (ladle).
    p_colors = [good if o.P <= demo.p_spec else bad for o in row]
    s_colors = [good if o.S <= demo.s_spec else bad for o in row]

    fig, (ax_p, ax_s) = plt.subplots(2, 1, figsize=(8.5, 7.4), sharex=True)

    ax_p.plot(x, [o.P for o in row], color="#1f2a44", lw=1.6, zorder=2)
    ax_p.scatter(x, [o.P for o in row], c=p_colors, s=80, zorder=3, edgecolor="k", linewidth=0.5)
    ax_p.axhline(demo.p_spec, color=bad, ls="--", lw=1.3,
                 label=f"cold-short spec ≤ {demo.p_spec:.3f} %P")
    ax_p.set_ylabel("residual phosphorus (wt %)")
    ax_p.set_ylim(bottom=0.0)
    ax_p.grid(True, axis="y", alpha=0.3)
    ax_p.set_title("Phosphorus — conquered at Thomas (the basic slag)  ·  validated (Healy L_P)", fontsize=11)
    ax_p.legend(loc="upper right", fontsize=8.5, framealpha=0.92)

    ax_s.plot(x, [o.S for o in row], color="#1f2a44", lw=1.6, zorder=2)
    ax_s.scatter(x, [o.S for o in row], c=s_colors, s=80, zorder=3, edgecolor="k", linewidth=0.5)
    ax_s.axhline(demo.s_spec, color=bad, ls="--", lw=1.3,
                 label=f"cleanliness spec ≤ {demo.s_spec:.3f} %S")
    ax_s.set_ylabel("residual sulfur (wt %)")
    ax_s.set_ylim(bottom=0.0)
    ax_s.grid(True, axis="y", alpha=0.3)
    ax_s.set_title("Sulfur — conquered only at the modern ladle  ·  validated (sulfide capacity L_S)", fontsize=11)
    ax_s.set_xticks(x)
    ax_s.set_xticklabels(labels, fontsize=8.5)
    ax_s.legend(loc="lower left", fontsize=8.5, framealpha=0.92)

    fig.suptitle(f"The purity-control ramp  —  {ore.name} up the tech tree", fontsize=13, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    return fig


@_house_style
def arc_figure(demo):
    """The crucible arc (Slice 3): the cementation gradient, and the four products' four win conditions.

    Two panels, deliberately not the same kind of picture:

    * **Left — the physics.** Carbon through the half-thickness of a Sheffield bar after 3 / 7 / 14 days in
      the pack (:func:`steel.carburize.solve_carburize`). The effective-case level is drawn, and the region
      below it shaded: a curve whose centre sits in that band is a bar with **'sap'** — soft iron still in
      the middle of the steel.
    * **Right — the point of the slice.** The four products on the same hardness axis, each bar coloured by
      whether it *won on its own terms*. Wrought iron is a winner at 137 HV and wootz is a winner while
      reading soft, because neither is judged on hardness at all — which is exactly what a single
      alloy-steel spec could not express.

    Takes a :class:`game.demo_arc.ArcDemo`; invents nothing (every number is a sealed engine read).
    """
    import matplotlib.pyplot as plt
    from steel import carburize as cb
    from . import products as pd

    good, bad, ink = GOOD, BAD, INK
    fig, (ax_c, ax_p) = plt.subplots(1, 2, figsize=(12.4, 5.6))

    # --- left: the cementation gradient, and the sap band -------------------------------------------- #
    shades = ("#9dc8f7", "#338ced", "#0f4a96")   # one hue, longer = darker
    for (days, profile), color in zip(demo.profiles, shades):
        centre = float(profile.C[-1])
        sappy = centre < cb.CASE_DEPTH_CARBON
        ax_c.plot(profile.x * 1e3, profile.C, color=color, lw=2.2,
                  label=f"{days:.0f} days  ·  centre {centre:.2f} %C" + ("  ← sap" if sappy else ""))
    ax_c.axhline(cb.CASE_DEPTH_CARBON, color=bad, ls="--", lw=1.3)
    ax_c.axhspan(0.0, cb.CASE_DEPTH_CARBON, color=bad, alpha=0.07)
    ax_c.text(0.02, cb.CASE_DEPTH_CARBON * 0.5, "  'sap' — still iron, not steel",
              fontsize=9, color=bad, va="center")
    ax_c.set_xlabel("depth from the bar's surface (mm)  —  the centre is at the right")
    ax_c.set_ylabel("carbon (wt %)")
    ax_c.set_title("Cementation: carbon soaking inward  ·  validated (Fick + cited D)", fontsize=11)
    ax_c.legend(loc="upper right", fontsize=8.5, framealpha=0.92)

    # --- right: four products, four win conditions --------------------------------------------------- #
    outcomes = list(demo.outcomes)
    names = [o.product.name.replace(" (Damascus)", "") for o in outcomes]
    ax_p.bar(range(len(outcomes)), [o.HV for o in outcomes],
             color=[good if o.won else bad for o in outcomes], edgecolor=ink, linewidth=0.6)
    ax_p.axhline(pd.TOOL_HARDNESS_HV, color=ink, ls=":", lw=1.4)
    ax_p.text(len(outcomes) - 0.45, pd.TOOL_HARDNESS_HV + 8,
              f"edge-tool spec {pd.TOOL_HARDNESS_HV:.0f} HV" + "\n" + "(crucible steel only)",
              fontsize=8.8, ha="right", va="bottom", color=ink)
    for i, o in enumerate(outcomes):
        verdict = "✓ won" if o.won else "✗ missed"
        ax_p.text(i, o.HV - 14, f"{o.HV:.0f} HV" + "\n" + f"{o.carbon:.2f} %C\n{verdict}",
                  ha="center", va="top", fontsize=9.2, color="white", fontweight="bold")
    import textwrap
    ax_p.set_xticks(range(len(outcomes)))
    ax_p.set_xticklabels(
        [f"{n}\nwins by:\n{textwrap.fill(o.product.tag, 16)}" for n, o in zip(names, outcomes)],
        fontsize=8.4,
    )
    ax_p.set_ylabel("hardness after the product's own quench (HV)")
    ax_p.set_ylim(0, max(o.HV for o in outcomes) * 1.12)
    ax_p.set_title("Four products, four win conditions  ·  teal = won on its own terms", fontsize=11)

    fig.suptitle("The crucible arc — bloomery iron to wootz, judged by what each product is for",
                 fontsize=13, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    return fig


def save_figure(carbon_target: float = REF_CARBON) -> Path:
    """Render and bank the blow τ-curve artifact (needs the optional ``viz`` extra). Returns the docs path."""
    import matplotlib
    matplotlib.use("Agg")                                # headless

    fig = blow_curve_figure(carbon_target)
    for target in (DOCS_FIGURE, OUTPUT_FIGURE):
        target.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(target, dpi=130)
    import matplotlib.pyplot as plt
    plt.close(fig)
    return DOCS_FIGURE


if __name__ == "__main__":
    saved = save_figure()
    print(f"wrote {saved.relative_to(_REPO_ROOT)}")
