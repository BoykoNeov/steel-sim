"""The posture registry — the ledger of non-validated constants, checked against the live engines.

Three things must never drift: (1) every registered constant resolves to a live module attribute and
equals what the engine carries (a rename or a re-centred value fails here, not in a docstring);
(2) every constant with a documented bracket sits inside it; (3) the rendered ``docs/posture.md`` is
byte-identical to what the registry renders now (the gallery-page drift-guard pattern). Plus the
structural rules the registry exists to make enforceable: only labelled specs may gate a verdict, and
:func:`steel.posture.sweep_bracket` reproduces the Slice-3 flagged-coefficient sweep.
"""
from __future__ import annotations

import math
from pathlib import Path

import pytest

from steel import grain, posture
from steel.posture import BY_NAME, REGISTRY, TIERS, sweep_bracket

_LEDGER = Path(posture.__file__).resolve().parents[1] / "docs" / "posture.md"


# --------------------------------------------------------------------------- #
# The ledger resolves against the live engines
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("p", REGISTRY, ids=[p.name for p in REGISTRY])
def test_registered_constant_resolves_and_is_finite(p):
    v = p.live()
    assert isinstance(v, float) and math.isfinite(v), f"{p.name} did not resolve to a finite number"


@pytest.mark.parametrize("p", [p for p in REGISTRY if p.bracket is not None],
                         ids=[p.name for p in REGISTRY if p.bracket is not None])
def test_bracketed_constant_sits_inside_its_documented_bracket(p):
    lo, hi = p.bracket
    assert lo < hi
    assert p.in_bracket() is True, f"{p.name} = {p.live()} is outside its documented bracket {p.bracket}"


def test_unbracketed_constant_reports_none_not_false():
    p = BY_NAME["kinetics.HARDENABILITY_SCALE"]
    assert p.bracket is None and p.in_bracket() is None


def test_names_unique_tiers_known_and_dotted():
    names = [p.name for p in REGISTRY]
    assert len(names) == len(set(names))
    for p in REGISTRY:
        assert p.tier in TIERS, f"{p.name}: unknown tier {p.tier!r}"
        assert "." in p.name and p.module and p.attr
        assert p.role and p.basis and p.unit


def test_dict_valued_entries_read_the_key():
    p = BY_NAME["slag._OPTICAL_BASICITY[FeO]"]
    assert p.attr == "_OPTICAL_BASICITY" and p.key == "FeO"
    from steel import slag
    assert p.live() == slag._OPTICAL_BASICITY["FeO"]


# --------------------------------------------------------------------------- #
# The structural rules the registry makes enforceable
# --------------------------------------------------------------------------- #
def test_only_labelled_specs_may_gate_a_verdict():
    for p in REGISTRY:
        assert p.threshold_ok == (p.tier == "labelled-spec"), (
            f"{p.name}: threshold_ok must be True exactly for labelled specs (tier {p.tier})")


def test_the_flagged_tier_carries_the_known_flagged_coefficients():
    flagged = {p.name for p in posture.by_tier("flagged")}
    assert "grain.ITT_K_P" in flagged
    assert BY_NAME["grain.ITT_K_P"].bracket == (400.0, 780.0)      # ADR 0010's 40–78 °C / 0.1 wt%
    assert BY_NAME["grain.ITT_K_P"].live() == grain.ITT_K_P == 500.0


# --------------------------------------------------------------------------- #
# sweep_bracket — the Slice-3 discipline as a helper
# --------------------------------------------------------------------------- #
def _cold_short_at(k_P: float, P_pct: float, d_um: float = 30.0) -> bool:
    """The cold-short verdict (DBTT above room temperature) with the P→DBTT slope set to ``k_P``.

    The law reads the module-level ``grain.ITT_K_P`` at call time (the game's sweep monkeypatches it the
    same way), so the coefficient is swapped in and restored around the call.
    """
    saved = grain.ITT_K_P
    grain.ITT_K_P = k_P
    try:
        dbtt = grain.cottrell_petch_dbtt_C(d_um, P_pct=P_pct)
    finally:
        grain.ITT_K_P = saved
    return dbtt > grain.ROOM_TEMPERATURE_C


def test_sweep_uses_the_documented_bracket_and_reports_invariance():
    # The crucible-arc ores were SET by this sweep: clean ore 0.010 % P and bog ore 0.400 % P both hold
    # their verdict at either end of the ITT_K_P bracket (game-slice3-built). Reproduced through the helper.
    clean = sweep_bracket(lambda k: _cold_short_at(k, 0.010), "grain.ITT_K_P")
    bog = sweep_bracket(lambda k: _cold_short_at(k, 0.400), "grain.ITT_K_P")
    assert (clean.lo, clean.hi, clean.value) == (400.0, 780.0, 500.0)
    assert clean.invariant and clean.at_value is False
    assert bog.invariant and bog.at_value is True


def test_sweep_exposes_a_verdict_that_depends_on_the_digit():
    # Somewhere in the ambiguous 0.15–0.25 % P band the verdict flips inside the bracket — exactly the
    # choice Slice 3 refused to offer. The helper must say so (invariant=False), not average it away.
    found = False
    for P in (0.10, 0.15, 0.20, 0.25, 0.30):
        r = sweep_bracket(lambda k, P=P: _cold_short_at(k, P), "grain.ITT_K_P")
        if not r.invariant:
            found = True
            assert r.at_lo is False and r.at_hi is True     # more slope ⇒ more brittle
    assert found, "expected at least one ambiguous P level inside the documented ITT_K_P bracket"


def test_sweep_refuses_to_invent_a_bracket_but_accepts_a_stated_factor():
    with pytest.raises(ValueError):
        sweep_bracket(lambda v: v > 1.0, "kinetics.HARDENABILITY_SCALE")
    r = sweep_bracket(lambda v: v > 1.0, "kinetics.HARDENABILITY_SCALE", factor=1.5)
    assert r.lo == pytest.approx(1.13 / 1.5) and r.hi == pytest.approx(1.13 * 1.5)
    assert r.at_lo is False and r.at_hi is True and r.invariant is False


# --------------------------------------------------------------------------- #
# The rendered ledger is in sync (drift guard)
# --------------------------------------------------------------------------- #
def test_ledger_markdown_is_in_sync():
    assert _LEDGER.is_file(), "docs/posture.md is missing — run `python -m steel.posture`"
    committed = _LEDGER.read_text(encoding="utf-8").replace("\r\n", "\n")
    assert committed == posture.render_markdown(), (
        "docs/posture.md is stale — regenerate with `python -m steel.posture` and commit.")


def test_ledger_lists_every_registered_constant_once():
    text = posture.render_markdown()
    for p in REGISTRY:
        assert text.count(f"`{p.name}`") == 1
