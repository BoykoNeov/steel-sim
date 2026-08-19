"""``game.products`` — the different-product methods: ores, fuels, and **four win conditions** (Slice 3).

Slices 0–2 played **one product**: modern 4140, judged by one spec (through-hardened, on grade, no
consequence defect). That is the right judge for an alloy steel and the **wrong** judge for everything
before it — a bloomery cannot make hardenable alloy steel at all, so grading it against 4140 was the one
place the game *misrepresented* the physics. Slice 2 named that ceiling (``presets.BLOOMERY_NOTE``); this
module closes it.

The reframe (``game.md`` §6, Slice 3): the four deferred §15.2 methods are **not** four parallel presets —
they are **one historical arc in carbon order**, each step consuming the previous step's product:

    bloom  →(consolidate)→  WROUGHT IRON  →(cement)→  BLISTER STEEL  →(crucible melt)→  CAST STEEL
                                                                      ↘(V-bearing ore + cyclic forging)→ WOOTZ

:mod:`game.arc` drives that chain; this module holds what the player *chooses* (ore, fuel, product) and —
the load-bearing part — **what counts as winning each product**. The four win conditions are genuinely
different, and that is a *finding*, not a design flourish: probing showed the martensite **fraction** falls
as carbon rises (Ms drops, retained austenite rises — real physics), so the modern route's 90 % martensite
spec would **fail a perfectly good crucible steel for a correct reason**.

    wrought iron  — forgeable and tough      (it must NOT harden; that is the point of it)
    blister steel — converted through        (did the carbon reach the centre, or is there still 'sap'?)
    cast steel    — hard and uniform         (it takes a hardening heat; the wrought bar could not)
    wootz         — the pattern develops     (three cited gates, judged on none of the above)

Where the numbers come from — and the two that are *specs*, not physics
----------------------------------------------------------------------
Every verdict is a sealed engine's own read (:func:`steel.hot_work.hot_work`,
:func:`steel.heat_state.cold_short_check`, :func:`steel.carburize.carburize_bar_onto`,
:func:`steel.sweep.evaluate`, :func:`steel.wootz.wootz_assessment`). Two thresholds here are **product
specs** — game-layer targets of the same class as :data:`steel.heat_state.MIN_MARTENSITE_SPEC` or a grade
window, *not* physics constants: :data:`TOOL_HARDNESS_HV` (what "hard enough to be an edge tool" means) and
the blister landing range :data:`BLISTER_MEAN_C_MIN` / :data:`BLISTER_MEAN_C_MAX`, which is taken from
**measured** blister bars (see below) rather than invented.

The measured anchor (the sourcing gate's real payoff — it returned no tooth, but it did return data)
------------------------------------------------------------------------------------------------------
R J Mackenzie & J A Whiteman, *"Why pay more? An archaeometallurgical investigation of 19th-century Swedish
wrought iron and Sheffield blister steel"*, **Historical Metallurgy 40(2) (2006) 138–149** (open access):
ICP bulk analysis and quantitative metallography of 10 wrought-iron and 10 blister-steel bars, two of them
cementation conversions the author ran himself. It supplies:

* the **clean ore's composition, measured**: Swedish Dannemora/Öregrund bar iron at **C 0.06–0.12 %,
  P 0.006–0.011 %, S 0.001–0.004 %, Mn ≤ 0.12 %** (Table 3) — so :data:`SWEDISH_ORE` is cited, not guessed;
* the **blister landing range, measured**: finished bars at **0.25, 0.46, 1.01, 1.45 %C** — and this
  range is corroborated by a completely independent record. The 1830 *Edinburgh Encyclopædia* account of
  Sheffield practice reports the bars gaining "from four to twelve oz per cwt, or on an average 1 part in
  224" in the pack, which converts to a **mean carbon uptake of 0.22–0.67 wt%, averaging 0.45**; Mackenzie
  & Whiteman's own two conversions went 0.06 → **0.25** and **0.46 %C**, i.e. uptakes of 0.19 and 0.40. A
  period *mass-balance* and a modern *ICP analysis*, some 175 years apart, land on the same 0.2–0.5 % band —
  which is what makes this a defensible range rather than one paper's table;
* the **'sap'** phenomenon itself — a high-carbon envelope around a low-carbon centre, photographed
  (Figs 3, 11, 12) — which is exactly the gradient :func:`steel.carburize.carburize_bar_onto` computes.

What this module does **not** claim (``game.md`` §6 honesty ledger)
------------------------------------------------------------------
* **The bloom's composition is asserted, not derived.** F1 (:mod:`steel.reduction`) gives the
  *thermodynamics* of the reduction — read live in :func:`bloom_note` — not the product's carbon; the
  solid-state, low-contact bloomery regime is the §4 transport wall. Same posture as every ore backbone.
* **No dephosphorization claim is made for the bloomery** — which is *not* the same as "a bloomery cannot
  remove phosphorus" (real fayalitic slag does take some). Running the repo's Healy partition hundreds of
  kelvin below its fit would be a temperature artefact, the strawman the B3 second-slag leg rejected.
* **The phosphorus verdict must survive the flagged slope.** :data:`steel.grain.ITT_K_P` is a *flagged
  bracket* (ADR 0010), so the ore phosphorus levels here were **set by sweeping it** (400–780 °C/wt%): both
  ores sit on a shelf where the verdict does not move at either end, and the ambiguous 0.15–0.25 % band is
  deliberately **not offered**. ``test_game_arc.py`` pins that invariance.
* **Slag stringers are not modelled** — wrought iron's defining feature. Mackenzie & Whiteman measure
  5 ± 1 % slag by volume (Walloon iron) vs 10 ± 4 % (Lancashire), falling to 1.2 % / 2.5 % after conversion;
  this model is blind to that axis entirely.
* **The crucible homogenizes the CROSS-SECTION only.** Doncaster (1967, cited in the same paper) attributes
  Huntsman's move to crucible melting to carbon varying **along the bar's length** ("from foot to foot"),
  which is inhomogeneity of the wrought bar itself, not diffusion — out of scope here.
* **The back end austenitizes fully**, so a hypereutectoid melt reads *soft* on a water quench (retained
  austenite, Ms below room temperature). That is real physics for a fully-dissolved 1.2 %C steel, but real
  hypereutectoid practice hardens from *below* A_cm with carbide undissolved. Named ceiling — and the reason
  wootz is judged on its **pattern**, never on hardness.

Pure data + judges — no streamlit, no matplotlib (the ``app.py`` three-layer firewall).
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from steel import carburize as cb
from steel import hot_work as hw
from steel import reduction as rd
from steel import wootz as wz
from steel.heat_state import COLD_SHORT, Heat, cold_short_check
from steel.sweep import Steel, evaluate

if TYPE_CHECKING:                                    # avoid an arc↔products import cycle at module load
    from .arc import ArcRecipe


# --------------------------------------------------------------------------- #
# 1. The feedstock — ore (phosphorus + the trace carbide former) and fuel (sulfur)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class ArcOre:
    """A bloomery ore: the tramp **phosphorus** it carries, and the trace **carbide former** (the wootz gate).

    ``backbone`` is the asserted bloom composition (see the module note — F1 explains *why* the carbon is
    low, it does not compute it); sulfur is left at zero here because in this arc sulfur comes from the
    **fuel**, not the ore, which is the historically load-bearing distinction. ``v_ppm`` is the trace
    vanadium the ore carries — invisible to every other product and decisive for wootz
    (:data:`steel.wootz.V_BANDING_MIN_PPM`).
    """

    name: str
    backbone: Steel
    v_ppm: float
    note: str

    @property
    def P(self) -> float:
        """Tramp phosphorus on the bloom (wt %)."""
        return self.backbone.P


@dataclass(frozen=True)
class Fuel:
    """The smelting fuel — and therefore the bloom's **sulfur**, the red-shortness lever.

    Charcoal carries essentially no sulfur; mineral coal does, and it goes into the iron. This is the
    historical complaint about coal-smelted iron in one field.
    """

    name: str
    sulfur_pct: float
    note: str


#: The clean ore — **measured**, not guessed: Swedish Dannemora/Öregrund bar iron as analysed by ICP in
#: Mackenzie & Whiteman 2006, Table 3 (C 0.06 %, P 0.006–0.011 %, Mn ≤ 0.12 %). Phosphorus 0.010 % sits far
#: down the *ductile* shelf of the ``ITT_K_P`` sweep, so the "tough" verdict holds at either end of the
#: flagged bracket. Carries no vanadium — which is exactly why a Sheffield crucible melt makes fine steel
#: and never makes a pattern.
SWEDISH_ORE = ArcOre(
    "Swedish charcoal ore (Dannemora)",
    Steel(C=0.06, Mn=0.05, Si=0.03, Ni=0.0, Cr=0.0, Mo=0.0, P=0.010, S=0.0),
    v_ppm=0.0,
    note="the scarce clean magnetite the Sheffield steelmakers paid a premium for — low phosphorus, low "
         "sulfur, and no trace carbide former at all.",
)

#: The phosphoric bog ore — the ordinary iron most of the world smelted. P 0.40 % is squarely inside the
#: documented range for phosphoric bloomery iron and sits far up the *brittle* shelf of the ``ITT_K_P``
#: sweep, so "cold-short" holds at either end of the flagged bracket (the ambiguous 0.15–0.25 % band is
#: deliberately not offered as a choice).
BOG_ORE = ArcOre(
    "Phosphoric bog ore",
    Steel(C=0.06, Mn=0.05, Si=0.03, Ni=0.0, Cr=0.0, Mo=0.0, P=0.400, S=0.0),
    v_ppm=0.0,
    note="the common phosphoric ore — smelts easily and makes iron that is strong, cheap, and brittle in "
         "the cold. No converter exists yet to take the phosphorus out.",
)

#: The wootz ore — clean of phosphorus *and* carrying the trace vanadium the Damascus pattern needs. The
#: signed good impurity: a modern clean-steel spec would reject it, and the wootz smith requires it
#: (:mod:`steel.wootz`).
WOOTZ_ORE = ArcOre(
    "Indian magnetite (V-bearing)",
    Steel(C=0.06, Mn=0.05, Si=0.03, Ni=0.0, Cr=0.0, Mo=0.0, P=0.020, S=0.0),
    v_ppm=60.0,
    note="the south-Indian ore behind wootz — clean, and carrying ~60 ppm vanadium, the trace 'impurity' "
         "that makes the watered pattern possible.",
)

#: The ores, in the order the UI offers them.
ARC_ORES: tuple[ArcOre, ...] = (SWEDISH_ORE, BOG_ORE, WOOTZ_ORE)

#: Charcoal — the clean fuel. Sulfur low enough that the bloom's manganese ties it as MnS.
CHARCOAL = Fuel("Charcoal", 0.005,
                "wood charcoal carries almost no sulfur — which is why charcoal iron was prized long "
                "after coal was cheaper.")

#: Mineral coal — cheap, plentiful, and sulfurous. The sulfur goes into the iron and the bar tears apart
#: under the hammer (:func:`steel.hot_work.hot_work`).
MINERAL_COAL = Fuel("Mineral coal", 0.040,
                    "cheap and plentiful, but its sulfur goes straight into the bloom — the classic "
                    "complaint about coal-smelted iron.")

#: The fuels, in the order the UI offers them.
FUELS: tuple[Fuel, ...] = (CHARCOAL, MINERAL_COAL)


# --------------------------------------------------------------------------- #
# 2. The products — four exit points on one chain, four win conditions
# --------------------------------------------------------------------------- #
#: **A product spec, not a physics constant** (the class of :data:`steel.heat_state.MIN_MARTENSITE_SPEC`):
#: what "hard enough to hold an edge" means for the crucible-steel product. ≈ 55 HRC.
TOOL_HARDNESS_HV: float = 600.0

#: The blister landing range — **measured** blister bars run 0.25 → 1.45 %C (Mackenzie & Whiteman 2006,
#: Table 3). A conversion that lands outside that is not blister steel: below, the bars are barely
#: converted; above, they are past anything the analysed bars reached.
BLISTER_MEAN_C_MIN: float = 0.25
BLISTER_MEAN_C_MAX: float = 1.45


@dataclass(frozen=True)
class Product:
    """One exit point on the arc — how far the chain runs, and what counts as winning there."""

    key: str
    name: str
    stages: int                  # how many arc stages to run to reach this product
    blurb: str
    win: str                     # what a win means, in one line
    tag: str                     # the same, in three or four words (for chips and figure labels)


WROUGHT_IRON = Product(
    "wrought", "Wrought iron", 1,
    "Smelted in the solid state and consolidated under the hammer: low-carbon, slag-laden iron. The "
    "material of nails, chains, gates and anchors for three thousand years.",
    "a bar that forges soundly and is tough in the cold. It will not harden — that is not a failure, it "
    "is what wrought iron is.",
    "forgeable and tough",
)
BLISTER_STEEL = Product(
    "blister", "Blister steel", 2,
    "Wrought bars packed in charcoal and held at a red heat for days, until carbon has soaked in from the "
    "surface. Named for the blisters the escaping gas raises on the bars.",
    "carbon that has reached the centre of the bar. Stop too early and the middle is still soft iron — "
    "the period name for that core is 'sap'.",
    "carbon reached the centre",
)
CRUCIBLE_STEEL = Product(
    "crucible", "Crucible cast steel", 3,
    "Huntsman's answer, 1740s: melt the blister bars in a sealed clay crucible so the carbon evens out, "
    "and pour a homogeneous ingot. The first steel that was the same all the way through.",
    "a bar that takes a hardening heat and comes out hard — the thing the wrought iron it started as "
    "could never do.",
    "hard enough to cut",
)
WOOTZ = Product(
    "wootz", "Wootz (Damascus)", 4,
    "The crucible route run with a V-bearing ore to an ultra-high carbon, then forged in cycles just "
    "below the carbide solvus until the watered pattern appears.",
    "the pattern. Not hardness, not toughness — three gates must all hold, and a clean ore fails the "
    "middle one no matter how well you forge.",
    "the pattern appears",
)

#: The product ladder, in carbon order = the order the arc reaches them.
PRODUCTS: tuple[Product, ...] = (WROUGHT_IRON, BLISTER_STEEL, CRUCIBLE_STEEL, WOOTZ)

#: The default product — the first exit point (the whole arc starts as a bloomery).
DEFAULT_PRODUCT = WROUGHT_IRON


def product_for(key: str) -> Product:
    """The :class:`Product` with this key. Raises ``KeyError`` for an unknown one."""
    for p in PRODUCTS:
        if p.key == key:
            return p
    raise KeyError(f"unknown product {key!r} — known: {[p.key for p in PRODUCTS]}")


# --------------------------------------------------------------------------- #
# 3. The bloom origin — asserted composition, live-read rationale
# --------------------------------------------------------------------------- #
def bloom_note() -> str:
    """Why a bloomery makes low-carbon iron — with the F1 number read **live** from the sealed engine.

    The carbon/wüstite crossover (:func:`steel.reduction.crossover_temperature`) is the honest part: above
    it, carbon reduces iron oxide, which is why a bloomery works at all. What it does *not* do is set the
    product's carbon — the solid-state, low-contact bloomery regime is the transport wall this repo does not
    cross, so the bloom composition is **asserted** (like every ore backbone), not computed.
    """
    crossover = rd.crossover_temperature(rd.REACTIONS["C->CO"], rd.REACTIONS["Fe->FeO"])
    return (
        f"Carbon reduces iron oxide above {crossover:.0f} °C (the F1 C/CO crossover, read live from "
        f"steel.reduction) — so a charcoal fire can make iron without ever melting it. But the metal never "
        f"pools: it gathers as a pasty bloom in contact with slag, so it picks up little carbon. The bloom's "
        f"composition here is a stated historical composition, NOT a computed one."
    )


def bloom_charge(ore: ArcOre, fuel: Fuel) -> Steel:
    """The bloom's composition: the ore's backbone with the **fuel's** sulfur written into it."""
    return replace(ore.backbone, S=fuel.sulfur_pct)


