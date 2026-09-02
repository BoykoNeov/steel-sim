"""The posture registry — every non-validated constant the engines carry, in one machine-readable table.

*Where does the honesty live?* Until now, in prose: each module's docstring says which of its numbers are
**cited** (teeth), which are **calibrated** (a knob set against a benchmark), which are **flagged**
(a representative value inside a documented bracket), which are **representative** (a typical property,
never fitted), and which are **labelled specs** (a design line, not physics). That prose is correct and
careful — and scattered across sixty modules and as many memory notes, so nothing can *check* it. This
module is the ledger: one :class:`Posture` per constant that is **not** validated, pointing at the live
module attribute, with its tier, unit, documented bracket (or the honest ``None``), what it does, where
the value comes from, and whether it may ever sit on a pass/fail line.

Why a registry, not a comment (the two rules it makes enforceable):

1. **A flagged coefficient may be reported, never used as a verdict threshold.** The game's Slice 3
   learned this the hard way (``docs/memory/game-slice3-built.md``): a cold-short win/lose verdict rode
   on :data:`steel.grain.ITT_K_P`, which ADR 0010 leaves a *bracket* (400–780 °C/wt%), so any threshold
   inside the bracket would have been an arbitrary digit deciding the game. The fix was to **sweep the
   bracket and let the sweep set the data** — every offered ore sits where the verdict is the same at
   both ends. :func:`sweep_bracket` is that discipline as a reusable helper, and ``threshold_ok`` records,
   per constant, whether a verdict is allowed to read it at all (only labelled specs say yes).
2. **The value in the ledger must be the value in the engine, and it must sit inside its bracket.**
   ``steel/tests/test_posture.py`` resolves every entry against the live module and checks the bracket,
   so a re-centred constant, a renamed attribute, or a bracket that quietly stopped containing its value
   fails the fast lane instead of drifting for a season.

What is deliberately **not** here: cited constants with teeth (Pickering's coefficients, the Li/KV
factors, the Healy / Sosinsky–Sommerville correlations, the NIST/CODATA thermochemistry, the atlas
read-offs) — those are the validated surface, and their provenance lives in the ``docs/memory/*-source``
notes and the ADRs. Standard properties (ρ, c_p, k, E, ν) are cited handbook values and are likewise
left out. The registry is the *complement*: everything a reader should treat as a lever, a default, or
a band rather than a measured fact.

The rendered ledger is ``docs/posture.md`` (regenerate with ``python -m steel.posture``; the drift
guard in the test suite keeps it in sync, the same loop as the gallery page). No engine imports this
module — it only *reads* them.
"""
from __future__ import annotations

import importlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

_REPO_ROOT = Path(__file__).resolve().parents[1]
LEDGER_PATH = _REPO_ROOT / "docs" / "posture.md"

# The tiers, in descending order of how much a reader may lean on the number. "validated" and "cited"
# are *not* tiers of this registry (see the module docstring) — they are what the registry excludes.
TIERS: dict[str, str] = {
    "calibrated": ("a knob whose *form* is cited but whose magnitude was set against one benchmark; "
                   "carries that benchmark's reach and no more"),
    "flagged": ("a representative value inside a documented bracket; the digit is arbitrary within the "
                "band, so it may be reported but never decide a verdict (sweep the bracket)"),
    "representative": ("a typical property or population value, never fitted to a measurement in this "
                       "repo; the absolute output scales with it, the structural teeth do not"),
    "demonstration": "sets where a standalone illustration sits; nothing in the validated pipeline reads it",
    "fitted-input": ("an input coefficient the *source* optimized from the same class of data the "
                     "correlation predicts — a weak-independence tier, excluded from the clean holdouts"),
    "labelled-spec": ("a design requirement, not physics: the line where a computed *field* becomes a "
                      "*defect*; editable per application, and the one tier a verdict may read"),
}


