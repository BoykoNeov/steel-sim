"""Identifiability diagnostics — the "co-variation wall" the holdout legs kept hitting, computed instead of narrated.

*Three validation legs ended the same way.* The Healy L_P temperature term (ADR 0007/0008), the
C_S→L_S ``−log a_O`` conversion (ADR 0009) and the cementation carbon potential (game Slice 3) each
closed with the sentence *"the term under test co-varies with the thing you must assume in all clean
data."* ADR 0005's bainite refit closed on its cousin, *"under-identified."* Those are true — and they
are **statements about a design matrix**, which means they have numbers: a variance-inflation factor,
a condition number, a would-be standard error, and (the useful part) the *experiment that would split
the confound*. This module computes them for the three walls whose holdout data already sit in the
repo, so the next person who meets the wall reads a diagnosis and a data requirement, not a metaphor.

WHAT IS COMPUTED (nothing is fitted into any engine; every engine module is byte-identical):

* **The design matrix** ``X`` of the cited correlation *as written*, evaluated on the holdout rows —
  Healy's ``[1, 1/T, %CaO, log %Fe_t]`` on Drain 2018; the reduced ``[1, Λ, log a_O]`` of the L_S
  conversion on Mohassab's waterless CO/CO₂ heats; the Li/KV bainite ``[1, C, Mn, Ni, Cr, Mo]`` on the
  eight atlas steels (and its ``[1, C, Ni+Cr+Mo]`` reduction, the axis ADR 0005's one-knob refit turned).
* **VIF** per term — ``1/(1−R²)`` of that column regressed on the others: how much the *data* inflate
  the variance of that coefficient because other columns move with it (1 = orthogonal; >10 = the term
  cannot be separated from its companions on this data).
* **The column-scaled condition number** and the **smallest-singular direction** — which *combination*
  of terms the data cannot see.
* **The would-be standard error** of each cited coefficient, ``σ·√[(XᵀX)⁻¹]ⱼⱼ``, bracketed between the
  **measurement floor** (the source's own repeatability, where tabulated) and the **observed residual**
  of the cited model (which includes its structural misfit) — i.e. the precision a holdout *could* grade
  the term to if the model were right, and the precision it *does* grade it to as the model stands.
* **The design fix** — the smallest, physically statable addition to the dataset (a fixed-composition
  temperature sweep; matched-composition heats across two decades of pO₂; a Ni-only and a Mo-only steel)
  and the VIF / standard error it would buy, computed by appending those rows to ``X``.

WHAT THE NUMBERS SAY (computed, not asserted — see :func:`summary`; the tests pin the robust facts):

1. **Healy's ``22350/T`` is NOT design-confounded on Drain — the block is model misfit.** VIF(1/T) = 1.0
   over the 33 rows: the dedicated T-series *is* three points whose FetO co-varies with T (the ADR 0007
   caveat), but the thirty 1650 °C rows spread FetO 5–31 %, which decorrelates the two. At the paper's
   repeatability floor (3.7 % ⇒ 0.016 in log₁₀) the holdout could pin the T coefficient to **±2 %**; at
   the cited model's actual residual (×1.5 scatter, dominated by the *basicity* bias map) it grades it to
   only **±25 %**, and a fixed-composition sweep of twelve more temperatures buys just ±14 % — because
   the residual is the ``+0.08·%CaO`` misfit, not temperature noise. So the wall on the T-term is
   *inherited from the lime term*: remove the high-lime bias and the same data would pin the slope.
   **Pooling systems makes it worse**: adding Suito–Inoue's 23 rows (all 1550 °C, low lime, high FetO)
   *raises* VIF(1/T) to ~3 and VIF(%CaO) to ~11 — the second system moves temperature *with*
   composition across the pooled set. (The Suito rows alone are exactly singular in 1/T.)
2. **The ``−log a_O`` term genuinely cannot be seen on the clean L_S heats.** On the eight waterless
   CO/CO₂ rows the gas sets FeO, so Λ and log a_O are correlated at **r ≈ −0.76** (VIF ≈ 2.3 in the
   reduced design; the full cited ``[1/T, Λ, Λ/T, log a_O]`` form is hopeless at eight points — VIFs in
   the hundreds to tens of thousands). At the observed ×2.3 residual the would-be coefficient on log a_O
   carries **SE ≈ 3.2 against a cited −1: ±320 %** — the slope cannot be told from zero or from −4.
   **Four matched-Λ heats with the gas pO₂ moved one and two decades either way would bring that to ±23 %.** That is the
   experiment the wall was pointing at; it is a small one.
3. **The bainite refit is under-identified in a *different* place than the prose said.** Carbon versus
   total alloy is separable on the eight atlas steels (r(C, Σalloy) ≈ −0.5, VIF(C) ≈ 1.4 reduced, 2.2
   full) — which is why ADR 0005's one-knob λ *could* move and land. What the data cannot do is
   **apportion the alloy effect among Ni, Cr and Mo**: VIF(Ni) ≈ 15 and VIF(Mo) ≈ 10, because every
   Ni-bearing atlas steel is a Ni–Cr–Mo grade. Two plain-carbon steels change nothing for carbon (the
   axis was already fine); **a Ni-only and a Mo-only steel with a bay at 700 °F** are what would split
   the alloy coefficients — and the structural block ADR 0005 named (low-carbon grades sit above Mₛ at
   700 °F) applies to *those* candidates, which is the honest reason a five-coefficient refit stays
   out of reach on an isothermal atlas.

WHY THIS IS THE HONEST SHAPE (and not a tooth). A VIF or a would-be standard error is a property of the
*data*, computed from the cited model's own columns — it never grades the model and never earns a
coefficient. Its value is that it converts three prose walls into one reusable diagnosis with a
requirement attached, and it corrects the prose where the prose was wrong (finding 1, finding 3). The
"design fix" rows are hypothetical: they say what the *next* holdout must contain, they are not data.

CITED vs CALIBRATED. *Cited:* every holdout row (read from the sibling validation modules, unchanged),
every correlation and coefficient (read from :mod:`steel.slag` / :mod:`steel.kinetics`, unchanged).
*Calibrated:* nothing — the module fits nothing, wires into nothing. The decision it informs (record
identifiability, not narrate it; require a design statement with every future "wall") is ADR 0011.

Run headless (prints the three diagnoses + the design fixes):

    python -m steel.demo_identifiability
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import cct_validation as cv
from . import slag_lp2_validation as lv2
from . import slag_lp_validation as lv
from . import slag_ls_validation as ls
from .kinetics import ABS_ZERO, BAINITE_BC_COEFFS
from .slag import CS_B, CS_C, HEALY_CAO, HEALY_FE, HEALY_T

_LN10 = math.log(10.0)
_FE_IN_FEO = 55.85 / 71.85


# --------------------------------------------------------------------------- #
# 1. The generic diagnostics (pure linear algebra on a design matrix)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Design:
    """A design matrix with named columns — the cited model's terms evaluated on the holdout rows."""

    names: tuple[str, ...]
    X: np.ndarray

    @property
    def n(self) -> int:
        return int(self.X.shape[0])

    @property
    def k(self) -> int:
        return int(self.X.shape[1])

    def column(self, name: str) -> np.ndarray:
        return self.X[:, self.names.index(name)]

    def with_rows(self, rows) -> "Design":
        return Design(self.names, np.vstack([self.X, np.asarray(rows, dtype=float)]))