# --------------------------------------------------------------------------- #
# 4. The verdicts — one judge per product, each reading only its own engines
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Verdict:
    """What the finished product is judged to be — and why, in the engines' own numbers.

    ``failures`` are the reasons it is not the thing it was meant to be (empty ⇒ won); ``notes`` are true
    observations that are *not* failures — most importantly "this will not harden", which is a fact about
    wrought iron rather than a defect in it.
    """

    product: Product
    won: bool
    headline: str
    failures: tuple[str, ...]
    notes: tuple[str, ...]

    def as_dict(self) -> dict:
        return {
            "product": self.product.key,
            "name": self.product.name,
            "won": self.won,
            "headline": self.headline,
            "failures": list(self.failures),
            "notes": list(self.notes),
        }


def _article(word: str) -> str:
    """``"an oil"`` / ``"a water"`` — display grammar only."""
    return f"{'an' if word[:1].lower() in 'aeiou' else 'a'} {word}"


def _red_short(part: Heat, forge_temp_C: float) -> str | None:
    """The shared forging gate: no product survives a bar that tears apart under the hammer."""
    a = hw.red_short_assessment(part.composition.Mn, part.composition.S, forge_temp_C)
    if not a.red_short:
        return None
    return (f"red-short — free sulfur {a.free_sulfur_pct:.3f} % (Mn:S {a.mn_s_ratio:.2f}, below the 1.71 "
            f"stoichiometric ratio) forms a liquid film at the {forge_temp_C:.0f} °C forging heat: the bar "
            f"crumbles under the hammer")