@dataclass(frozen=True)
class Posture:
    """One non-validated constant: where it lives, what it is, and how far it may be trusted."""

    name: str                       # "module.ATTR" (dotted, under the steel package); "module.ATTR[key]" for dict entries
    tier: str                       # a key of :data:`TIERS`
    unit: str
    bracket: tuple[float, float] | None   # the DOCUMENTED band, or None when none is documented (do not invent one)
    role: str                       # what the number does, one line
    basis: str                      # where the value / bracket comes from (docstring, ADR, memory note)
    threshold_ok: bool = False      # may a pass/fail verdict read it? True only for labelled specs

    @property
    def module(self) -> str:
        return self.name.split(".")[0]

    @property
    def attr(self) -> str:
        return self.name.split(".", 1)[1].split("[")[0]

    @property
    def key(self) -> str | None:
        return self.name.split("[", 1)[1].rstrip("]") if "[" in self.name else None

    def live(self) -> float:
        """The value the engine actually carries right now (import + getattr, never a copy)."""
        mod = importlib.import_module(f"steel.{self.module}")
        obj = getattr(mod, self.attr)
        return float(obj[self.key]) if self.key is not None else float(obj)

    def in_bracket(self) -> bool | None:
        """True/False against the documented bracket; None when no bracket is documented."""
        if self.bracket is None:
            return None
        lo, hi = self.bracket
        return lo <= self.live() <= hi


def _p(name, tier, unit, bracket, role, basis, threshold_ok=False) -> Posture:
    return Posture(name, tier, unit, bracket, role, basis, threshold_ok)


