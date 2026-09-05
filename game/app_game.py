"""``game.app_game`` — the paper-thin Streamlit surface (the ONLY place ``import streamlit`` lives).

The one UI layer of the ``game/`` package (``game.md`` §4): every value it shows is computed by a tested
helper in :mod:`game.state` / :mod:`game.knobs` / :mod:`game.choices` / :mod:`game.teach` /
:mod:`game.figures`, so the only statements here that can raise are ``st.*`` calls and the figure builder
(matplotlib-absent → an ``st.info`` hint). Not unit-tested (ADR 0002 — the UI is reach); the firewall test
asserts ``streamlit`` is confined to this file and imported lazily.

**Slice 1 — the gauntlet.** Slice 0 made the capstone chain playable with a single knob; every other stage
auto-ran, so there was nothing else to get wrong. Slice 1 makes **every stage a decision** (:mod:`game.choices`):
before each sealed stage runs, the player chooses (blow endpoint, dephosphorization, kill metal, vacuum,
desulfurization, ferroalloys, quench). A wrong call plants a latent flaw the live ``Heat`` carries; the
finished part is judged by the **post-mortem** (:mod:`game.postmortem`), which reports which defect each
mistake became. Take every recommendation and the part is sound — and *exactly* reproduces the capstone
golden run (the recipe never drifts off the reference). Casting is an honest pass-through (no pass/fail
lever on this grade), surfaced as such.

Run it::

    pip install -e .[viz,app]                 # matplotlib (viz) + streamlit (app)
    streamlit run game/app_game.py
"""
from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

# --- run-as-script bootstrap: repo root on sys.path BEFORE the absolute imports (the app.py idiom).
_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from game import arc as ga
from game import choices as ch
from game import knobs as kn
from game import presets as pr
from game import products as gp
from game import state as gs
from game import teach as tc
from game.figures import blow_curve_figure as _blow_curve_figure


def blow_curve_figure(carbon: float):
    """The blow-curve figure for one endpoint, with pyplot's registry hold dropped (so :func:`main`'s
    cache — not matplotlib's global table — owns it; a rerun leaks nothing). Matplotlib stays lazy."""
    from steel.plots import release_figure
    return release_figure(_blow_curve_figure(carbon))

_SESSION_KEY = "game_state"
_ARC_KEY = "arc_state"
_VIZ_HINT = "Install the figure: `pip install -e .[viz,app]`"

#: The two playable routes (Slice 3). They are siblings, not one generalized chain: the converter route
#: makes ONE product judged by one spec; the crucible arc makes four, each judged by its own.
CONVERTER_ROUTE = "Converter route — make modern alloy steel (4140)"
CRUCIBLE_ROUTE = "Crucible arc — wrought iron, blister, crucible steel, wootz"


def _why_cards(st, knob: str, *, carbon_target: float | None = None) -> None:
    """Render the educational why-card(s) for a knob (numbers read live; verified/flavor chipped)."""
    for card in tc.knob_why_cards(knob, carbon_target=carbon_target):
        chip = "✅ verified" if card.label == tc.VERIFIED else "🟡 flavor"
        with st.expander(f"{chip} · {card.title}"):
            st.markdown(card.body)
            st.caption(f"source: {card.source}")


def _carbon_decision(st, state: gs.GameState) -> dict:
    """The decarb blow — the one continuous knob: a slider over the validated C–O τ-curve + the figure."""
    carbon = st.slider(
        "Blow endpoint — carbon (wt %)", kn.BLOW_C_MIN, kn.BLOW_C_MAX, float(state.recipe.carbon), 0.01,
        help="Where you stop the carbon blow. The 4140 grade window is the aim.",
    )
    pos = kn.endpoint_position(carbon)
    lo, hi = pos.window
    msg = {
        "on-aim": f"On aim — {carbon:.2f} %C is inside the {lo:.2f}–{hi:.2f} % grade window.",
        "over-blow": f"Over-blown — {carbon:.2f} %C is below the {lo:.2f} % floor (off-grade + over-oxidized).",
        "under-blow": f"Under-blown — {carbon:.2f} %C is above the {hi:.2f} % ceiling (carbon left in).",
    }[pos.zone]
    (st.success if pos.zone == "on-aim" else st.warning)(msg)
    try:
        # Cached per endpoint and rendered once: dragging the slider back over a value it has
        # already seen costs a re-display, not a rebuild.
        from steel.plots import figure_png
        fig = st.cache_resource(show_spinner=False, max_entries=128)(blow_curve_figure)(carbon)
        st.image(figure_png(fig), width="stretch")
    except ImportError:
        st.info(_VIZ_HINT)
    if state.educational:
        _why_cards(st, "carbon", carbon_target=carbon)
    return {"carbon": carbon}