def judge_wrought_iron(part: Heat, recipe: "ArcRecipe") -> Verdict:
    """Wrought iron: **forgeable and tough** — and honestly reported as unhardenable.

    Two ways to lose, both the feedstock's doing rather than the smith's: the fuel's sulfur (red-short, it
    will not forge) and the ore's phosphorus (cold-short, it is brittle in the hand). The phosphorus read is
    :func:`steel.heat_state.cold_short_check`, squarely inside its **normalized ferrite-pearlite** domain
    here — better in-domain for wrought iron than for the quenched alloy steel of the modern route.
    """
    failures, notes = [], []
    rs = _red_short(part, recipe.forge_temp_C)
    if rs:
        failures.append(rs)

    cs = cold_short_check(part)
    if cs.has_defect(COLD_SHORT):
        failures.append(f"cold-short — {cs.history[-1].summary}")
    else:
        notes.append(f"tough in the cold — {cs.history[-1].summary}")

    # The emergent contrast, reported as a fact and never as a failure: run the same back end the alloy
    # route uses and show that there is nothing here to harden.
    o = evaluate(part.as_steel(), medium=recipe.quench_medium, diameter=recipe.part_diameter)
    notes.append(
        f"will not harden — quenched in {recipe.quench_medium} it reaches {o.result.martensite:.0%} "
        f"martensite, {o.HV:.0f} HV. At {part.composition.C:.2f} %C there is almost no carbon to trap. "
        f"This is wrought iron working as intended, not a defect."
    )

    won = not failures
    headline = ("SOUND wrought iron — forges clean and stays tough" if won
                else "SPOILED — " + "; ".join(f.split(" — ")[0] for f in failures))
    return Verdict(WROUGHT_IRON, won, headline, tuple(failures), tuple(notes))