# --------------------------------------------------------------------------- #
# The ledger. Grouped by tier; within a tier by chain order (back end → front end → consequences).
# Brackets are the DOCUMENTED ones (the module's own docstring, an ADR, or a memory note) — an entry
# with no documented band says None rather than inventing one; sweep those by a stated factor.
# --------------------------------------------------------------------------- #
REGISTRY: tuple[Posture, ...] = (
    # ---- flagged: representative inside a documented bracket ---------------------------------------- #
    _p("grain.ITT_K_P", "flagged", "°C per wt% P", (400.0, 780.0),
       "phosphorus' bulk contribution to the Cottrell–Petch DBTT (cold-short)",
       "A2 Outcome A: documented engineering bracket 40–78 °C per 0.1 wt% P (IDOT PRR-174 upper anchor); "
       "ADR 0010 shows the bulk slope is a product of two non-universal factors, so a bracket is the only "
       "honest form. Value deliberately unchanged at 500 (arbitrary within the band)."),
    _p("grain.DEFAULT_N_FREE_PCT", "flagged", "wt%", None,
       "default free nitrogen in the Pickering yield/DBTT pair (√N raises both)",
       "a default, not a measurement: ~50 ppm semi-killed; a clean Al-killed steel ~0.002. Override per call."),
    # ---- calibrated: cited form, magnitude set against one benchmark --------------------------------- #
    _p("kinetics.HARDENABILITY_SCALE", "calibrated", "exponent", None,
       "exponent on the Grossmann potency ratio → the alloy C-curve time shift M (Phase 2b)",
       "set so 4140's Jominy traverse lands in its published band; 1045 ≈ identity falls out. "
       "The Grossmann ratio alone gives ≈6×, this nudges it up (kinetics.py §2b)."),
    _p("kinetics.FERRITE_KINETIC_SCALE", "calibrated", "–", None,
       "KV→project time-base for the proeutectoid-ferrite reaction (Phase 6a)",
       "the largest value keeping a 0.2 %C core inside its published ~30–40 HRC band; larger over-softens "
       "low-C cores, smaller leaves 1045 too deep (kinetics.py §5)."),
    _p("kinetics.PEARLITE_KINETIC_SCALE", "calibrated", "–", None,
       "KV→project time-base for the pearlite reaction (standalone default)",
       "1080 pearlite nose ≈ the frozen ~1 s four-curves nose; unified_kv derives the exact value at "
       "import so the two never drift (kinetics.py §7)."),
    _p("properties.HJ_CONSTANT", "calibrated", "–", None,
       "the Hollomon–Jaffe constant C (T in K, t in h) of the tempering master curve (Phase 3b)",
       "a cited literature value ≈20 for low-alloy steel (Hollomon & Jaffe 1945), defaulted not fitted; "
       "mildly carbon-dependent in the source, left as a per-call override."),
    _p("properties.P_TEMPER_ONSET", "calibrated", "HJ parameter", None,
       "where fractional softening begins on the master curve (≈150 °C / 1 h)",
       "the two breakpoints reproduce the well-known 1 h tempering response of ~0.4 %C martensite "
       "(ASM/Grange charts) — asserted only with loose sanity bands (properties.py §3b)."),
    _p("properties.P_OVERTEMPERED", "calibrated", "HJ parameter", None,
       "the spheroidite floor of the master curve (≈700 °C / 1 h)", "as P_TEMPER_ONSET."),
    _p("grain.YIELD_K_PEARLITE", "calibrated", "MPa per % pearlite", (1.5, 2.5),
       "the pearlite term in the Pickering yield law (Pickering's own equation is ferrite-matrix-controlled)",
       "rule of mixtures: eutectoid pearlite lower-yield 400–450 MPa vs ferrite matrix 200–250 MPa ⇒ "
       "(150–250)/100 MPa per %; NOT tuned to the 5c figure (grain.py §3)."),
    _p("grain.FERRITE_PAGS_RATIO", "calibrated", "–", None,
       "ferrite grain size / prior-austenite grain size at one normalized cooling rate (Phase 5c)",
       "~0.5 is a representative air-cool value; it folds the cooling-rate effect at one rate (the 3c "
       "single-quench move). Changes absolute grain sizes, never the co-benefit direction (grain.py §4)."),
    # ---- demonstration: nothing validated reads it ------------------------------------------------- #
    _p("kinetics.BAINITE_KINETIC_SCALE", "demonstration", "–", None,
       "where the standalone bainite isothermal nose sits beside the pearlite nose (Phase 6b)",
       "unanchored — the reaction is not wired into pathint, so there is nothing to calibrate it against; "
       "austemper derives per-steel atlas-anchored scales instead (ADR 0005)."),
    # ---- representative: typical properties / populations, never fitted here ----------------------- #
    _p("cooling.H_FURNACE", "representative", "W/(m²·K)", None,
       "convective heat-transfer coefficient of the 'furnace' cooling preset",
       "an illustrative severity-ladder value; real baths vary with agitation (cooling.py)."),
    _p("cooling.H_AIR", "representative", "W/(m²·K)", None,
       "still-air preset (also the Jominy bar's lateral loss)", "as H_FURNACE."),
    _p("cooling.H_OIL", "representative", "W/(m²·K)", None, "unagitated oil-bath preset", "as H_FURNACE."),
    _p("cooling.H_WATER", "representative", "W/(m²·K)", None, "agitated water-quench preset", "as H_FURNACE."),
    _p("jominy.H_QUENCH_WATER", "representative", "W/(m²·K)", None,
       "the end-quench water-jet severity — the one free thermal knob of the Jominy model (Phase 2a)",
       "disciplined by the lumped-limit test and the standard distance↔cooling-rate equivalence; the value "
       "Phase 2c calibrates the hardness benchmark around (jominy.py)."),
    _p("properties.TOUGH_HV_TOUGH", "representative", "HV", None,
       "the soft end of the relative toughness index (index → 1)",
       "a direction, not a Charpy energy: real toughness is heat-specific and non-monotone (the embrittlement "
       "troughs are the named ceiling); use for the trade-off only (properties.py §3b)."),
    _p("properties.TOUGH_HV_BRITTLE", "representative", "HV", None,
       "the hard end of the relative toughness index (index → 0)", "as TOUGH_HV_TOUGH."),
    _p("residual.SIGMA_Y_REF_20C", "representative", "Pa", None,
       "room-temperature yield base of the elastic–perfectly-plastic quench-stress solve (§18)",
       "the absolute stress magnitude scales with it (a named scope edge); the teeth are structural — "
       "transform ON/OFF sign reversal, ∫σ = 0, martemper < direct quench (residual.py)."),
    _p("residual.SIGMA_Y_MARTENSITE_20C", "representative", "Pa", (1200.0e6, 1800.0e6),
       "as-quenched martensite yield for the optional phase-split path (B1 fracture coupling)",
       "≈3.3·HV with HV 600–800 ⇒ 1.2–1.8 GPa; 1.5 GPa is the representative figure (residual.py)."),
    _p("residual.ALPHA_THERMAL", "representative", "1/K", None,
       "mean linear thermal-expansion coefficient of the quench-stress solve",
       "standard-property tier (same status as ρ, c_p, k); the Eurocode T-shape on top is cited."),
    _p("fracture.K_IC_AS_QUENCHED_MPA", "representative", "MPa·√m", (15.0, 25.0),
       "as-quenched martensite fracture toughness in the Murakami quench-crack gate (B1)",
       "published values scatter ~15–25 and fall with hardness/carbon; the crack threshold scales with "
       "K_Ic², so this is a ranking knob, never a benchmark (fracture.py)."),
    _p("fracture.SQRT_AREA_CLEAN_UM", "representative", "µm", None,
       "largest surface inclusion √area of a clean (Ca-treated / degassed) heat",
       "a single flaw per cleanliness class, not an extreme-value population (a named ceiling); chosen to "
       "straddle √area_c at thick-section stresses (fracture.py)."),
    _p("fracture.SQRT_AREA_DIRTY_UM", "representative", "µm", None,
       "largest surface inclusion √area of a dirty / reoxidized heat", "as SQRT_AREA_CLEAN_UM."),
    _p("peritectic.DELTA_GAMMA_VOLUME_CONTRACTION", "representative", "volumetric strain", None,
       "the δ→γ contraction drawn in the peritectic figure — narrative only",
       "~0.4 % volumetric near the peritectic is representative; the FP-band verdict does not read it "
       "(peritectic.py §4, 'ILLUSTRATIVE ONLY')."),
    _p("sulfide_morphology.MACHINING_GAIN_PER_VOLPCT", "representative", "per vol % MnS", None,
       "machinability-index slope per vol % MnS (the free-machining asset)",
       "the MnS contribution only; hardness / carbon / Pb confound the real AISI rating (sulfide_morphology.py)."),
    _p("sulfide_morphology.ANISOTROPY_SLOPE_PER_VOLPCT", "representative", "per vol % MnS", None,
       "short-transverse toughness debit per vol % of *elongated* MnS (the liability)",
       "a representative debit slope; globular (shape-controlled) MnS carries no debit (sulfide_morphology.py)."),
    _p("hot_tear.EMPIRICAL_MN_S_CASTING", "representative", "Mn:S ratio", (6.0, 36.0),
       "the cited reference Mn:S below which continuously-cast carbon steel shows poor hot ductility",
       "Toledo et al. 1993; literature band ~6–36 (sulfur-dependent), ~20 the commonly-cited line. An "
       "external anchor for the order-of-magnitude note — NOT a threshold the verdict uses (hot_tear.py)."),
    # ---- fitted-input: the source optimized it from the class of data the model predicts ---------- #
    _p("slag._OPTICAL_BASICITY[FeO]", "fitted-input", "Λ", None,
       "the Duffy–Ingram optical basicity of FeO feeding the sulfide-capacity Λ",
       "optimized from sulfide-capacity data, not measured optically (the source-sensitive tier). The C_S "
       "holdout (ADR 0006) excluded FeO/MnO slags for exactly this reason; the L_S probe (ADR 0009) "
       "cannot separate the conversion from this baseline (slag.py §1)."),
    _p("slag._OPTICAL_BASICITY[MnO]", "fitted-input", "Λ", None,
       "the Duffy–Ingram optical basicity of MnO feeding the sulfide-capacity Λ",
       "as FeO; the MnO diagnostic in the C_S leg over-predicts ~×5 in the steep high-Λ regime (ADR 0006)."),
    # ---- labelled-spec: design lines a verdict MAY read (the one tier where a threshold is honest) --- #
    _p("heat_state.MIN_MARTENSITE_SPEC", "labelled-spec", "fraction", None,
       "through-hardened spec — the soft-core line (martensite fraction at the core)",
       "a design requirement, editable per application; the physics that computes the fraction is what is "
       "benchmarked (heat_state.py).", threshold_ok=True),
    _p("refining.MAX_DISSOLVED_OXYGEN_PPM", "labelled-spec", "ppm", None,
       "under-killed line → porosity-risk (and the gas-porosity CO gate)",
       "spec threshold, not fitted physics (refining.py).", threshold_ok=True),
    _p("refining.MAX_HYDROGEN_PPM", "labelled-spec", "ppm", None,
       "the classic heavy-section flaking / hairline-crack limit → hydrogen-flaking-risk",
       "spec threshold, not fitted physics (refining.py).", threshold_ok=True),
    _p("temper_embrittlement.J_SUSCEPTIBLE", "labelled-spec", "J-factor", None,
       "the temper-embrittlement acceptance line on the cited Watanabe J-factor",
       "clean pressure-vessel practice targets J < ~100–180; the J *value* is cited, this line is where we "
       "call it unacceptable (temper_embrittlement.py).", threshold_ok=True),
    _p("tempered_martensite_embrittlement.MIN_CARBON_FOR_TME", "labelled-spec", "wt% C", None,
       "the carbon floor for the interlath-cementite-film mechanism (the verified/game boundary)",
       "a by-construction band boundary (classically 0.3–0.5 %C low-alloy; <~0.2 %C lath martensite immune), "
       "NOT a pinned constant (tempered_martensite_embrittlement.py).", threshold_ok=True),
    _p("sulfide_morphology.FREE_MACHINING_MIN_VOLPCT", "labelled-spec", "vol % MnS", None,
       "the free-machining floor (plain steels ~0.1 vol % do not; 11xx ~0.5–1.5 do)",
       "a labelled line like MIN_MARTENSITE_SPEC, not a benchmark (sulfide_morphology.py).", threshold_ok=True),
    _p("sulfide_morphology.MIN_TRANSVERSE_RATIO_SPEC", "labelled-spec", "fraction", None,
       "the short-transverse / longitudinal toughness acceptance line",
       "a labelled spec, not a benchmark (sulfide_morphology.py).", threshold_ok=True),
    _p("design.MARTENSITE_TEMPER_MIN", "labelled-spec", "fraction", None,
       "martensite-dominance gate for tempering a phase mixture in inverse design (§16 steps 4–6)",
       "data-grounded, not guessed: temperable grades at 10 mm sit far above it (design.py).", threshold_ok=True),
    _p("design.RA_TEMPER_MAX", "labelled-spec", "fraction", None,
       "the retained-austenite cap that keeps inverse design off the non-monotone RA-on-temper edge",
       "the load-bearing guard: the 1080-water hazard sits at RA 0.175, temperable grades ≤ 0.035 (design.py).",
       threshold_ok=True),
)

