"""The crucible arc, headless — four products off one chain, each judged by its own win condition (Slice 3).

The runnable face of Slice 3 (the gallery card's ``python -m game.demo_arc``). It plays the **other** route
— the one the modern converter chain is *not* — from a bloomery smelt up through the carbon ladder:

    bloom → WROUGHT IRON → BLISTER STEEL → CRUCIBLE CAST STEEL → WOOTZ

and judges each product **by what that product is for**. That is the point of the slice: Slices 0–2 graded
every method against a modern 4140 spec, which is the right judge for an alloy steel and the wrong judge for
a bloomery. Here wrought iron wins by being tough and forgeable (and *not* hardening), blister steel by
having carbon reach its centre, crucible steel by taking a hardening heat, and wootz by showing the pattern.

Every verdict is the sealed engines' own read — **no physics here, only orchestration** (``game.md`` §2).
The honesty ledger (what is asserted, what is flagged, what is not modelled) lives in :mod:`game.products`.

Run it::

    python -m game.demo_arc                    # prints the product matrix, banks the figure (needs .[viz])
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path

from steel import carburize as cb
from steel.sweep import evaluate

from . import arc
from . import products as pd

_REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_FIGURE = _REPO_ROOT / "docs" / "figures" / "steel-game-arc.png"
OUTPUT_FIGURE = _REPO_ROOT / "outputs" / "steel-game-arc.png"

#: The cementation cycles the figure draws — the same bar, held for three different times.
CEMENT_DAYS: tuple[float, ...] = (3.0, 7.0, 14.0)


@dataclass(frozen=True)
class ProductOutcome:
    """One product played to its own exit point and judged by its own win condition."""

    product: pd.Product
    ore: pd.ArcOre
    fuel: pd.Fuel
    won: bool
    headline: str
    carbon: float
    HV: float
    martensite: float
    failures: tuple[str, ...]
    notes: tuple[str, ...]


@dataclass(frozen=True)
class ArcDemo:
    """The whole product ladder, plus the cementation profiles the figure draws."""

    outcomes: tuple[ProductOutcome, ...]
    profiles: tuple[tuple[float, object], ...]      # (days, CarburizedProfile)
    losses: tuple[tuple[str, ProductOutcome], ...]  # (what went wrong, the spoiled run)

    def by_key(self, key: str) -> ProductOutcome:
        return next(o for o in self.outcomes if o.product.key == key)


def _play(product: pd.Product, ore: pd.ArcOre, fuel: pd.Fuel = pd.CHARCOAL,
          recipe: arc.ArcRecipe | None = None) -> ProductOutcome:
    """Play one product to its exit point and read its verdict (the tested helper)."""
    state = arc.play_arc(ore=ore, fuel=fuel, product=product, recipe=recipe)
    verdict = arc.judge(state)
    outcome = evaluate(state.heat.as_steel(), medium=state.recipe.quench_medium,
                       diameter=state.recipe.part_diameter)
    return ProductOutcome(
        product=product, ore=ore, fuel=fuel, won=verdict.won, headline=verdict.headline,
        carbon=float(state.heat.composition.C), HV=float(outcome.HV),
        martensite=float(outcome.result.martensite),
        failures=verdict.failures, notes=verdict.notes,
    )


def compute() -> ArcDemo:
    """Play every product on its intended feedstock, plus the five instructive ways to lose."""
    outcomes = tuple(
        _play(p, pd.WOOTZ_ORE if p is pd.WOOTZ else pd.SWEDISH_ORE) for p in pd.PRODUCTS
    )

    bar = arc.ArcRecipe()
    profiles = tuple(
        (days, cb.solve_carburize(
            C_surface=_saturation(bar.cement_T), C_core=pd.SWEDISH_ORE.backbone.C,
            T_carburize=bar.cement_T, t_hours=days * 24.0,
            length=bar.bar_thickness / 2.0, n_cells=200, n_steps=900))
        for days in CEMENT_DAYS
    )

    losses = (
        ("smelted on mineral coal instead of charcoal",
         _play(pd.WROUGHT_IRON, pd.SWEDISH_ORE, pd.MINERAL_COAL)),
        ("smelted from phosphoric bog ore",
         _play(pd.WROUGHT_IRON, pd.BOG_ORE, pd.CHARCOAL)),
        ("cementation cut short — three days in the pack, not ten",
         _play(pd.BLISTER_STEEL, pd.SWEDISH_ORE, pd.CHARCOAL,
               replace(arc.reference_recipe(pd.BLISTER_STEEL), cement_days=3.0))),
        ("cemented too long — a melt too carbon-rich to harden",
         _play(pd.CRUCIBLE_STEEL, pd.SWEDISH_ORE, pd.CHARCOAL,
               replace(arc.reference_recipe(pd.CRUCIBLE_STEEL), cement_days=14.0))),
        ("the same wootz forging, on a clean ore with no vanadium",
         _play(pd.WOOTZ, pd.SWEDISH_ORE, pd.CHARCOAL,
               arc.reference_recipe(pd.WOOTZ))),
    )
    return ArcDemo(outcomes=outcomes, profiles=profiles, losses=losses)


def _saturation(T: float) -> float:
    """The saturated-pack surface carbon at ``T`` — the engine's own austenite/cementite solubility."""
    from steel import fe_c
    return fe_c.austenite_C_with_cementite(float(T))