def judge_blister_steel(part: Heat, profile, recipe: "ArcRecipe") -> Verdict:
    """Blister steel: **converted through** — did the carbon reach the centre, or is there still 'sap'?

    The judge needs the *gradient*, which a ``Heat``'s single composition vector cannot carry — hence the
    profile alongside (``game.md`` §6). The centre threshold is the engine's own effective-case level
    (:data:`steel.carburize.CASE_DEPTH_CARBON`), never a number invented here; the mean-carbon band is the
    **measured** landing range of real blister bars.
    """
    failures, notes = [], []
    rs = _red_short(part, recipe.forge_temp_C)
    if rs:
        failures.append(rs)

    centre = float(profile.C[-1])
    surface = float(profile.C[0])
    mean = float(part.composition.C)

    if part.has_defect(cb.SAP_CORE):
        failures.append(
            f"sap core — the centre is still {centre:.2f} %C, below the {cb.CASE_DEPTH_CARBON:.2f} % "
            f"effective-case level: carbon soaked into the outside ({surface:.2f} %C) but never reached "
            f"the middle. Longer, or hotter, or thinner bars."
        )
    if mean < BLISTER_MEAN_C_MIN:
        failures.append(f"barely converted — {mean:.2f} %C overall, under the {BLISTER_MEAN_C_MIN:.2f} % "
                        f"floor of the measured blister bars: this is still iron, not steel")
    elif mean > BLISTER_MEAN_C_MAX:
        failures.append(f"over-converted — {mean:.2f} %C overall, past the {BLISTER_MEAN_C_MAX:.2f} % "
                        f"ceiling of the measured blister bars: burnt steel, brittle and unforgeable")

    notes.append(f"carbon runs {surface:.2f} %C at the surface to {centre:.2f} %C at the centre "
                 f"(spread {surface - centre:.2f} %C) — the gradient is what blister steel IS; the bars "
                 f"were graded by breaking them and reading the fracture.")

    won = not failures
    headline = ("BLISTER STEEL — converted through" if won
                else "SPOILED — " + "; ".join(f.split(" — ")[0] for f in failures))
    return Verdict(BLISTER_STEEL, won, headline, tuple(failures), tuple(notes))