BY_NAME: dict[str, Posture] = {p.name: p for p in REGISTRY}


def by_tier(tier: str) -> tuple[Posture, ...]:
    return tuple(p for p in REGISTRY if p.tier == tier)


# --------------------------------------------------------------------------- #
# The sweep — the Slice-3 discipline as a helper
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class SweepResult:
    """A verdict evaluated at both ends of a constant's band (and at its value): does it depend on the digit?"""

    name: str
    lo: float
    hi: float
    value: float
    at_lo: Any
    at_hi: Any
    at_value: Any

    @property
    def invariant(self) -> bool:
        """True when the verdict is identical at the low end, the high end and the carried value."""
        return self.at_lo == self.at_hi == self.at_value


def sweep_bracket(fn: Callable[[float], Any], posture: Posture | str, *, factor: float | None = None) -> SweepResult:
    """Evaluate ``fn(coefficient)`` at both ends of the constant's band — a verdict must not move.

    ``fn`` takes the coefficient's value and returns whatever the caller judges (a bool, a flag name, a
    number). The band is the entry's **documented** bracket; for an entry with none, pass ``factor`` and
    the band is ``value/factor … value·factor`` (the caller states the reach it is claiming — the helper
    never invents a bracket). Use it the way Slice 3 used the ``ITT_K_P`` sweep: pick the offered data
    where :attr:`SweepResult.invariant` holds, and refuse to offer a choice inside the ambiguous band.
    """
    p = BY_NAME[posture] if isinstance(posture, str) else posture
    value = p.live()
    if p.bracket is not None:
        lo, hi = p.bracket
    elif factor is not None and factor > 1.0:
        lo, hi = value / factor, value * factor
    else:
        raise ValueError(f"{p.name} has no documented bracket — pass factor=… to state the band you sweep")
    return SweepResult(p.name, lo, hi, value, fn(lo), fn(hi), fn(value))