def vif(design: Design) -> dict[str, float]:
    """Variance-inflation factor per non-intercept column: ``1/(1 − R²)`` of that column on the rest.

    ``inf`` for an exactly collinear column (e.g. ``1/T`` on a single-temperature dataset).
    """
    out: dict[str, float] = {}
    for j, name in enumerate(design.names):
        if name == "1":
            continue
        y = design.X[:, j]
        Z = np.delete(design.X, j, axis=1)
        beta, *_ = np.linalg.lstsq(Z, y, rcond=None)
        resid = y - Z @ beta
        ss_res = float(resid @ resid)
        ss_tot = float(((y - y.mean()) ** 2).sum())
        if ss_tot <= 0.0 or ss_res <= 1.0e-12 * max(ss_tot, 1.0):
            out[name] = math.inf
        else:
            out[name] = 1.0 / (ss_res / ss_tot)
    return out


def _scaled(design: Design) -> np.ndarray:
    norms = np.linalg.norm(design.X, axis=0)
    norms[norms == 0.0] = 1.0
    return design.X / norms


def condition_number(design: Design) -> float:
    """Column-scaled condition number (each column normalised to unit length first — units-free)."""
    s = np.linalg.svd(_scaled(design), compute_uv=False)
    return float(s[0] / s[-1]) if s[-1] > 0.0 else math.inf


