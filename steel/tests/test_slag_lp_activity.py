"""The cited activity-based L_P model graded against Healy (H1/H2/H3, ADR 0014): a recorded negative."""
from __future__ import annotations

import math

import pytest

from steel import slag_lp_activity as la
from steel import slag_lp_validation as lp1
from steel.slag import _BANYA_ALPHA


@pytest.fixture(scope="module")
def verdict() -> la.Verdict:
    return la.summary()


def test_phosphorus_energies_reproduce_the_published_cross_terms():
    """Ban-ya prints RT ln γ(PO2.5) expanded (Eq. 38); each cross-term must follow from Table 1."""
    printed = {("FeO", "Fe2O3"): 1920, ("FeO", "CaO"): -251040, ("FeO", "MgO"): -102510, ("FeO", "SiO2"): 94140,
               ("Fe2O3", "CaO"): -140590, ("Fe2O3", "MgO"): -20090, ("Fe2O3", "SiO2"): 65680,
               ("CaO", "MgO"): -188280, ("CaO", "SiO2"): -33470, ("MgO", "SiO2"): 112960}
    a = lambda i, j: _BANYA_ALPHA[frozenset((i, j))]
    for (j, k), value in printed.items():
        assert a("P2O5", j) + a("P2O5", k) - a(j, k) == pytest.approx(value, abs=1.0), (j, k)


def test_reaction_energy_agrees_with_fig_12_not_with_the_printed_eq_40():
    for T_K in (1823.15, 1923.15):
        log_k = -la.phosphorus_reaction_dg(T_K) / (la._R_GAS * T_K * math.log(10.0))
        assert log_k == pytest.approx(328.0 / T_K - 0.936, abs=0.005)
        a, b = la.EQ40_PRINTED
        assert abs(-(a + b * T_K) / (la._R_GAS * T_K * math.log(10.0)) - log_k) > 0.3


def test_the_reactions_compose():
    """Feeding the model's own oxygen back in is the identity, so only a measured oxygen changes the result."""
    ox = la.drain_oxides(lp1.HOLDOUT[0])
    own = la.model_log_oxygen(ox, 1923.15)
    assert la.model_log_lp(ox, 1923.15, log_oxygen=own) == pytest.approx(la.model_log_lp(ox, 1923.15))


def test_ferric_split_conserves_iron():
    fe = lambda ox: ox["FeO"] / la._MASS["FeO"] + 2.0 * ox["Fe2O3"] / la._MASS["Fe2O3"]
    p = lp1.HOLDOUT[0]
    assert fe(la.drain_oxides(p, 0.3)) == pytest.approx(fe(la.drain_oxides(p)), rel=1e-3)


def test_the_model_fails_the_bar(verdict):
    assert not verdict.passes
    assert verdict.banya.series["B5"] < -math.log10(1.3)        # now low, where Healy is high
    assert verdict.banya.scatter > verdict.healy.scatter
    assert verdict.banya_ferric.bias < verdict.banya.bias       # the measured Fe³⁺ makes it worse


def test_lime_drift_shrinks_but_an_feo_tilt_replaces_it(verdict):
    h, b = verdict.healy, verdict.banya
    assert 0.0 < b.lime_slope < 0.6 * h.lime_slope
    assert b.feo_slope > 5.0 * b.feo_slope_se
    assert abs(b.feo_slope) > 2.0 * abs(h.feo_slope)


def test_feo_optimum_exists_but_far_above_the_reported_one(verdict):
    assert all(30 <= f <= 50 for f in verdict.optimum.values())
    assert verdict.optimum[5] < verdict.optimum[2]


def test_the_fault_is_in_the_phosphate_term_not_the_oxygen(verdict):
    s = verdict.split
    assert abs(s.oxygen_bias) < math.log10(1.2) and s.oxygen_scatter < math.log10(1.25)
    assert abs(s.oxygen_bias) < abs(s.raoultian_bias)
    assert s.lp_slope_measured_oxygen > 0.6 * s.lp_slope > 0.0
    assert s.lp_scatter > s.healy_scatter
