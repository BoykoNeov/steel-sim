"""The crucible arc (``game.md`` §6, Slice 3) — four products, four win conditions, and the flag that must not leak.

The Slice-3 analogue of Slice 1's losability suite and Slice 2's ramp. Four things are pinned here:

1. **Every product is winnable** — its reference recipe wins, and it wins *for its own reason*.
2. **Every product is losable** — one test per claimed lever, twelve in all.
3. **No product is judged by another's spec** — the judge matrix. This is the slice's whole point: grading a
   bloomery against an alloy-steel spec was the misrepresentation being removed.
4. **The flagged slope does not leak into gameplay** — ``grain.ITT_K_P`` is a *bracket*, not a pinned
   number (ADR 0010), so every phosphorus verdict is swept across it and must not move. This is the test
   that sets the ore compositions, not the other way round.

Plus the structural guards: one trail step per turn, the state stays immutable, and the **converter route's
golden run is untouched** by the arc's existence.
"""
from dataclasses import replace

import pytest

from steel import carburize as cb
from steel import grain
from steel import hot_work as hw
from steel.heat_state import COLD_SHORT

from game import arc
from game import products as pd


# --------------------------------------------------------------------------- #
# 1. Winnable — each reference recipe wins, for its own reason
# --------------------------------------------------------------------------- #
def _ore_for(product):
    """Wootz needs the V-bearing ore; every other product plays the clean Swedish one."""
    return pd.WOOTZ_ORE if product is pd.WOOTZ else pd.SWEDISH_ORE


@pytest.mark.parametrize("product", pd.PRODUCTS, ids=[p.key for p in pd.PRODUCTS])
def test_every_product_is_winnable_with_its_reference_recipe(product):
    verdict = arc.judge(arc.play_arc(ore=_ore_for(product), product=product))
    assert verdict.won, f"{product.name} reference recipe should win, got: {verdict.failures}"
    assert verdict.product is product
    assert verdict.failures == ()


def test_the_four_win_conditions_are_actually_different():
    # The finding the slice rests on: four products, four judges, four distinct headline claims.
    headlines = {arc.judge(arc.play_arc(ore=_ore_for(p), product=p)).headline for p in pd.PRODUCTS}
    assert len(headlines) == len(pd.PRODUCTS)


# --------------------------------------------------------------------------- #
# 2. Losable — one case per claimed lever (the acceptance bar)
# --------------------------------------------------------------------------- #
LOSING_CASES = [
    # (label, product, ore, fuel, recipe tweaks, a fragment the failure must name)
    ("fuel sulfur", pd.WROUGHT_IRON, pd.SWEDISH_ORE, pd.MINERAL_COAL, {}, "red-short"),
    ("ore phosphorus", pd.WROUGHT_IRON, pd.BOG_ORE, pd.CHARCOAL, {}, "cold-short"),
    ("cementation too short", pd.BLISTER_STEEL, pd.SWEDISH_ORE, pd.CHARCOAL,
     {"cement_days": 3.0}, "sap core"),
    ("pack too cool", pd.BLISTER_STEEL, pd.SWEDISH_ORE, pd.CHARCOAL,
     {"cement_T": 880.0}, "sap core"),
    ("bars too thick", pd.BLISTER_STEEL, pd.SWEDISH_ORE, pd.CHARCOAL,
     {"bar_thickness": 0.030}, "sap core"),
    ("melt too lean (under-cemented)", pd.CRUCIBLE_STEEL, pd.SWEDISH_ORE, pd.CHARCOAL,
     {"cement_days": 2.0}, "too soft"),
    ("melt too carbon-rich (over-cemented)", pd.CRUCIBLE_STEEL, pd.SWEDISH_ORE, pd.CHARCOAL,
     {"cement_days": 14.0}, "too soft"),
    ("section too thick", pd.CRUCIBLE_STEEL, pd.SWEDISH_ORE, pd.CHARCOAL,
     {"part_diameter": 0.015}, "too soft"),
    ("quench too mild", pd.CRUCIBLE_STEEL, pd.SWEDISH_ORE, pd.CHARCOAL,
     {"quench_medium": "air"}, "too soft"),
    ("clean ore, no vanadium", pd.WOOTZ, pd.SWEDISH_ORE, pd.CHARCOAL, {}, "carbide-former"),
    ("forged above the window", pd.WOOTZ, pd.WOOTZ_ORE, pd.CHARCOAL,
     {"forge_peak_C": 950.0}, "not cycled"),
    ("too few forging cycles", pd.WOOTZ, pd.WOOTZ_ORE, pd.CHARCOAL, {"forge_cycles": 3}, "not cycled"),
    # Under-cement, then charge the crucible only to 0.60 %C: below the eutectoid there is no proeutectoid
    # cementite network to band, so no forging schedule can save it.
    ("melt not hypereutectoid", pd.WOOTZ, pd.WOOTZ_ORE, pd.CHARCOAL,
     {"cement_days": 2.0, "crucible_carbon": 0.60}, "hypereutectoid"),
]


