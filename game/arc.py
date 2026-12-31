"""``game.arc`` — the crucible arc: a second playable chain, with four exit points (Slice 3).

:mod:`game.state` plays the **converter route** — one product (modern 4140), eight stages, one win
condition. This module plays the **other** route, the one the §15.2 map named and Slice 2 deferred:

    bloom  →(consolidate)→  WROUGHT IRON  →(cement)→  BLISTER STEEL  →(crucible melt)→  CAST STEEL
                                                                      ↘(V-bearing ore + cyclic forging)→ WOOTZ

Four stages, four products, four **different** win conditions (:mod:`game.products`). The player names the
product they are trying to make; the chain runs that far and is judged *there*, by that product's judge —
which is the whole point of the slice, because judging a bloomery by an alloy-steel spec was the one place
this game misrepresented the physics.

The design decisions this module makes, both deliberate
-------------------------------------------------------
* **The converter route is untouched.** :class:`game.state.GameState`, its ``Stage`` contract, its eight
  seams and its golden run are not modified, imported into, or perturbed by anything here. The two chains
  are siblings, not a generalization — a test pins that the golden run still holds.
* **The profile rides on the state, not through the stage contract.** Cementation produces a carbon
  *profile*, and the blister judge needs the surface−core spread — which a ``Heat``'s single composition
  vector cannot carry. Rather than widen the stage signature (which would touch the converter machinery),
  :class:`ArcState` carries the profile alongside the heat, ``replace``-d exactly as the heat is.

As everywhere in ``game/``: **no physics here, only orchestration** (``game.md`` §2). Every number in every
summary is a sealed engine's own; the honesty ledger — what is asserted, what is flagged, what is not
modelled at all — lives in :mod:`game.products`.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Callable

from steel import carburize as cb
from steel import hot_work as hw
from steel.heat_state import Heat, ProcessStep

from . import products as pd


# --------------------------------------------------------------------------- #
# 1. The recipe — the smith's choices across the whole arc
# --------------------------------------------------------------------------- #
#: The Sheffield bar the cementation practice was built around: 5/8 inch thick (Mackenzie & Whiteman's
#: bars, and the period accounts). Carbon enters from **both** faces, so the solve's half-thickness is half
#: of this.
SHEFFIELD_BAR_M: float = 15.875e-3


@dataclass(frozen=True)
class ArcRecipe:
    """The player's choices for a whole arc run — one or two knobs per stage.

    * ``forge_temp_C`` — the working heat for consolidation and every later forging (the red-short gate).
    * ``cement_days`` / ``cement_T`` / ``bar_thickness`` — the cementation cycle: how long, how hot, and how
      thick the bars are. These three decide whether the carbon reaches the centre or leaves 'sap'.
    * ``crucible_carbon`` — the melt's target carbon. ``None`` means *melt the blister bars as they are*
      (Huntsman's own case: the crucible homogenizes, it does not carburize). A number means charcoal is
      added to the crucible to reach it — a stated mass balance, **not** a dissolution model.
    * ``quench_medium`` / ``part_diameter`` — how the finished piece is hardened, and how thick it is. The
      default 5 mm is the edge tool crucible steel was actually made into (razors, penknives, chisels), and
      the section is a **genuinely losable knob**: this steel is plain carbon with almost no manganese, so
      its hardenability is shallow — a 5 mm edge comes out ~700 HV in water and a 10 mm bar does not clear
      the tool spec at all. That is the same lesson the alloy route teaches with its own section knob,
      arrived at from the opposite end.
    * ``forge_peak_C`` / ``forge_cycles`` — the wootz thermal cycling. ``None``/0 means "not forged as
      wootz", which is the honest default for every other product.
    """

    forge_temp_C: float = hw.DEFAULT_FORGE_TEMP_C
    cement_days: float = 10.0
    cement_T: float = 1000.0
    bar_thickness: float = SHEFFIELD_BAR_M
    crucible_carbon: float | None = None
    quench_medium: str = "water"
    part_diameter: float = 0.005
    forge_peak_C: float | None = None
    forge_cycles: int = 0


def reference_recipe(product: pd.Product) -> ArcRecipe:
    """The recipe that **wins** ``product`` — the arc's analogue of the gauntlet's "recommended" options.

    Each product needs a different one (that is the slice's finding), so there is no single reference run:
    wrought iron needs nothing but a clean feedstock; blister needs a full cementation; crucible steel needs
    a melt at a carbon that hardens; wootz needs a hypereutectoid melt **and** a forging schedule inside the
    window that carbon puts it in. ``test_game_arc.py`` pins that each of these actually wins.
    """
    if product in (pd.WROUGHT_IRON, pd.BLISTER_STEEL, pd.CRUCIBLE_STEEL):
        # The same default 10-day pack serves all three: it converts the bar through (no sap), lands the
        # blister inside the measured range, and melts to ~0.98 %C — which hardens. Crucible steel adds
        # **no** charcoal: Huntsman melted the blister bars as they were, and the crucible's job was to make
        # them one material, not to carburize them. (Cementing FURTHER is a real way to lose: past ~1.06 %C
        # the melt is too carbon-rich to harden well, because Ms falls and austenite is retained — which is
        # why crucible tool steel sat near 1 %C and not at 1.4.)
        return ArcRecipe()
    # Compared by value, never by identity: Streamlit's selectbox hands back a *copy* of the chosen option.
    if product == pd.WOOTZ:
        # The wootz route is the one that DOES charge carbon in the crucible (iron + charcoal, historically
        # without a cementation step at all). 1.5 %C puts A_cm at ~957 °C, so the cited 50–100 °C-below
        # window is ~857–907 °C; forge at its midpoint for the cited minimum cycles. The window is READ
        # from the engine, never hardcoded.
        from steel import wootz as wz
        lo, hi = wz.forging_window(1.50)
        return ArcRecipe(crucible_carbon=1.50,
                         forge_peak_C=0.5 * (lo + hi), forge_cycles=wz.MIN_FORGING_CYCLES + 2)
    raise KeyError(f"no reference recipe for {product.key!r}")


# --------------------------------------------------------------------------- #
# 2. The stages — each a sealed seam reading the recipe
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class ArcStage:
    """One turn of the arc: a seam that advances the state, plus its display name and knobs."""

    name: str
    run: Callable[["ArcState"], "ArcState"]
    blurb: str
    knobs: tuple[str, ...] = ()


def _consolidate(state: "ArcState") -> "ArcState":
    """Hammer the spongy bloom into a bar — and find out whether the fuel's sulfur lets you.

    :func:`steel.hot_work.hot_work` is the sealed seam: free sulfur (Mn:S below the stoichiometric ratio)
    forms a liquid Fe–FeS film at the forging heat and the bar tears apart. Charcoal iron survives it;
    coal-smelted iron does not.
    """
    return replace(state, heat=hw.hot_work(state.heat, state.recipe.forge_temp_C))


def _cement(state: "ArcState") -> "ArcState":
    """Pack the bar in charcoal and hold it at a red heat for days — carbon soaks in from the surface.

    The one engine seam this slice promoted (:func:`steel.carburize.carburize_bar_onto`): the sealed
    diffusion solve, re-based onto the live trail. It returns the profile as well as the heat, and the
    profile is what the blister judge reads — the ``Heat`` alone cannot carry a gradient.
    """
    heat, profile = cb.carburize_bar_onto(
        state.heat,
        T_carburize=state.recipe.cement_T,
        t_hours=state.recipe.cement_days * 24.0,
        half_thickness=state.recipe.bar_thickness / 2.0,
    )
    return replace(state, heat=heat, profile=profile)


def _crucible(state: "ArcState") -> "ArcState":
    """Break the blister bars up, melt them in a sealed crucible, and pour an even ingot.

    What is **computed** here is nothing new: the heat already carries the profile's *conserved* mean carbon
    (:func:`steel.carburize.carburize_bar_onto` sets it from the engine's own mass balance), so melting is
    the moment that mean becomes physically real — the gradient is gone and the composition vector is
    finally honest. What is **asserted** is the optional charcoal addition: if the recipe names a target
    carbon, the melt is taken there by a stated mass balance, not by a dissolution model.
    """
    recipe = state.recipe
    heat = state.heat
    before = heat.composition.C

    # Melting DESTROYS the gradient — that is what the crucible was for. So a bar that came out of the pack
    # with a soft 'sap' centre is genuinely rescued here, and the flag must be **cleared with a stated
    # reason** rather than riding silently on a heat the judge then calls sound. (Huntsman's whole point:
    # blister bars were of unreliable, variable carbon, and melting made them one material.)
    laundered = heat.has_defect(cb.SAP_CORE)
    defects = tuple(d for d in heat.defects if d != cb.SAP_CORE)

    if recipe.crucible_carbon is None:
        target = before
        added = ""
    else:
        target = float(recipe.crucible_carbon)
        if target < before:
            # Dilution would need wrought iron this run never made. Melting cannot un-carburize a bar, so
            # the seam refuses rather than quietly inventing the material.
            raise ValueError(
                f"cannot melt a {before:.2f} %C bar down to {target:.2f} %C — the crucible can ADD carbon "
                f"(charcoal) but diluting needs wrought iron this heat never made"
            )
        added = (f", charcoal added to bring it from {before:.2f} to {target:.2f} %C "
                 f"(a stated mass balance, not a dissolution model)") if target > before else ""

    summary = (f"melt and pour — the cementation gradient is destroyed and the bar becomes one material at "
               f"its conserved mean {before:.2f} %C{added}"
               + ("; the soft 'sap' centre goes with it — this is what the crucible was FOR" if laundered
                  else "")
               + " (cross-section only; variation along the bar is not modelled)")
    step = ProcessStep("crucible", summary, in_spec=None, flags_added=())
    return replace(state, heat=heat.evolve(step, composition=replace(heat.composition, C=target),
                                           defects=defects))


def _wootz_forge(state: "ArcState") -> "ArcState":
    """Cycle the bar just below the carbide solvus, again and again, until the pattern rises.

    :func:`steel.wootz.wootz_pattern_check` is the sealed seam and it raises its own flag when the bar was
    *forged as wootz* but the ore had no carbide former — the signed miss, off-spec for lacking a good
    impurity.
    """
    from steel import wootz as wz

    ore = state.ore
    heat = wz.wootz_pattern_check(
        state.heat, v_ppm=ore.v_ppm,
        forge_peak_C=state.recipe.forge_peak_C, forge_cycles=state.recipe.forge_cycles,
    )
    return replace(state, heat=heat)


#: The arc's stages, in carbon order. Each one's *end* is a product (:data:`game.products.PRODUCTS`).
ARC_STAGES: tuple[ArcStage, ...] = (
    ArcStage("consolidate", _consolidate,
             "Hammer the bloom solid. The fuel's sulfur decides whether the bar holds together.",
             knobs=("forge_temp_C",)),
    ArcStage("cement", _cement,
             "Pack the bars in charcoal at a red heat for days — carbon soaks in from the surface inward.",
             knobs=("cement_days", "cement_T", "bar_thickness")),
    ArcStage("crucible", _crucible,
             "Melt the bars in a sealed crucible so the carbon evens out, and pour an ingot.",
             knobs=("crucible_carbon",)),
    ArcStage("wootz-forge", _wootz_forge,
             "Cycle the ingot just below the carbide solvus until the watered pattern develops.",
             knobs=("forge_peak_C", "forge_cycles")),
)


# --------------------------------------------------------------------------- #
# 3. The state — the live Heat + the profile + the cursor
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class ArcState:
    """The persistable arc state — frozen, like :class:`~steel.heat_state.Heat` and ``GameState``.

    ``profile`` is the cementation carbon profile once that stage has run (``None`` before it): the
    gradient the blister judge needs and the ``Heat`` cannot hold. ``target`` is the product the player is
    trying to make — it decides how far :attr:`done` lets the chain run.
    """

    heat: Heat
    recipe: ArcRecipe
    ore: pd.ArcOre
    fuel: pd.Fuel
    target: pd.Product
    stage: int = 0
    profile: object | None = None
    educational: bool = False

    @property
    def done(self) -> bool:
        """``True`` when the chain has run as far as the chosen product needs."""
        return self.stage >= self.target.stages

    @property
    def next_stage(self) -> ArcStage | None:
        """The stage the next :func:`advance` will run, or ``None`` when the product is finished."""
        return None if self.done else ARC_STAGES[self.stage]


def new_arc(*, ore: pd.ArcOre | None = None, fuel: pd.Fuel | None = None,
            product: pd.Product | None = None, recipe: ArcRecipe | None = None,
            educational: bool = False) -> ArcState:
    """Smelt a bloom and start the arc, with the cursor at the first stage.

    The origin is the **bloom**: the ore's asserted backbone carrying the fuel's sulfur, with an origin step
    that says outright which part of it is computed and which is stated (:func:`game.products.bloom_note`).
    A "restart" is just calling this again.
    """
    ore = pd.SWEDISH_ORE if ore is None else ore
    fuel = pd.CHARCOAL if fuel is None else fuel
    product = pd.DEFAULT_PRODUCT if product is None else product
    recipe = reference_recipe(product) if recipe is None else recipe

    comp = pd.bloom_charge(ore, fuel)
    summary = (f"{ore.name} on {fuel.name}: a solid bloom at {comp.C:.2f} %C, "
               f"P {comp.P:.3f} %, S {comp.S:.3f} %. {pd.bloom_note()}")
    origin = ProcessStep("bloomery smelt", summary, in_spec=None, flags_added=())
    heat = Heat(composition=comp, temperature_C=1200.0, history=(origin,))
    return ArcState(heat=heat, recipe=recipe, ore=ore, fuel=fuel, target=product,
                    educational=educational)


def advance(state: ArcState) -> ArcState:
    """Run the next stage and return a new :class:`ArcState` (one turn).

    Raises :class:`RuntimeError` if the chosen product is already finished (the caller checks
    :attr:`ArcState.done` first).
    """
    if state.done:
        raise RuntimeError(f"the {state.target.name} is finished — no stage left to advance")
    stage = ARC_STAGES[state.stage]
    return replace(stage.run(state), stage=state.stage + 1)


def play_arc(*, ore: pd.ArcOre | None = None, fuel: pd.Fuel | None = None,
             product: pd.Product | None = None, recipe: ArcRecipe | None = None,
             educational: bool = False) -> ArcState:
    """Run a whole arc to the chosen product — the headless driver the demo and the tests use."""
    state = new_arc(ore=ore, fuel=fuel, product=product, recipe=recipe, educational=educational)
    while not state.done:
        state = advance(state)
    return state


# --------------------------------------------------------------------------- #
# 4. The verdict — dispatch to the product's own judge
# --------------------------------------------------------------------------- #
def judge(state: ArcState) -> pd.Verdict:
    """Judge the finished product **by its own win condition** — the slice's whole point.

    Reads, never mutates: the judges run the consequence engines on the finished piece and report, exactly
    as the converter route's post-mortem does, so the arc's provenance trail stays a faithful record of what
    was *done* rather than of what was *checked*.
    """
    if not state.done:
        raise RuntimeError("the product is not finished yet — advance to the end before judging")
    target = state.target
    if target == pd.WROUGHT_IRON:
        return pd.judge_wrought_iron(state.heat, state.recipe)
    if target == pd.BLISTER_STEEL:
        return pd.judge_blister_steel(state.heat, state.profile, state.recipe)
    if target == pd.CRUCIBLE_STEEL:
        return pd.judge_crucible_steel(state.heat, state.recipe)
    if target == pd.WOOTZ:
        return pd.judge_wootz(state.heat, state.ore, state.recipe)
    raise KeyError(f"no judge for product {target.key!r}")


def final_readout(state: ArcState) -> dict:
    """The finished-product readout — verdict + trail, all formatting here so the UI only forwards it."""
    verdict = judge(state)
    return {
        "product": verdict.product.key,
        "name": verdict.product.name,
        "won": verdict.won,
        "headline": verdict.headline,
        "failures": list(verdict.failures),
        "notes": list(verdict.notes),
        "win_condition": verdict.product.win,
        "carbon": float(state.heat.composition.C),
        "label": state.heat.label(),
        "ore": state.ore.name,
        "fuel": state.fuel.name,
        "trail": [
            {
                "name": s.name,
                "summary": s.summary,
                "mark": "·" if s.in_spec is None else ("✓" if s.in_spec else "✗"),
            }
            for s in state.heat.history
        ],
    }