# --------------------------------------------------------------------------- #
# The figure
# --------------------------------------------------------------------------- #
def save_figure(demo: ArcDemo | None = None) -> Path:
    """Render and bank the arc artifact (needs the optional ``viz`` extra). Returns the docs path."""
    import matplotlib
    matplotlib.use("Agg")                            # headless
    from .figures import arc_figure

    demo = demo if demo is not None else compute()
    fig = arc_figure(demo)
    for target in (DOCS_FIGURE, OUTPUT_FIGURE):
        target.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(target, dpi=130)
    import matplotlib.pyplot as plt
    plt.close(fig)
    return DOCS_FIGURE


# --------------------------------------------------------------------------- #
# The narrated run
# --------------------------------------------------------------------------- #
def print_summary(demo: ArcDemo | None = None) -> None:
    """Print the product ladder — four products off one chain, four different definitions of success."""
    demo = demo if demo is not None else compute()

    print("\nThe crucible arc (Slice 3) — one chain, four products, four win conditions.\n")
    print("The converter route makes one thing: modern alloy steel, judged by one spec. This is the other "
          "route, and the reason it needed its own slice is that its products cannot be judged that way — a "
          "bloomery cannot make hardenable alloy steel at all, so grading it against 4140 would be the "
          "model lying about the metallurgy.\n")
    print(pd.bloom_note())
    print()

    for o in demo.outcomes:
        mark = "WIN " if o.won else "LOSE"
        print(f"  [{mark}]  {o.product.name:22s} {o.carbon:5.2f} %C   {o.headline}")
        print(f"           to win: {o.product.win}")
        for note in o.notes:
            print(f"           · {note}")
        for fail in o.failures:
            print(f"           ✗ {fail}")
        print()

    wrought, crucible = demo.by_key("wrought"), demo.by_key("crucible")
    print("The contrast the whole arc exists for — the SAME quench, the same sealed back end:")
    print(f"    wrought iron    {wrought.carbon:5.2f} %C  →  {wrought.HV:5.0f} HV  "
          f"({wrought.martensite:.0%} martensite)")
    print(f"    crucible steel  {crucible.carbon:5.2f} %C  →  {crucible.HV:5.0f} HV  "
          f"({crucible.martensite:.0%} martensite)")
    print("    Nobody added a hardening mechanism between those two lines. The only thing that changed is "
          "how much carbon is in the iron — which is what the whole cementation-and-crucible detour was FOR.")

    print("\nFive ways to lose, one per feedstock or schedule decision:")
    for why, o in demo.losses:
        first = o.failures[0].split(" — ")[0] if o.failures else o.headline
        print(f"    {why:52s} → {first}")

    print(f"\nBlister steel is graded on the gradient it carries: the centre must reach the "
          f"{cb.CASE_DEPTH_CARBON:.2f} %C effective-case level, and the finished bar must land inside the "
          f"{pd.BLISTER_MEAN_C_MIN:.2f}–{pd.BLISTER_MEAN_C_MAX:.2f} %C range measured on real blister bars "
          f"(Mackenzie & Whiteman 2006). A bar that fails the first test has what the trade called 'sap' — "
          f"soft iron still sitting in the middle of the steel.")
    print("\nAnd more carbon is not simply better: past about 1.06 %C the melt is TOO carbon-rich to harden "
          "well — the transformation finishes below room temperature and austenite is left behind — which is "
          "why crucible tool steel sat near 1 %C and not at 1.4.")
    print("\nWhat this does NOT model, said plainly: the slag stringers that define real wrought iron; the "
          "carbon variation ALONG a blister bar (which is what actually drove Huntsman to the crucible, not "
          "the cross-section gradient computed here); and the pack's carbon potential, which the historical "
          "data pins rather than the engine predicting it.")


def main() -> None:
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")     # °C, →, ✓/✗ on legacy codepages

    demo = compute()
    print_summary(demo)
    try:
        saved = save_figure(demo)
        print(f"\nFigure saved → {saved.relative_to(_REPO_ROOT)}")
    except ImportError:
        print("\n(matplotlib not installed — install the viz extra to render the figure: "
              "pip install -e .[viz])")


if __name__ == "__main__":
    main()