@pytest.mark.parametrize("label,product,ore,fuel,tweaks,fragment", LOSING_CASES,
                         ids=[c[0] for c in LOSING_CASES])
def test_every_claimed_lever_is_losable(label, product, ore, fuel, tweaks, fragment):
    recipe = replace(arc.reference_recipe(product), **tweaks)
    verdict = arc.judge(arc.play_arc(ore=ore, fuel=fuel, product=product, recipe=recipe))
    assert not verdict.won, f"{label} should lose {product.name} but it won"
    assert any(fragment in f for f in verdict.failures), \
        f"{label} should fail naming {fragment!r}, got: {verdict.failures}"


# --------------------------------------------------------------------------- #
# 3. The judge matrix — no product is judged by another's spec
# --------------------------------------------------------------------------- #
def test_wrought_iron_is_not_failed_for_being_unhardenable():
    # The misrepresentation this slice removes: wrought iron does not harden, and that is not a defect.
    verdict = arc.judge(arc.play_arc(product=pd.WROUGHT_IRON))
    assert verdict.won
    assert any("will not harden" in n for n in verdict.notes), "the fact should be REPORTED…"
    assert not any("harden" in f for f in verdict.failures), "…and never counted as a failure"


def test_crucible_steel_is_judged_on_hardness_not_martensite_fraction():
    # The probe-caught trap: martensite FRACTION falls as carbon rises (Ms drops, retained austenite
    # rises), so the alloy route's 90 % spec would fail a good crucible steel for a correct reason.
    from steel.heat_state import MIN_MARTENSITE_SPEC
    from steel.sweep import evaluate

    state = arc.play_arc(product=pd.CRUCIBLE_STEEL)
    outcome = evaluate(state.heat.as_steel(), medium=state.recipe.quench_medium,
                       diameter=state.recipe.part_diameter)
    assert arc.judge(state).won, "this steel is a good crucible steel"
    assert outcome.result.martensite < MIN_MARTENSITE_SPEC, \
        "…and it would FAIL the alloy route's martensite spec — which is exactly why it must not be used"
    assert outcome.HV >= pd.TOOL_HARDNESS_HV


def test_wootz_is_judged_on_the_pattern_and_not_on_hardness():
    # Wootz is hypereutectoid; the fully-austenitized back end reads such a melt as SOFT on a quench
    # (retained austenite — a named ceiling). The pattern judge must not care.
    from steel.sweep import evaluate

    state = arc.play_arc(ore=pd.WOOTZ_ORE, product=pd.WOOTZ)
    outcome = evaluate(state.heat.as_steel(), medium="water", diameter=0.005)
    assert outcome.HV < pd.TOOL_HARDNESS_HV, "the back end reads this melt as soft…"
    assert arc.judge(state).won, "…and the wootz verdict is the pattern, so it wins anyway"