def collinear_direction(design: Design) -> dict[str, float]:
    """The unit direction (in column-scaled space) the data can least see — the smallest right-singular vector."""
    _, _, vt = np.linalg.svd(_scaled(design), full_matrices=False)
    v = vt[-1]
    v = v / np.sign(v[np.argmax(np.abs(v))])       # sign-normalise on the dominant entry
    return {name: float(x) for name, x in zip(design.names, v)}


def would_be_se(design: Design, sigma: float) -> dict[str, float]:
    """``σ·√[(XᵀX)⁻¹]ⱼⱼ`` — the standard error a least-squares refit of these terms would carry at noise ``σ``."""
    cov = sigma ** 2 * np.linalg.pinv(design.X.T @ design.X)
    return {name: float(math.sqrt(max(cov[j, j], 0.0))) for j, name in enumerate(design.names)}


def correlation(design: Design, a: str, b: str) -> float:
    return float(np.corrcoef(design.column(a), design.column(b))[0, 1])


# --------------------------------------------------------------------------- #
# 2. The three walls — designs built from the sibling validation modules' holdouts
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class TermGrade:
    """One cited coefficient: its VIF on the data and its would-be standard error at the observed residual."""

    name: str
    cited: float            # the cited coefficient in the design's column units
    vif: float
    se_observed: float      # would-be SE at the cited model's residual scatter
    se_floor: float | None  # would-be SE at the measurement floor (None when the source tabulates none)

    @property
    def rel_observed(self) -> float:
        return self.se_observed / abs(self.cited)

    @property
    def rel_floor(self) -> float | None:
        return None if self.se_floor is None else self.se_floor / abs(self.cited)


@dataclass(frozen=True)
class DesignFix:
    """The smallest statable addition to the data, and what it buys for the term under test."""

    description: str
    rows_added: int
    vif_after: float
    se_after: float
    rel_after: float


@dataclass(frozen=True)
class WallReport:
    """One wall, diagnosed: the design, the term under test, its identifiability, and the fix."""

    wall: str
    model: str
    data: str
    design: Design
    term_under_test: str
    terms: tuple[TermGrade, ...]
    condition: float
    least_seen: dict[str, float]
    sigma_observed: float
    sigma_floor: float | None
    confound: tuple[str, str, float] | None      # (a, b, r) — the pair the prose named, with its correlation
    fix: DesignFix

    @property
    def grade(self) -> TermGrade:
        return next(t for t in self.terms if t.name == self.term_under_test)


def _grades(design: Design, cited: dict[str, float], sigma_obs: float, sigma_floor: float | None):
    v = vif(design)
    se_o = would_be_se(design, sigma_obs)
    se_f = would_be_se(design, sigma_floor) if sigma_floor is not None else None
    return tuple(TermGrade(n, cited[n], v[n], se_o[n], None if se_f is None else se_f[n])
                 for n in design.names if n != "1")


def _fix(design: Design, rows, term: str, cited: float, sigma: float, description: str) -> DesignFix:
    d2 = design.with_rows(rows)
    se = would_be_se(d2, sigma)[term]
    return DesignFix(description, len(rows), vif(d2)[term], se, se / abs(cited))


# ---- Wall 1: Healy's temperature term on Drain 2018 ------------------------------------------------ #
HEALY_TERMS = ("1", "1e4/T", "%CaO", "log Fe_t")
HEALY_CITED = {"1e4/T": HEALY_T / 1.0e4, "%CaO": HEALY_CAO, "log Fe_t": HEALY_FE}


def _healy_row(T_K: float, CaO: float, FetO: float) -> list[float]:
    return [1.0, 1.0e4 / T_K, CaO, math.log10(max(FetO * _FE_IN_FEO, 1.0e-6))]


def healy_drain_design(points: tuple = lv.HOLDOUT) -> Design:
    """Healy's four terms evaluated on Drain 2018 Table 4 (the ADR 0007 holdout)."""
    return Design(HEALY_TERMS, np.array([_healy_row(p.T_K, p.CaO, p.FetO) for p in points]))


def healy_suito_design(points: tuple = lv2.HOLDOUT) -> Design:
    """Healy's four terms on Suito–Inoue 1984 (the ADR 0008 second system; all rows at 1550 °C)."""
    return Design(HEALY_TERMS, np.array([_healy_row(p.T_K, p.CaO, p.feto_total) for p in points]))


