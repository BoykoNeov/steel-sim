"""A cited activity-based L_P model graded against Healy on the same measured heats (H1/H2/H3, ADR 0014).

Healy's linear lime term climbs to ×2 high at high basicity and cannot show an FeO optimum (ADR 0007). Ban-ya's
regular-solution model (*ISIJ Int.* 33 (1993) 2) has a structure that could do both, so it is graded here on
Drain's 33 heats, measured 25 years after it. It reads none of them and nothing is fitted.

    [P] + 2.5 [O] = (PO2.5)          ΔG° = −326 520 + 162.88 T        (Eq. 37)
    Fe  +     [O] = (FeO)            ΔG° = −128 100 +  57.99 T        (Eq. 16, sign corrected: ADR 0013)
    [P] + 2.5 (FeO) = (PO2.5) + 2.5 Fe                                (the difference)

PRINTED-SIGN TRAP. That difference is −6 270 + 17.9 T. Eq. 40 prints +6 280, but the paper's own Fig. 12 prints
``log K = +328/T − 0.936``, which agrees with the difference. Eq. 40's sign is read as a typo; taking it
literally lowers every prediction by ~×2.2 and would not change the verdict.

THE VERDICT (bar set before computing: B5 bias < ×1.3, and scatter and series-to-series spread no worse than
Healy's). **Fails; Healy stays the engine's model.** What it teaches:

  * most of the lime drift goes, so a composition-dependent phosphate activity does address Healy's high-lime bias;
  * it is replaced by a steep FeO tilt: too low in FeO-poor slag, relatively too high in FeO-rich slag;
  * an FeO optimum exists, but at 34–47 % FetO, not the ~20 % Drain reports;
  * on the Suito–Inoue BaO heats the model's metal **oxygen** is right, and feeding in the *measured* oxygen leaves
    the phosphorus tilt in place. The fault is in the phosphate term, not the FeO activity.

Suito–Inoue is a secondary check only: Ban-ya's figures compare against data from the same group. Its
~4 % BaO is left out (no Ba²⁺ energy is published), and its Na₂O heats cannot be read (no Na–Ca or Na–Mg energy).

    python -m steel.demo_slag_lp_validation
"""
from __future__ import annotations

import math
import statistics
from dataclasses import dataclass

import numpy as np

from . import slag_lp2_validation as lp2
from . import slag_lp_validation as lp1
from .slag import _BANYA_MAX_X_FEO, _CATIONS, _MOLAR_MASS, _R_GAS, regular_solution_rt_ln_gamma
from .slag_ls_validation import _BANYA_FEO_A, _BANYA_FEO_B

# Eq. 37: [P] + 2.5 [O] = (PO2.5)(R.S.), J/mol; its stated σ is 13 810 J (≈ ×2.4 in K at 1650 °C).
BANYA_P_A: float = -326520.0
BANYA_P_B: float = 162.88
BANYA_P_SIGMA: float = 13810.0
EQ40_PRINTED: tuple[float, float] = (6280.0, 17.908)

_M_P: float = 30.974
_MASS = {**_MOLAR_MASS, "Fe2O3": 159.69, "P2O5": 141.943}
_N_CATION = {**_CATIONS, "Fe2O3": 2, "P2O5": 2}


def cation_fractions(oxides: dict[str, float]) -> tuple[dict[str, float], float]:
    """Cation fractions and total cation moles per 100 g, from oxide mass %."""
    moles = {ox: wt / _MASS[ox] * _N_CATION[ox] for ox, wt in oxides.items()}
    total = sum(moles.values())
    return {ox: m / total for ox, m in moles.items()}, total


def phosphorus_reaction_dg(T_K: float) -> float:
    """ΔG° (J/mol) of ``[P] + 2.5 (FeO) = (PO2.5) + 2.5 Fe``, from Eqs. 37 and 16."""
    return (BANYA_P_A - 2.5 * _BANYA_FEO_A) + (BANYA_P_B - 2.5 * _BANYA_FEO_B) * T_K


def model_log_oxygen(oxides: dict[str, float], T_K: float) -> float:
    """log₁₀ of the metal's dissolved oxygen (wt %) in equilibrium with the slag's FeO."""
    X, _ = cation_fractions(oxides)
    rt = _R_GAS * T_K
    ln_a = math.log(X["FeO"]) + regular_solution_rt_ln_gamma("FeO", X) / rt
    return (ln_a + (_BANYA_FEO_A + _BANYA_FEO_B * T_K) / rt) / math.log(10.0)


def model_log_lp(oxides: dict[str, float], T_K: float, *, log_oxygen: float | None = None) -> float:
    """log₁₀ L_P = log₁₀ (%P)/[%P]; ``log_oxygen`` replaces the model's own metal oxygen with a measured one."""
    X, moles = cation_fractions(oxides)
    rt = _R_GAS * T_K
    log_o = model_log_oxygen(oxides, T_K) if log_oxygen is None else log_oxygen
    ln_x_over_p = (-(BANYA_P_A + BANYA_P_B * T_K) - regular_solution_rt_ln_gamma("P2O5", X)) / rt
    return math.log10(moles * _M_P) + ln_x_over_p / math.log(10.0) + 2.5 * log_o


def drain_oxides(p: lp1.DrainPoint, ferric_share: float = 0.0) -> dict[str, float]:
    """A Drain heat's oxides, with ``ferric_share`` of its iron moved to Fe₂O₃ (the grade uses 0)."""
    return {"CaO": p.CaO, "SiO2": p.SiO2, "Al2O3": p.Al2O3, "MgO": p.MgO, "MnO": p.MnO, "P2O5": p.p2o5,
            "FeO": p.FetO * (1.0 - ferric_share), "Fe2O3": p.FetO * ferric_share / lp2.FEO_PER_FE2O3}