def judge_crucible_steel(part: Heat, recipe: "ArcRecipe") -> Verdict:
    """Crucible cast steel: **it hardens** — the thing the wrought bar it started as could not do.

    Judged on **hardness**, not on the alloy route's martensite fraction: above ~0.6 %C the martensite
    *fraction* falls as carbon rises (Ms drops, retained austenite rises) — real physics that would fail a
    good crucible steel for a correct reason. Phosphorus is **not** read here: the cold-short law is a
    normalized ferrite-pearlite one and a quenched high-carbon steel is outside it (the domain gate that
    ADR 0010 made this repo careful about).
    """
    failures, notes = [], []
    rs = _red_short(part, recipe.forge_temp_C)
    if rs:
        failures.append(rs)

    o = evaluate(part.as_steel(), medium=recipe.quench_medium, diameter=recipe.part_diameter)
    if o.HV < TOOL_HARDNESS_HV:
        failures.append(
            f"too soft to hold an edge — {o.HV:.0f} HV after {_article(recipe.quench_medium)} quench, under the "
            f"{TOOL_HARDNESS_HV:.0f} HV tool spec ({o.result.martensite:.0%} martensite at "
            f"{part.composition.C:.2f} %C)"
        )
    else:
        notes.append(f"hardens — {o.HV:.0f} HV, {o.result.martensite:.0%} martensite at "
                     f"{part.composition.C:.2f} %C after a {recipe.quench_medium} quench")

    notes.append("uniform through the section — melting evened out the cementation gradient. (The "
                 "cross-section only: the variation ALONG a blister bar, which is what actually drove "
                 "Huntsman to the crucible, is not modelled here.)")

    won = not failures
    headline = ("CRUCIBLE CAST STEEL — hard and uniform" if won
                else "SPOILED — " + "; ".join(f.split(" — ")[0] for f in failures))
    return Verdict(CRUCIBLE_STEEL, won, headline, tuple(failures), tuple(notes))