def healy_pooled_design() -> Design:
    return Design(HEALY_TERMS, np.vstack([healy_drain_design().X, healy_suito_design().X]))


def healy_floor_sigma() -> float:
    """The Drain repeatability floor in log₁₀ L_P (the R-series std/mean ⇒ ≈ 0.016)."""
    mean, std, _ = lv.reproducibility_crosscheck()
    return math.log10(1.0 + std / mean)


def healy_t_sweep_rows(n: int = 12, T_lo_C: float = 1550.0, T_hi_C: float = 1700.0) -> list[list[float]]:
    """``n`` hypothetical heats at the R-series slag composition, spread over ``T_lo…T_hi`` °C."""
    base = lv.REPRO_SERIES[0]
    return [_healy_row(T + ABS_ZERO, base.CaO, base.FetO) for T in np.linspace(T_lo_C, T_hi_C, n)]


def healy_wall(n_sweep: int = 12) -> WallReport:
    d = healy_drain_design()
    sig_o = lv.bias_scatter(lv.HOLDOUT).std_log
    sig_f = healy_floor_sigma()
    term = "1e4/T"
    return WallReport(
        wall="Healy L_P — the 22350/T temperature term",
        model=lv.MODEL_UNDER_TEST, data="Drain 2018 Table 4 (33 heats, 30 at 1650 °C)",
        design=d, term_under_test=term,
        terms=_grades(d, HEALY_CITED, sig_o, sig_f),
        condition=condition_number(d), least_seen=collinear_direction(d),
        sigma_observed=sig_o, sigma_floor=sig_f,
        confound=("1e4/T", "log Fe_t", correlation(d, "1e4/T", "log Fe_t")),
        fix=_fix(d, healy_t_sweep_rows(n_sweep), term, HEALY_CITED[term], sig_o,
                 f"{n_sweep} heats at one fixed (R-series) slag composition spread over 1550–1700 °C"),
    )


# ---- Wall 2: the −log a_O term of the C_S→L_S conversion on Mohassab's CO/CO₂ heats --------------- #
LS_TERMS_FULL = ("1", "1e4/T", "Λ", "Λ·1e4/T", "log a_O")
LS_TERMS = ("1", "Λ", "log a_O")


def _ls_full_row(p: ls.SulfurPoint) -> list[float]:
    L = ls.slag_from_point(p).optical_basicity
    return [1.0, 1.0e4 / p.T_K, L, L * 1.0e4 / p.T_K, math.log10(ls.a_O_from_po2(p.pO2, p.T_C))]


def ls_mohassab_design(points: tuple = ls.HOLDOUT_CO, *, full: bool = False) -> Design:
    """The conversion's terms on the waterless CO/CO₂ heats — reduced ``[1, Λ, log a_O]`` (default) or the full cited form."""
    rows = [_ls_full_row(p) for p in points]
    if full:
        return Design(LS_TERMS_FULL, np.array(rows))
    return Design(LS_TERMS, np.array([[r[0], r[2], r[4]] for r in rows]))


def ls_cited_lambda_slope(points: tuple = ls.HOLDOUT_CO) -> float:
    """The cited net slope of log L_S on Λ at the dataset's mean T: ``43.6 − 54640/T`` (from C_S), a_O held."""
    T = float(np.mean([p.T_K for p in points]))
    return CS_C - CS_B / T


def ls_matched_po2_rows(points: tuple = ls.HOLDOUT_CO, decades: tuple = (-2.0, -1.0, 1.0, 2.0)) -> list[list[float]]:
    """Hypothetical heats at the first clean heat's Λ with the gas pO₂ moved ±1 and ±2 decades (a_O ∝ √pO₂ ⇒ ±0.5 in log a_O per decade)."""
    base = _ls_full_row(points[0])
    return [[1.0, base[2], base[4] + 0.5 * d] for d in decades]


def ls_wall() -> WallReport:
    d = ls_mohassab_design()
    sig_o = ls.bias_scatter(ls.HOLDOUT_CO).std_log
    cited = {"Λ": ls_cited_lambda_slope(), "log a_O": -1.0}
    term = "log a_O"
    return WallReport(
        wall="C_S→L_S conversion — the −log a_O term",
        model=ls.MODEL_UNDER_TEST, data="Mohassab 2013 Table 4-3, waterless CO/CO₂ subset (8 heats)",
        design=d, term_under_test=term,
        terms=_grades(d, cited, sig_o, None),
        condition=condition_number(d), least_seen=collinear_direction(d),
        sigma_observed=sig_o, sigma_floor=None,
        confound=("Λ", "log a_O", correlation(d, "Λ", "log a_O")),
        fix=_fix(d, ls_matched_po2_rows(), term, -1.0, sig_o,
                 "4 heats at one matched slag Λ with the gas pO₂ moved ±1 and ±2 decades"),
    )