def suito_oxides(p: lp2.SuitoPoint) -> dict[str, float]:
    """A Suito–Inoue heat's oxides as analysed (FeO and Fe₂O₃ separately); the foreign flux is left out."""
    return {"CaO": p.CaO, "SiO2": p.SiO2, "MgO": p.MgO, "FeO": p.FeO, "Fe2O3": p.Fe2O3, "P2O5": p.p2o5}


@dataclass(frozen=True)
class Grade:
    """One model's residuals (log₁₀ predicted − measured) on Drain's heats."""

    bias: float                     # pooled mean
    scatter: float                  # pooled standard deviation
    series: dict                    # mean residual per basicity series
    lime_slope: float               # per unit %CaO/%SiO₂, at fixed FeO and T
    lime_slope_se: float
    feo_slope: float                # per decade of %FetO, at fixed basicity and T
    feo_slope_se: float

    @property
    def spread(self) -> float:
        """Largest minus smallest series bias: how far the error depends on composition."""
        return max(self.series.values()) - min(self.series.values())


def grade(predict, points: tuple = lp1.HOLDOUT) -> Grade:
    """Grade ``predict(point) → log₁₀ L_P`` and split the residual into lime, FeO and temperature slopes."""
    r = np.array([predict(p) - p.log_lp for p in points])
    M = np.array([[1.0, p.v_ratio, math.log10(p.FetO), 1.0e4 / p.T_K] for p in points])
    coef, *_ = np.linalg.lstsq(M, r, rcond=None)
    resid = r - M @ coef
    cov = np.linalg.inv(M.T @ M) * (resid @ resid) / (len(r) - M.shape[1])
    series = {s: statistics.mean(float(x) for x, p in zip(r, points) if p.series == s)
              for s in dict.fromkeys(p.series for p in points)}
    return Grade(float(r.mean()), float(r.std()), series, float(coef[1]), float(cov[1, 1] ** 0.5),
                 float(coef[2]), float(cov[2, 2] ** 0.5))


def passes_bar(model: Grade, baseline: Grade) -> bool:
    """The bar written before grading: B5 within ×1.3, and scatter and spread no worse than the baseline's."""
    return (abs(model.series["B5"]) < math.log10(1.3)
            and model.scatter <= baseline.scatter and model.spread < baseline.spread)


def feto_optimum(v_ratio: float, T_K: float = 1923.15) -> int:
    """%FetO (whole %) of maximum model L_P at fixed basicity, with Drain's nominal 10 MgO, 1 MnO, 3.3 P₂O₅."""
    def log_lp(feto: int) -> float:
        rest = 100.0 - 10.0 - 1.0 - 3.3 - feto
        return model_log_lp({"CaO": rest * v_ratio / (1.0 + v_ratio), "SiO2": rest / (1.0 + v_ratio),
                             "MgO": 10.0, "MnO": 1.0, "P2O5": 3.3, "FeO": float(feto)}, T_K)
    return max(range(3, 60), key=log_lp)


@dataclass(frozen=True)
class OxygenSplit:
    """Which half of the model fails, on the Suito–Inoue BaO heats where metal oxygen was measured."""

    n: int
    oxygen_bias: float              # model vs measured [O], log₁₀
    oxygen_scatter: float
    raoultian_bias: float           # X_FeO × the same Fe–O constant, vs measured [O]
    lp_slope: float                 # L_P residual per decade of X_FeO, model oxygen
    lp_slope_measured_oxygen: float  # the same with measured [O] fed in
    lp_scatter: float
    healy_scatter: float


def oxygen_split(points: tuple = lp2.HOLDOUT_BAO) -> OxygenSplit:
    """Grade the model's oxygen on its own, then its phosphorus with that oxygen replaced by the measurement."""
    rows = []
    for p in points:
        ox = suito_oxides(p)
        x_feo = cation_fractions(ox)[0]["FeO"]
        if x_feo > _BANYA_MAX_X_FEO:
            continue
        log_o = math.log10(p.o_metal)
        k = (_BANYA_FEO_A + _BANYA_FEO_B * p.T_K) / (_R_GAS * p.T_K) / math.log(10.0)
        rows.append((math.log10(x_feo), model_log_oxygen(ox, p.T_K) - log_o, math.log10(x_feo) + k - log_o,
                     model_log_lp(ox, p.T_K) - p.log_lp,
                     model_log_lp(ox, p.T_K, log_oxygen=log_o) - p.log_lp,
                     lp2.predicted_log_lp(p) - p.log_lp))
    R = np.array(rows)
    slope = lambda col: float(np.polyfit(R[:, 0], R[:, col], 1)[0])
    return OxygenSplit(len(R), float(R[:, 1].mean()), float(R[:, 1].std()), float(R[:, 2].mean()),
                       slope(3), slope(4), float(R[:, 3].std()), float(R[:, 5].std()))


@dataclass(frozen=True)
class Verdict:
    healy: Grade
    banya: Grade
    banya_ferric: Grade             # 30 % of iron as Fe³⁺ (Drain's six Fe²⁺ analyses give 22–39 %)
    passes: bool
    optimum: dict                   # %CaO/%SiO₂ → %FetO of maximum L_P
    split: OxygenSplit


def summary() -> Verdict:
    healy = grade(lp1.predicted_log_lp)
    banya = grade(lambda p: model_log_lp(drain_oxides(p), p.T_K))
    ferric = grade(lambda p: model_log_lp(drain_oxides(p, 0.30), p.T_K))
    return Verdict(healy, banya, ferric, passes_bar(banya, healy), {v: feto_optimum(v) for v in (2, 3, 4, 5)},
                   oxygen_split())
