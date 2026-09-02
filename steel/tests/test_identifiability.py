"""Identifiability diagnostics — the co-variation wall computed on the repo's own holdouts.

These tests pin the *durable* facts of :mod:`steel.identifiability`: the generic diagnostics behave
(orthogonal columns → VIF 1; a duplicated column → VIF ∞; the SE formula reduces to the textbook
one-regressor case), and the three wall diagnoses hold as **signs / bands / orderings** — never exact
digits. Crucially, the module reads the sibling validation modules' data and the engines' cited
coefficients unchanged and fits nothing (asserted below).
"""
from __future__ import annotations

import math

import numpy as np
import pytest

from steel import identifiability as idf
from steel import slag, kinetics


# --------------------------------------------------------------------------- #
# The generic diagnostics
# --------------------------------------------------------------------------- #
def test_vif_is_one_for_orthogonal_columns_and_inf_for_a_duplicate():
    rng = np.random.default_rng(0)
    a = rng.normal(size=40)
    b = rng.normal(size=40)
    b -= a * (a @ b) / (a @ a)                       # orthogonalise
    X = np.column_stack([np.ones(40), a, b])
    v = idf.vif(idf.Design(("1", "a", "b"), X))
    assert v["a"] == pytest.approx(1.0, abs=0.05)
    assert v["b"] == pytest.approx(1.0, abs=0.05)
    Xd = np.column_stack([np.ones(40), a, a])
    assert idf.vif(idf.Design(("1", "a", "a2"), Xd))["a"] == math.inf


def test_would_be_se_matches_the_one_regressor_textbook_formula():
    x = np.linspace(-1.0, 1.0, 11)
    X = np.column_stack([np.ones_like(x), x])
    se = idf.would_be_se(idf.Design(("1", "x"), X), sigma=0.5)
    assert se["x"] == pytest.approx(0.5 / math.sqrt(float((x ** 2).sum())))
    assert se["1"] == pytest.approx(0.5 / math.sqrt(11.0))


def test_condition_number_is_units_free_and_ordered():
    x = np.linspace(1.0, 2.0, 10)
    d1 = idf.Design(("1", "x"), np.column_stack([np.ones(10), x]))
    d2 = idf.Design(("1", "x"), np.column_stack([np.ones(10), 1000.0 * x]))   # rescaled column
    assert idf.condition_number(d1) == pytest.approx(idf.condition_number(d2), rel=1e-9)
    d3 = idf.Design(("1", "x"), np.column_stack([np.ones(10), x - x.mean()]))  # centred → better conditioned
    assert idf.condition_number(d3) < idf.condition_number(d1)


def test_design_fix_appends_rows_without_touching_the_original():
    d = idf.healy_drain_design()
    d2 = d.with_rows(idf.healy_t_sweep_rows(3))
    assert d.n == 33 and d2.n == 36 and d2.k == d.k


# --------------------------------------------------------------------------- #
# Nothing is fitted; the cited coefficients are read from the engines unchanged
# --------------------------------------------------------------------------- #
def test_reads_the_pinned_cited_coefficients():
    assert idf.HEALY_CITED == {"1e4/T": slag.HEALY_T / 1.0e4, "%CaO": slag.HEALY_CAO, "log Fe_t": slag.HEALY_FE}
    assert (slag.HEALY_T, slag.HEALY_CAO, slag.HEALY_FE, slag.HEALY_CONST) == (22350.0, 0.08, 2.5, -16.0)
    assert idf.BAINITE_CITED["C"] == pytest.approx(kinetics.BAINITE_BC_COEFFS["C"] / math.log(10.0))
    assert kinetics.BAINITE_BC_COEFFS["C"] == 10.18


# --------------------------------------------------------------------------- #
# Wall 1 — Healy's T-term is NOT design-confounded on Drain; the block is misfit
# --------------------------------------------------------------------------- #
def test_healy_temperature_term_has_unit_vif_on_drain():
    w = idf.healy_wall()
    assert w.design.n == 33
    assert w.grade.vif < 1.2                                   # the T column stands on its own
    assert abs(w.confound[2]) < 0.2                             # r(1/T, log Fe_t) over all 33 rows ≈ 0


def test_healy_precision_is_misfit_limited_not_data_limited():
    w = idf.healy_wall()
    g = w.grade
    assert g.rel_floor < 0.05                                   # ±2 % at the repeatability floor
    assert 0.15 < g.rel_observed < 0.40                         # ±25 % at the cited model's residual
    assert w.sigma_observed > 5.0 * w.sigma_floor               # the residual is far above the floor
    # A twelve-heat fixed-composition sweep buys little: the residual is the lime misfit, not T noise.
    assert w.fix.rel_after > 0.5 * g.rel_observed


def test_pooling_a_second_system_inflates_healy_vifs():
    v = idf.summary()
    assert v.healy_pooled_vif["1e4/T"] > 2.0
    assert v.healy_pooled_vif["%CaO"] > 5.0
    assert v.healy_suito_alone_vif_T == math.inf                # one temperature ⇒ exactly singular


# --------------------------------------------------------------------------- #
# Wall 2 — the −log a_O term is genuinely unseen on the clean L_S heats
# --------------------------------------------------------------------------- #
def test_ls_lambda_and_oxygen_are_confounded_on_the_clean_heats():
    w = idf.ls_wall()
    assert w.design.n == 8
    assert w.confound[2] < -0.6                                 # Λ ↔ log a_O, the gas sets FeO
    assert w.grade.vif > 1.8


def test_ls_oxygen_slope_cannot_be_told_from_zero_and_the_fix_can():
    w = idf.ls_wall()
    assert w.grade.rel_observed > 1.0                           # SE exceeds the cited |−1|
    assert w.fix.rows_added == 4
    assert w.fix.rel_after < 0.35                               # four matched-Λ heats across 2 decades of pO₂
    assert w.fix.vif_after < 1.2


def test_ls_full_cited_form_is_hopeless_at_eight_points():
    v = idf.summary()
    assert min(v.ls_full_vif.values()) > 50.0


# --------------------------------------------------------------------------- #
# Wall 3 — the bainite factor is under-identified among Ni/Cr/Mo, not on the carbon axis
# --------------------------------------------------------------------------- #
def test_bainite_carbon_axis_is_separable_but_alloy_split_is_not():
    w = idf.bainite_wall()
    v = {t.name: t.vif for t in w.terms}
    assert v["C"] < 3.0
    assert v["Ni"] > 8.0 and v["Mo"] > 8.0
    assert max(v["Ni"], v["Mo"]) > 3.0 * v["C"]
    red = idf.vif(idf.bainite_atlas_design(reduced=True))
    assert red["C"] < 2.0 and red["Ni+Cr+Mo"] < 2.0


def test_bainite_fix_is_single_alloy_steels_not_plain_carbon():
    w = idf.bainite_wall()
    assert w.fix.vif_after < 2.0 and w.fix.rel_after < w.grade.rel_observed
    # Two plain-carbon steels do NOT help the Ni column — the carbon axis was never the problem.
    d = idf.bainite_atlas_design().with_rows([[1.0, 0.45, 0.70, 0.0, 0.0, 0.0], [1.0, 0.60, 0.70, 0.0, 0.0, 0.0]])
    assert idf.vif(d)["Ni"] > 8.0


def test_summary_bundles_the_three_walls():
    v = idf.summary()
    assert v.healy.term_under_test == "1e4/T"
    assert v.ls.term_under_test == "log a_O"
    assert v.bainite.term_under_test == "Ni"
    for w in (v.healy, v.ls, v.bainite):
        assert w.grade in w.terms and w.fix.rows_added > 0