def _named_decision(st, state: gs.GameState, knob: str) -> dict:
    """A named-choice knob (slag / kill metal / vacuum / ferroalloy / quench) from the tested option table."""
    decision = ch.DECISIONS[knob]
    choice = st.radio(
        decision.prompt, decision.options, index=decision.default_index(),
        format_func=lambda o: o.label,
    )
    (st.caption if choice.recommended else st.warning)(
        ("Recommended — " if choice.recommended else "Risky — ") + choice.note)
    if state.educational:
        _why_cards(st, knob)
    return {knob: choice.value}


def _render_decision(st, state: gs.GameState, stage: gs.Stage) -> dict:
    """Render the upcoming stage's decision(s) and return the chosen recipe overrides (``{}`` for casting)."""
    knobs = ch.stage_decisions(stage.name, state.method)  # era-gated (Slice 2): historical eras → carbon only
    if not knobs:                                          # casting / a method-fixed stage — no player knob
        if stage.name == "cast":
            st.caption("No decision here: on this grade casting can't spoil the part — it sets the segregation "
                       "band the heat-treat inherits (Chvorinov time + Scheil centerline).")
        else:
            st.caption(f"No decision here — {state.method.name} runs this stage with its era's fixed "
                       f"good-practice chemistry. The era (and the ore) was the decision.")
        return {}
    overrides: dict = {}
    for knob in knobs:
        overrides.update(_carbon_decision(st, state) if knob == "carbon" else _named_decision(st, state, knob))
    return overrides


def _trail_block(st, heat) -> None:
    """Render the live provenance trail — the post-mortem the spine builds for free."""
    st.markdown("##### Provenance trail — one Heat, the whole chain")
    for step in heat.history:
        mark = "·" if step.in_spec is None else ("✓" if step.in_spec else "✗")
        st.markdown(f"{mark} **{step.name}** — {step.summary}")


def _post_mortem_block(st, r: dict) -> None:
    """The finished-part verdict: sound vs spoiled + the consequences, each tied to the stage that planted it."""
    m1, m2 = st.columns(2)
    m1.metric("Finished part", r["martensite_str"])
    m2.metric("Verdict", "SOUND" if r["sound"] else "SPOILED")
    (st.success if r["sound"] else st.error)(r["verdict"])
    if r["consequences"]:
        st.markdown("##### What went wrong — the post-mortem")
        for c in r["consequences"]:
            st.markdown(f"**{c['headline']}** — planted at *{c['planted_by']}*")
            st.caption(c["detail"])
    elif not r["sound"]:
        st.caption("Off the grade window — the blow or the trim put the composition out of spec.")
    st.caption("Every verdict is the sealed engines' own, read off the one Heat you played — the game adds "
               "no physics (`game.md` §2).")


def _method_panel(st, method: pr.Method) -> None:
    """The tier-3 era panel (educational): what this era conquered, numbers read live; verified/flavor chipped."""
    for card in tc.method_why_cards(method):
        chip = "✅ verified" if card.label == tc.VERIFIED else "🟡 flavor"
        with st.expander(f"{chip} · {card.title}"):
            st.markdown(card.body)
            st.caption(f"source: {card.source}")


def _timeline_panel(st) -> None:
    """The purity-control ramp as a timeline — the history is the difficulty curve (educational)."""
    st.markdown("##### The purity-control ramp — the history is the difficulty curve")
    for row in tc.timeline():
        st.markdown(f"**{row['year']} · {row['name']}** — conquers: {row['conquers']}")
    st.caption(pr.BLOOMERY_NOTE)


def _start_screen(st) -> None:
    """The startup: pick the era + ore (Slice 2), opt into educational mode, then start the heat."""
    st.subheader("Start a heat")

    method = st.selectbox(
        "Method (era)", pr.METHODS, index=pr.METHODS.index(pr.MODERN),
        format_func=lambda m: f"{m.year} · {m.name}",
        help="The steelmaking technology — it fixes the era's refining chemistry (which dephosphorization "
             "slag runs, whether the era has a reducing ladle / vacuum).",
    )
    st.caption(method.blurb)
    ore = st.selectbox(
        "Ore (feedstock)", pr.ORES, index=0, format_func=lambda o: f"{o.name}  (P {o.P:.3f} %, S {o.S:.3f} %)",
        help="The charge's tramp load — a phosphoric ore needs a basic process and a ladle to clean it.",
    )
    st.caption(ore.note)

    educational = st.checkbox(
        "Educational mode — a why-card on every decision, the validated targets named", value=False,
        help="An information overlay only: it explains more, it does not change the physics or difficulty.",
    )
    st.markdown(tc.intro_text(educational))
    if not method.is_modern:
        st.info("Historical era: the **method and the ore are the decision**. The blow endpoint is still "
                "yours; the rest of the chain runs this era's fixed chemistry. (The full per-stage gauntlet "
                "is the modern EAF + ladle era.)")
    if educational:
        _method_panel(st, method)
        _timeline_panel(st)

    if st.button("Start the heat ▶", type="primary"):
        st.session_state[_SESSION_KEY] = gs.new_game(method=method, ore=ore, educational=educational)
        st.rerun()