def judge_wootz(part: Heat, ore: ArcOre, recipe: "ArcRecipe") -> Verdict:
    """Wootz: **the pattern develops** — three cited gates, and hardness is not one of them.

    :func:`steel.wootz.wootz_assessment` owns the physics (Verhoeven & Pendray): hypereutectoid carbon for a
    proeutectoid cementite network, a trace carbide former above the vanadium threshold, and cyclic forging
    in the window 50–100 °C below A_cm. All three must hold; the ore decides the second one before the smith
    touches the bar.
    """
    failures, notes = [], []
    rs = _red_short(part, recipe.forge_temp_C)
    if rs:
        failures.append(rs)

    a = wz.wootz_assessment(
        part.composition.C, v_ppm=ore.v_ppm,
        forge_peak_C=recipe.forge_peak_C, forge_cycles=recipe.forge_cycles,
    )
    if not a.patterned:
        failures.append(a.verdict)
    else:
        notes.append(a.verdict)

    if a.acm_C is not None:
        lo, hi = wz.forging_window(part.composition.C)
        notes.append(f"at {part.composition.C:.2f} %C the carbide solvus (A_cm) is {a.acm_C:.0f} °C, so the "
                     f"forging window is {lo:.0f}–{hi:.0f} °C — it MOVES with the carbon, which is why a "
                     f"schedule copied from another heat misses.")

    won = not failures
    headline = ("WOOTZ — the watered pattern develops" if won
                else "NO PATTERN — " + "; ".join(f.split(" — ")[0] for f in failures))
    return Verdict(WOOTZ, won, headline, tuple(failures), tuple(notes))
