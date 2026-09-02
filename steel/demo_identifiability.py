"""The co-variation wall, computed: identifiability of the three cited terms the holdout legs could not isolate.

*Three validation legs ended with "the term under test co-varies with the thing you must assume."* This
runs :mod:`steel.identifiability` on the holdouts already in the repo and banks the diagnosis each
wall actually has — a variance-inflation factor, a would-be standard error bracketed between the
measurement floor and the cited model's residual, and the smallest experiment that would split the
confound. Two of the three prose verdicts move: Healy's ``22350/T`` is *not* design-confounded on
Drain (VIF 1.0 — the block is the lime-term misfit inflating the residual), and the bainite refit is
under-identified among **Ni/Cr/Mo**, not on the carbon axis ADR 0005 turned. The third (the ``−log a_O``
conversion) is exactly as walled as ADR 0009 said, now with a number (±320 %) and a four-heat fix.

No engine is touched and nothing is fitted — the module reads the sibling validation modules' data and
the engines' cited coefficients, and computes properties of the *data*.

Run headless (prints the three diagnoses, saves the figure):

    python -m steel.demo_identifiability
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from . import identifiability as idf

_REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_FIGURE = _REPO_ROOT / "docs" / "figures" / "steel-identifiability.png"
OUTPUT_FIGURE = _REPO_ROOT / "outputs" / "steel-identifiability.png"


@dataclass(frozen=True)
class IdentifiabilityDemo:
    """Computed values for the identifiability figure (the plot layer only draws these, ADR 0002)."""

    verdict: idf.IdentifiabilityVerdict

    @property
    def walls(self) -> tuple[idf.WallReport, ...]:
        return (self.verdict.healy, self.verdict.ls, self.verdict.bainite)


def compute() -> IdentifiabilityDemo:
    return IdentifiabilityDemo(verdict=idf.summary())


def _pct(x: float | None) -> str:
    return "—" if x is None else f"±{100.0 * x:.0f} %"


def print_summary(d: IdentifiabilityDemo) -> None:
    v = d.verdict
    print("\nIDENTIFIABILITY — the co-variation wall, computed on the holdouts already in the repo\n")
    print("A VIF is 1/(1−R²) of a cited term's column regressed on the model's other columns: 1 = the data")
    print("see the term on its own; ≳10 = the data cannot separate it from its companions. The would-be SE is")
    print("σ·√[(XᵀX)⁻¹]ⱼⱼ — the precision a refit of these terms would carry at that scatter. Nothing is fitted.\n")

    for w in d.walls:
        g = w.grade
        print(f"── {w.wall}")
        print(f"   model : {w.model}")
        print(f"   data  : {w.data}  (n={w.design.n}, k={w.design.k}, column-scaled condition {w.condition:.0f})")
        a, b, r = w.confound
        print(f"   the named confound  {a} ↔ {b}:  r = {r:+.2f}")
        for t in w.terms:
            mark = "  ◀ term under test" if t.name == w.term_under_test else ""
            print(f"     {t.name:<9} cited {t.cited:>8.3f}   VIF {t.vif:>6.1f}   would-be SE {t.se_observed:.3f} "
                  f"({_pct(t.rel_observed)} at the observed ×{10 ** w.sigma_observed:.2f} residual"
                  + (f"; {_pct(t.rel_floor)} at the {10 ** w.sigma_floor:.3f}× repeatability floor" if t.rel_floor is not None else "")
                  + f"){mark}")
        ls_dir = ", ".join(f"{k} {x:+.2f}" for k, x in w.least_seen.items())
        print(f"   least-seen direction: {ls_dir}")
        print(f"   design fix: {w.fix.description}")
        print(f"     → VIF({w.term_under_test}) {g.vif:.1f} → {w.fix.vif_after:.1f};  "
              f"would-be SE {_pct(g.rel_observed)} → {_pct(w.fix.rel_after)}\n")

    hp = v.healy_pooled_vif
    print("SIDE FINDINGS")
    print(f"  • Pooling Drain with Suito–Inoue (23 rows, all 1550 °C) RAISES Healy's VIFs: 1e4/T {hp['1e4/T']:.1f}, "
          f"%CaO {hp['%CaO']:.1f}, log Fe_t {hp['log Fe_t']:.1f} — a second system moves T with composition.")
    print(f"    (Suito–Inoue alone: VIF(1e4/T) = {v.healy_suito_alone_vif_T} — one temperature ⇒ 1/T ∝ intercept.)")
    br = v.bainite_reduced_vif
    print(f"  • Bainite, reduced to carbon vs Σ(Ni+Cr+Mo): VIF {br['C']:.1f} / {br['Ni+Cr+Mo']:.1f} — the axis ADR 0005's "
          f"one-knob λ turned IS separable; the alloy split among Ni/Cr/Mo is not.")
    lf = v.ls_full_vif
    print(f"  • The full cited L_S form [1/T, Λ, Λ/T, log a_O] on 8 heats: VIFs {lf['1e4/T']:.0f} / {lf['Λ']:.0f} / "
          f"{lf['Λ·1e4/T']:.0f} / {lf['log a_O']:.0f} — the temperature structure of C_S is unrecoverable there; "
          f"only the reduced form is worth asking about.\n")

    print("VERDICT: three prose walls become one diagnosis each with a data requirement attached. Healy's T-term")
    print("  is misfit-limited, not confounded (fix the lime term, not the temperatures); the −log a_O term is")
    print("  genuinely unseen on the clean heats and four matched-composition heats across two decades of pO₂")
    print("  would see it; the bainite factor's carbon axis is fine and its Ni/Mo split is not. No engine")
    print("  touched, nothing fitted (ADR 0011).")


def save_figure(d: IdentifiabilityDemo) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    from .plots import identifiability_figure

    fig = identifiability_figure(d)
    for target in (DOCS_FIGURE, OUTPUT_FIGURE):
        target.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(target, dpi=130)
    return DOCS_FIGURE


def main() -> None:
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    d = compute()
    print_summary(d)
    try:
        saved = save_figure(d)
        print(f"\nFigure saved → {saved.relative_to(_REPO_ROOT)}")
    except ImportError:
        print("\n(matplotlib not installed — install the viz extra to render the figure: "
              "pip install -e .[viz])")


if __name__ == "__main__":
    main()