def _play_screen(st, state: gs.GameState) -> None:
    """The turn loop: choose the upcoming stage, run it, build the trail, judge the part at the end."""
    st.subheader(f"Making 4140 — {state.method.name} · {state.ore.name}")
    st.caption(f"{state.method.year} · {state.method.era}.  Conquers: {state.method.conquers}.")
    if state.educational:
        _method_panel(st, state.method)
    st.progress(state.stage / len(gs.STAGES), text=f"stage {state.stage} of {len(gs.STAGES)}")

    if not state.done:
        nxt = state.next_stage
        st.info(f"**Next — {nxt.name}.** {nxt.blurb}")
        overrides = _render_decision(st, state, nxt)
        if st.button(f"Run {nxt.name} ▶", type="primary"):
            chosen = dataclasses.replace(state, recipe=dataclasses.replace(state.recipe, **overrides))
            st.session_state[_SESSION_KEY] = gs.advance(chosen)
            st.rerun()
    else:
        _post_mortem_block(st, gs.final_readout(state))

    _trail_block(st, state.heat)
    if st.button("New heat ↺"):
        del st.session_state[_SESSION_KEY]
        st.rerun()


# --------------------------------------------------------------------------- #
# The crucible arc (Slice 3) — the other route, and its four win conditions
# --------------------------------------------------------------------------- #
def _forging_window(carbon: float) -> tuple:
    """The wootz forging window at this carbon — read from the sealed engine, never hardcoded."""
    from steel import wootz as wz
    try:
        return wz.forging_window(carbon)
    except Exception:                                    # below the eutectoid there is no window at all
        return (0.0, 0.0)


def _arc_decision(st, state, stage) -> dict:
    """Render the upcoming arc stage's knobs and return the recipe overrides."""
    r = state.recipe
    overrides: dict = {}
    if stage.name == "consolidate":
        overrides["forge_temp_C"] = st.slider(
            "Working heat for the hammer (°C)", 700.0, 1300.0, float(r.forge_temp_C), 25.0,
            help="Above the Fe–FeS eutectic, free sulfur melts at the grain boundaries and the bar tears.",
        )
    elif stage.name == "cement":
        overrides["cement_days"] = st.slider(
            "Days in the pack", 1.0, 21.0, float(r.cement_days), 1.0,
            help="Carbon soaks in from the surface. Too few days and the middle is still iron.",
        )
        overrides["cement_T"] = st.slider(
            "Pack temperature (°C)", 850.0, 1100.0, float(r.cement_T), 10.0,
            help="Hotter diffuses faster — and dissolves more carbon at the surface.",
        )
        overrides["bar_thickness"] = st.slider(
            "Bar thickness (mm)", 5.0, 30.0, float(r.bar_thickness * 1e3), 1.0,
            help="Carbon enters from both faces; a thick bar has a long way to the middle.",
        ) / 1e3
    elif stage.name == "crucible":
        current = r.crucible_carbon if r.crucible_carbon is not None else state.heat.composition.C
        overrides["crucible_carbon"] = st.slider(
            "Carbon to take the melt to (wt %)", 0.20, 2.00, float(current), 0.05,
            help="Charcoal added to the crucible. Wootz needs hypereutectoid carbon; an edge tool wants ~0.8.",
        )
    elif stage.name == "wootz-forge":
        carbon = state.heat.composition.C
        lo, hi = _forging_window(carbon)
        peak = r.forge_peak_C if r.forge_peak_C is not None else 0.5 * (lo + hi)
        overrides["forge_peak_C"] = st.slider(
            "Peak forging temperature (°C)", 600.0, 1100.0, float(peak), 5.0,
            help="The window sits 50–100 °C below the carbide solvus — and it MOVES with the carbon.",
        )
        overrides["forge_cycles"] = int(st.slider(
            "Forging cycles", 0.0, 15.0, float(r.forge_cycles), 1.0,
            help="Repeated cycling develops and sharpens the bands.",
        ))
        st.caption(f"At {carbon:.2f} %C the window is **{lo:.0f}–{hi:.0f} °C** (read live from the engine).")
    return overrides