def test_blister_judge_reads_the_gradient_the_heat_cannot_carry():
    # The design decision: the profile rides on the state because a Heat's single composition vector
    # cannot express a gradient. Pull it apart and the judge must lose its evidence.
    state = arc.play_arc(product=pd.BLISTER_STEEL)
    assert state.profile is not None
    assert state.profile.C[0] > state.heat.composition.C > state.profile.C[-1], \
        "surface > conserved mean > centre — the gradient the judge grades"


def test_blister_landing_range_is_the_measured_one():
    # Mackenzie & Whiteman 2006 Table 3: real blister bars run 0.25 -> 1.45 %C. The spec is theirs.
    assert pd.BLISTER_MEAN_C_MIN == 0.25 and pd.BLISTER_MEAN_C_MAX == 1.45
    state = arc.play_arc(product=pd.BLISTER_STEEL)
    assert pd.BLISTER_MEAN_C_MIN <= state.heat.composition.C <= pd.BLISTER_MEAN_C_MAX


# --------------------------------------------------------------------------- #
# 4. The flagged slope must not leak into gameplay (the blocking design constraint)
# --------------------------------------------------------------------------- #
#: The documented bracket ``grain.ITT_K_P`` sits inside: 40–78 °C per 0.1 wt% P (ADR 0010).
ITT_K_P_BRACKET = (400.0, 500.0, 780.0)


@pytest.mark.parametrize("k", ITT_K_P_BRACKET)
@pytest.mark.parametrize("ore,expected_cold_short",
                         [(pd.SWEDISH_ORE, False), (pd.BOG_ORE, True), (pd.WOOTZ_ORE, False)],
                         ids=["swedish-clean", "bog-phosphoric", "indian-vanadium"])
def test_phosphorus_verdict_is_invariant_across_the_flagged_slope(monkeypatch, k, ore,
                                                                  expected_cold_short):
    # grain.ITT_K_P is a FLAGGED bracket, not a pinned number. A win/lose verdict that moved with it would
    # be the flag talking, not the physics — so both ores must sit on a shelf where the verdict holds at
    # BOTH ends. This test is what SET the ore compositions (the 0.15-0.25 % band is not offered at all).
    monkeypatch.setattr(grain, "ITT_K_P", k)
    verdict = arc.judge(arc.play_arc(ore=ore, product=pd.WROUGHT_IRON))
    assert verdict.won is not expected_cold_short, (
        f"{ore.name} at ITT_K_P={k}: cold-short verdict moved with the flagged slope"
    )


def test_every_offered_ore_is_covered_by_the_sweep():
    # The sweep above is what SET the ore compositions, so every ore the UI offers must be in it —
    # otherwise an ore could ship on an unswept phosphorus level.
    swept = {pd.SWEDISH_ORE, pd.BOG_ORE, pd.WOOTZ_ORE}
    assert set(pd.ARC_ORES) == swept, "an offered ore is not covered by the flagged-slope sweep"


def test_the_ambiguous_phosphorus_band_is_not_offered_as_an_ore():
    # Anything in 0.15-0.25 % P flips somewhere inside the bracket, so no ore may sit there.
    for ore in pd.ARC_ORES:
        assert not (0.13 < ore.P < 0.28), \
            f"{ore.name} sits in the band where the flagged slope decides the verdict"


# --------------------------------------------------------------------------- #
# 5. Structural guards — turns, immutability, and the converter route left alone
# --------------------------------------------------------------------------- #
def test_each_turn_appends_exactly_one_trail_step_and_never_mutates():
    state = arc.new_arc(product=pd.WOOTZ, ore=pd.WOOTZ_ORE)
    assert len(state.heat.history) == 1                      # the bloomery-smelt origin
    while not state.done:
        before, before_len = state, len(state.heat.history)
        state = arc.advance(state)
        assert len(state.heat.history) == before_len + 1
        assert before.stage == state.stage - 1               # the earlier state is untouched
        assert len(before.heat.history) == before_len
    assert state.stage == pd.WOOTZ.stages