# ---- Wall 3: the Li/KV bainite composition factor on the eight atlas steels ------------------------ #
BAINITE_ELEMENTS = ("C", "Mn", "Ni", "Cr", "Mo")
BAINITE_TERMS = ("1",) + BAINITE_ELEMENTS
BAINITE_TERMS_REDUCED = ("1", "C", "Ni+Cr+Mo")
BAINITE_CITED = {e: BAINITE_BC_COEFFS[e] / _LN10 for e in BAINITE_ELEMENTS}   # ln-exponent → log₁₀ slope


def bainite_atlas_design(steels: tuple = cv.CROSSCHECK_STEELS, *, reduced: bool = False) -> Design:
    """The bainite composition factor's log-linear terms on the eight atlas steels (ADR 0005's set)."""
    if reduced:
        rows = [[1.0, s.comp["C"], sum(s.comp.get(e, 0.0) for e in ("Ni", "Cr", "Mo"))] for s in steels]
        return Design(BAINITE_TERMS_REDUCED, np.array(rows))
    rows = [[1.0] + [s.comp.get(e, 0.0) for e in BAINITE_ELEMENTS] for s in steels]
    return Design(BAINITE_TERMS, np.array(rows))


def bainite_single_alloy_rows() -> list[list[float]]:
    """Two hypothetical steels that decorrelate the alloy columns: a Ni-only and a Mo-only 0.5 %C grade."""
    return [[1.0, 0.50, 0.70, 1.80, 0.0, 0.0], [1.0, 0.50, 0.70, 0.0, 0.0, 0.30]]


def bainite_wall() -> WallReport:
    d = bainite_atlas_design()
    sig_o = math.log10(cv.READ_UNCERTAINTY)         # the named ~factor-2 read uncertainty
    term = "Ni"
    dr = bainite_atlas_design(reduced=True)
    return WallReport(
        wall="Li/KV bainite factor BC — apportioning the alloy effect",
        model="log₁₀ t₅₀ ∝ (10.18·C + 0.85·Mn + 0.55·Ni + 0.90·Cr + 0.36·Mo)/ln10 (kinetics.BAINITE_BC_COEFFS)",
        data="US Steel 1951 atlas, 8 steels with a bay at 700 °F (cct_validation.CROSSCHECK_STEELS)",
        design=d, term_under_test=term,
        terms=_grades(d, BAINITE_CITED, sig_o, None),
        condition=condition_number(d), least_seen=collinear_direction(d),
        sigma_observed=sig_o, sigma_floor=None,
        confound=("C", "Ni+Cr+Mo", correlation(dr, "C", "Ni+Cr+Mo")),
        fix=_fix(d, bainite_single_alloy_rows(), term, BAINITE_CITED[term], sig_o,
                 "a Ni-only and a Mo-only 0.5 %C steel with a bay at 700 °F"),
    )


# --------------------------------------------------------------------------- #
# 3. The assembled verdict
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class IdentifiabilityVerdict:
    """Everything the demo / figure / tests read — computed from the holdouts, asserted nowhere."""

    healy: WallReport
    ls: WallReport
    bainite: WallReport
    healy_pooled_vif: dict[str, float]          # VIFs when Drain and Suito–Inoue are pooled
    healy_suito_alone_vif_T: float               # inf: one temperature ⇒ 1/T ∝ intercept
    bainite_reduced_vif: dict[str, float]        # the C-vs-Σalloy axis ADR 0005's λ turned
    ls_full_vif: dict[str, float]                # the full cited form on 8 points — hopeless, shown


def summary() -> IdentifiabilityVerdict:
    return IdentifiabilityVerdict(
        healy=healy_wall(),
        ls=ls_wall(),
        bainite=bainite_wall(),
        healy_pooled_vif=vif(healy_pooled_design()),
        healy_suito_alone_vif_T=vif(healy_suito_design())["1e4/T"],
        bainite_reduced_vif=vif(bainite_atlas_design(reduced=True)),
        ls_full_vif=vif(ls_mohassab_design(full=True)),
    )