def _arc_verdict_block(st, r: dict) -> None:
    """The finished product's verdict — judged by ITS win condition, not by another product's spec."""
    m1, m2 = st.columns(2)
    m1.metric("Product", r["name"])
    m2.metric("Verdict", "WON" if r["won"] else "SPOILED")
    (st.success if r["won"] else st.error)(r["headline"])
    st.caption("To win, this product needed: " + r["win_condition"])
    for note in r["notes"]:
        st.markdown(f"· {note}")
    for fail in r["failures"]:
        st.markdown(f"✗ {fail}")
    st.caption("Each product is judged by what it is FOR — wrought iron is not failed for being unable to "
               "harden, and wootz is not judged on hardness at all (`game.md` §6, Slice 3).")


def _arc_start_screen(st) -> None:
    """Pick the product, the ore and the fuel, then smelt the bloom."""
    st.subheader("Start a bloom")

    product = st.selectbox(
        "What are you trying to make?", gp.PRODUCTS, index=0, format_func=lambda p: p.name,
        help="The chain runs as far as this product needs, and is judged by THIS product's win condition.",
    )
    st.caption(product.blurb)
    st.info(f"**To win:** {product.win}")

    ore = st.selectbox(
        "Ore", gp.ARC_ORES, index=0,
        format_func=lambda o: f"{o.name}  (P {o.P:.3f} %, V {o.v_ppm:.0f} ppm)",
        help="Phosphorus decides whether the iron is brittle in the cold; the trace vanadium decides "
             "whether a pattern is possible at all.",
    )
    st.caption(ore.note)
    fuel = st.selectbox(
        "Fuel", gp.FUELS, index=0, format_func=lambda f: f"{f.name}  (S {f.sulfur_pct:.3f} %)",
        help="The fuel's sulfur goes into the bloom — and sulfur is what tears a bar apart under the hammer.",
    )
    st.caption(fuel.note)

    educational = st.checkbox(
        "Educational mode — what is computed, what is asserted, what is not modelled", value=False,
        help="An information overlay only: it explains more, it does not change the physics or difficulty.",
    )
    if educational:
        st.markdown(gp.bloom_note())
        st.caption("Not modelled here: the slag stringers that define real wrought iron; the carbon "
                   "variation ALONG a blister bar (the actual reason Huntsman went to the crucible); and "
                   "the pack's carbon potential, which the historical data pins rather than the engine "
                   "predicting it.")

    if st.button("Smelt the bloom ▶", type="primary"):
        st.session_state[_ARC_KEY] = ga.new_arc(ore=ore, fuel=fuel, product=product,
                                                educational=educational)
        st.rerun()


def _arc_play_screen(st, state) -> None:
    """The arc turn loop — run each stage, then judge by the chosen product's own win condition."""
    st.subheader(f"Making {state.target.name} — {state.ore.name} · {state.fuel.name}")
    st.caption(f"To win: {state.target.win}")
    st.progress(state.stage / state.target.stages, text=f"stage {state.stage} of {state.target.stages}")

    if not state.done:
        nxt = state.next_stage
        st.info(f"**Next — {nxt.name}.** {nxt.blurb}")
        overrides = _arc_decision(st, state, nxt)
        if st.button(f"Run {nxt.name} ▶", type="primary"):
            chosen = dataclasses.replace(state, recipe=dataclasses.replace(state.recipe, **overrides))
            st.session_state[_ARC_KEY] = ga.advance(chosen)
            st.rerun()
    else:
        _arc_verdict_block(st, ga.final_readout(state))

    _trail_block(st, state.heat)
    if st.button("New bloom ↺"):
        del st.session_state[_ARC_KEY]
        st.rerun()


def main() -> None:
    """Render whichever route the player picked. Streamlit-only; not unit-tested (ADR 0002 — the UI is reach)."""
    import streamlit as st

    st.set_page_config(page_title="Steel — make one heat", layout="centered")
    st.title("Make one heat — ore to part")
    st.caption(
        "A playable run of the validated production chain (Steel `game/` plan, Slice 3). Two routes: the "
        "**converter route** makes modern alloy steel (4140) across the methods of history, with the "
        "**purity-control ramp** as its difficulty curve; the **crucible arc** makes four *different "
        "products* — wrought iron, blister steel, crucible cast steel and wootz — each judged by what that "
        "product is FOR. Every number is produced by a model behind its own validation triad; the game only "
        "chooses and threads the `Heat`."
    )

    arc_state = st.session_state.get(_ARC_KEY)
    state = st.session_state.get(_SESSION_KEY)
    if arc_state is not None:
        _arc_play_screen(st, arc_state)
        return
    if state is not None:
        _play_screen(st, state)
        return

    route = st.radio("Which route?", (CONVERTER_ROUTE, CRUCIBLE_ROUTE), index=0,
                     format_func=lambda r: r)
    if route == CRUCIBLE_ROUTE:
        _arc_start_screen(st)
    else:
        _start_screen(st)


if __name__ == "__main__":
    main()