def test_a_shorter_product_stops_at_its_own_exit_point():
    for product in pd.PRODUCTS:
        state = arc.play_arc(ore=_ore_for(product), product=product)
        assert state.stage == product.stages
        with pytest.raises(RuntimeError):
            arc.advance(state)


def test_judging_an_unfinished_product_raises():
    with pytest.raises(RuntimeError):
        arc.judge(arc.new_arc(product=pd.CRUCIBLE_STEEL))


def test_the_judges_do_not_mutate_the_canonical_trail():
    # The judges run consequence engines (cold_short_check appends a step to ITS copy); the arc's own Heat
    # must come back untouched, so the trail records what was DONE, not what was checked.
    state = arc.play_arc(product=pd.WROUGHT_IRON)
    trail_before = tuple(s.summary for s in state.heat.history)
    arc.judge(state)
    assert tuple(s.summary for s in state.heat.history) == trail_before


def test_the_converter_route_golden_run_is_untouched_by_the_arc():
    # The two chains are siblings, not a generalization: importing and playing the arc must not perturb
    # the Slice-0/1/2 golden run in any way.
    from steel.demo_capstone import FOIL_CARBON, REF_CARBON, run_chain
    from game import state as gs

    for carbon in (REF_CARBON, FOIL_CARBON):
        assert gs.play_to_end(carbon).heat == run_chain(carbon).part, \
            f"the arc's existence perturbed the converter golden run at C={carbon}"


# --------------------------------------------------------------------------- #
# 6. The engine seam this slice promoted
# --------------------------------------------------------------------------- #
def test_carburize_seam_rebases_onto_the_parent_trail_and_conserves_carbon():
    state = arc.new_arc(product=pd.BLISTER_STEEL)
    state = arc.advance(state)                               # consolidate
    parent = state.heat
    heat, profile = cb.carburize_bar_onto(parent, T_carburize=1000.0, t_hours=14 * 24,
                                          half_thickness=arc.SHEFFIELD_BAR_M / 2)
    assert heat.history[:-1] == parent.history               # the trail is inherited, not restarted
    assert heat.history[-1].name == "cementation"
    # The homogenized carbon is the ENGINE's conserved mass balance, never an ad-hoc average (the
    # regression guard: the real conservation leg is pinned upstream in carburize's own suite).
    conserved = profile.C_core + profile.mass_uptake / profile.length
    assert heat.composition.C == pytest.approx(conserved, rel=1e-12)
    assert heat.composition.C == pytest.approx(float(profile.C.mean()), rel=1e-6)


def test_carburize_seam_refuses_a_boundary_that_would_drive_carbon_outward():
    from steel.heat_state import Heat
    from steel.sweep import Steel

    rich = Heat(composition=Steel(C=2.0, Mn=0.05, Si=0.03, Ni=0.0, Cr=0.0, Mo=0.0))
    with pytest.raises(ValueError, match="nothing to carburize"):
        cb.carburize_bar_onto(rich, T_carburize=1000.0)


def test_the_bloom_note_reads_the_f1_crossover_live():
    # The rationale is a live engine read, not baked prose (and the composition it explains is asserted --
    # the note must say so rather than implying the carbon was computed).
    from steel import reduction as rd

    crossover = rd.crossover_temperature(rd.REACTIONS["C->CO"], rd.REACTIONS["Fe->FeO"])
    note = pd.bloom_note()
    assert f"{crossover:.0f}" in note
    assert "NOT a computed one" in note


def test_the_fuel_is_what_puts_sulfur_in_the_bloom():
    charcoal = arc.new_arc(fuel=pd.CHARCOAL).heat.composition
    coal = arc.new_arc(fuel=pd.MINERAL_COAL).heat.composition
    assert charcoal.S == pd.CHARCOAL.sulfur_pct and coal.S == pd.MINERAL_COAL.sulfur_pct
    assert charcoal.P == coal.P, "the ore sets phosphorus, the fuel sets sulfur — one axis each"
    assert not hw.red_short_assessment(charcoal.Mn, charcoal.S).red_short
    assert hw.red_short_assessment(coal.Mn, coal.S).red_short