# --------------------------------------------------------------------------- #
# The rendered ledger (docs/posture.md)
# --------------------------------------------------------------------------- #
def _fmt(x: float) -> str:
    if x == 0:
        return "0"
    if abs(x) >= 1.0e5 or abs(x) < 1.0e-3:
        return f"{x:.3g}"
    return f"{x:g}"


def render_markdown() -> str:
    """The ledger as Markdown — generated from :data:`REGISTRY`, never hand-edited."""
    lines = [
        "# The posture ledger — every non-validated constant, in one table",
        "",
        "> **Generated** from `steel/posture.py` (`python -m steel.posture`); the fast-lane test",
        "> `test_posture.py` fails when this file is stale, when a registered value differs from the live",
        "> engine value, or when a value leaves its documented bracket. Do not edit by hand.",
        "",
        "Every engine module says in prose which of its numbers are cited (teeth), which are calibrated,",
        "flagged, representative, or a labelled spec. This page is that prose made checkable: the",
        "**complement of the validated surface** — everything a reader should treat as a lever, a default,",
        "or a band rather than a measured fact. Cited constants with teeth and standard handbook properties",
        "are deliberately absent (their provenance lives in the `docs/memory/*-source` notes and the ADRs).",
        "",
        "**The two rules the ledger enforces** (`docs/METHOD.md` §3): a constant that is not a labelled spec",
        "may be *reported* but never *decide a verdict* (`may gate a verdict?` = no) — where a verdict must",
        "read one, sweep its band with `posture.sweep_bracket` and offer only choices the sweep leaves",
        "invariant (the Slice-3 `ITT_K_P` discipline); and a documented bracket is the only bracket — an",
        "entry with none says so rather than inventing one, and is swept by a stated factor.",
        "",
        "## Tiers",
        "",
        "| tier | meaning |",
        "|---|---|",
    ]
    for tier, meaning in TIERS.items():
        lines.append(f"| **{tier}** | {meaning} |")
    lines += ["", "## The ledger", ""]
    for tier in TIERS:
        rows = by_tier(tier)
        if not rows:
            continue
        lines += [f"### {tier} ({len(rows)})", "",
                  "| constant | value | unit | documented bracket | may gate a verdict? | role | basis |",
                  "|---|---|---|---|---|---|---|"]
        for p in rows:
            br = "—" if p.bracket is None else f"{_fmt(p.bracket[0])} – {_fmt(p.bracket[1])}"
            gate = "yes" if p.threshold_ok else "no"
            lines.append(f"| `{p.name}` | {_fmt(p.live())} | {p.unit} | {br} | {gate} | {p.role} | {p.basis} |")
        lines.append("")
    n_br = sum(1 for p in REGISTRY if p.bracket is not None)
    lines += [
        "## Counts",
        "",
        f"- {len(REGISTRY)} registered constants across {len([t for t in TIERS if by_tier(t)])} tiers; "
        f"{n_br} carry a documented bracket, {len(REGISTRY) - n_br} do not (sweep by a stated factor).",
        f"- {len(by_tier('labelled-spec'))} may sit on a pass/fail line (labelled specs); the other "
        f"{len(REGISTRY) - len(by_tier('labelled-spec'))} may not.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    LEDGER_PATH.write_text(render_markdown(), encoding="utf-8", newline="\n")
    print(f"posture ledger → {LEDGER_PATH.relative_to(_REPO_ROOT)}  ({len(REGISTRY)} constants)")
    for p in REGISTRY:
        flag = "" if p.in_bracket() in (True, None) else "   ← OUTSIDE ITS BRACKET"
        print(f"  {p.tier:<15} {p.name:<48} = {_fmt(p.live())}{flag}")


if __name__ == "__main__":
    main()