# --------------------------------------------------------------------------- #
# 7. The demo — the runnable face stays honest
# --------------------------------------------------------------------------- #
def test_demo_plays_every_product_and_every_loss():
    from game import demo_arc

    demo = demo_arc.compute()
    assert len(demo.outcomes) == len(pd.PRODUCTS)
    assert all(o.won for o in demo.outcomes), "every product's intended run should win"
    assert len(demo.losses) == 5 and all(not o.won for _, o in demo.losses), \
        "every demonstrated loss should actually lose"
    assert len(demo.profiles) == len(demo_arc.CEMENT_DAYS)


def test_demo_shows_the_hardenability_contrast_the_arc_exists_for():
    from game import demo_arc

    demo = demo_arc.compute()
    wrought, crucible = demo.by_key("wrought"), demo.by_key("crucible")
    # Same sealed back end, same quench: the only thing that changed is the carbon.
    assert wrought.HV < 200 and crucible.HV > pd.TOOL_HARDNESS_HV
    assert crucible.HV > 4 * wrought.HV


def test_demo_summary_prints_without_error(capsys):
    from game import demo_arc

    demo_arc.print_summary(demo_arc.compute())
    out = capsys.readouterr().out
    for product in pd.PRODUCTS:
        assert product.name in out
    assert "sap" in out                                   # the period term the blister judge turns on
    assert "does NOT model" in out                        # the ceilings are printed, not buried


# --------------------------------------------------------------------------- #
# 8. The melt: what it legitimately fixes, and what it must refuse
# --------------------------------------------------------------------------- #
def test_melting_clears_the_sap_core_and_says_why():
    # Melting genuinely destroys the gradient — that IS what the crucible was for, so a sap-cored bar is
    # rightly rescued. What must not happen is it being rescued SILENTLY while the defect flag rides along
    # on a heat the judge then calls sound.
    recipe = replace(arc.reference_recipe(pd.CRUCIBLE_STEEL), cement_days=3.0, crucible_carbon=0.85)
    blister = arc.play_arc(product=pd.BLISTER_STEEL,
                           recipe=replace(recipe, crucible_carbon=None))
    assert blister.heat.has_defect(cb.SAP_CORE), "this cementation really does leave a sap core"

    melted = arc.play_arc(product=pd.CRUCIBLE_STEEL, recipe=recipe)
    assert not melted.heat.has_defect(cb.SAP_CORE), "the melt destroys the gradient, so the flag must clear"
    assert "sap" in melted.heat.history[-1].summary, "…and the trail must say so, not drop it silently"
    assert arc.judge(melted).won


def test_the_melt_refuses_to_dilute_carbon_it_never_made():
    # The crucible can ADD carbon (charcoal). Taking a bar DOWN would need wrought iron this run never
    # produced — so the seam refuses rather than quietly inventing the material.
    recipe = replace(arc.reference_recipe(pd.CRUCIBLE_STEEL), crucible_carbon=0.20)
    with pytest.raises(ValueError, match="diluting needs wrought iron"):
        arc.play_arc(product=pd.CRUCIBLE_STEEL, recipe=recipe)


def test_over_cementing_is_a_real_way_to_lose_the_crucible_product():
    # Past ~1.06 %C the melt is too carbon-rich to harden well (Ms falls, austenite is retained) — so
    # "cement for longer" is not a free win, which is why crucible tool steel sat near 1 %C, not 1.4.
    over = arc.play_arc(product=pd.CRUCIBLE_STEEL,
                        recipe=replace(arc.reference_recipe(pd.CRUCIBLE_STEEL), cement_days=14.0))
    assert over.heat.composition.C > arc.play_arc(product=pd.CRUCIBLE_STEEL).heat.composition.C
    assert not arc.judge(over).won
