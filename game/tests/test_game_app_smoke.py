"""UI smoke test (``game.md`` §4) — the Streamlit decision paths render without raising, on a fake ``st``.

ADR 0002 keeps the UI out of unit tests (it is reach), and the firewall test only *reads* ``app_game.py`` —
so the Slice-1 rewrite (per-stage ``_render_decision``, ``st.radio`` over ``Option`` dataclasses, the
two-knob heat-treat stage, the post-mortem panel) was covered by **nothing**: a syntax or attribute error
would pass the whole suite, and the player's first action is ``streamlit run game/app_game.py``. The screen
helpers take ``st`` as a parameter (injectable), so a minimal fake ``st`` drives every render path here
without importing streamlit — a smoke test (it renders, no exception), never a correctness check.
"""
import dataclasses

from game import app_game as app
from game import state as gs


class _Box:
    """A no-op context manager — stands in for ``st.expander(...)``."""
    def __enter__(self): return self
    def __exit__(self, *a): return False


class _Col:
    def metric(self, *a, **k): pass


class FakeSt:
    """A minimal streamlit stand-in: widgets return canned values, everything else is a no-op."""

    def __init__(self, *, slider=None, radio_index=None, checkbox=False, button=False):
        self._slider = slider
        self._radio_index = radio_index
        self._checkbox = checkbox
        self._button = button
        self.session_state: dict = {}

    def slider(self, label, lo, hi, value, step=None, help=None):
        return self._slider if self._slider is not None else value

    def radio(self, prompt, options, index=0, format_func=None):
        i = self._radio_index if self._radio_index is not None else index
        if format_func is not None:
            format_func(options[i])                      # exercise the label formatter too
        return options[i]

    def selectbox(self, label, options, index=0, format_func=None, help=None):
        opt = options[index]
        if format_func is not None:
            format_func(opt)                             # exercise the label formatter too
        return opt

    def checkbox(self, *a, **k): return self._checkbox
    def button(self, *a, **k): return self._button
    def columns(self, n): return [_Col() for _ in range(n)]
    def expander(self, *a, **k): return _Box()
    def progress(self, *a, **k): pass
    def pyplot(self, *a, **k): pass
    def image(self, *a, **k): pass
    def cache_resource(self, **k): return lambda fn: fn        # the app memoizes its figure builder

    def __getattr__(self, name):                         # markdown/caption/success/warning/info/title/rerun/...
        def _noop(*a, **k): return None
        return _noop


def test_render_decision_walks_every_stage_with_education_on():
    # Walk the whole gauntlet through the UI render path (educational on → exercises every why-card,
    # the carbon slider + figure, each named radio, and the cast empty branch). Each returns overrides.
    state = gs.new_game(educational=True)
    for stage in gs.STAGES:
        overrides = app._render_decision(FakeSt(), state, stage)
        assert isinstance(overrides, dict)
        knobs = {k for k in overrides}
        assert knobs <= {f.name for f in dataclasses.fields(gs.Recipe)}
        state = gs.advance(dataclasses.replace(state, recipe=dataclasses.replace(state.recipe, **overrides)))
    assert state.done


def test_post_mortem_block_renders_sound_and_spoiled():
    sound = gs.final_readout(gs.play_to_end(recipe=gs.REFERENCE))
    app._post_mortem_block(FakeSt(), sound)              # no consequences branch
    spoiled = gs.final_readout(gs.play_to_end(
        recipe=dataclasses.replace(gs.REFERENCE, deoxidizer="Mn", desulfurize=False)))
    assert spoiled["consequences"]                       # the rough heat really did plant defects
    app._post_mortem_block(FakeSt(), spoiled)            # the consequences-list branch


def test_play_screen_renders_mid_game_and_finished():
    app._play_screen(FakeSt(), gs.new_game(educational=True))        # not done → renders a decision
    app._play_screen(FakeSt(), gs.play_to_end(recipe=gs.REFERENCE))  # done → renders the post-mortem


def test_start_screen_starts_a_heat_on_the_button():
    app._start_screen(FakeSt())                          # button not pressed → nothing stored
    pressed = FakeSt(button=True)
    app._start_screen(pressed)
    assert app._SESSION_KEY in pressed.session_state and not pressed.session_state[app._SESSION_KEY].done


def test_start_screen_renders_the_educational_era_panels():
    # Educational on → the Slice-2 method why-cards + the purity-ramp timeline render (the tier-3 overlay).
    app._start_screen(FakeSt(checkbox=True))


# --------------------------------------------------------------------------- #
# Slice 3 — the crucible-arc screens
# --------------------------------------------------------------------------- #
def test_arc_decision_walks_every_stage_of_the_longest_product():
    # Wootz runs all four arc stages, so this walks every arc render branch (including the carbon-dependent
    # forging-window caption). Each returns overrides that are real ArcRecipe fields.
    from game import arc as ga
    from game import products as gp

    state = ga.new_arc(ore=gp.WOOTZ_ORE, product=gp.WOOTZ, educational=True)
    for stage in ga.ARC_STAGES:
        overrides = app._arc_decision(FakeSt(), state, stage)
        assert isinstance(overrides, dict)
        assert set(overrides) <= {f.name for f in dataclasses.fields(ga.ArcRecipe)}
        state = ga.advance(dataclasses.replace(
            state, recipe=dataclasses.replace(state.recipe, **overrides)))
    assert state.done


def test_arc_verdict_block_renders_won_and_spoiled():
    from game import arc as ga
    from game import products as gp

    won = ga.final_readout(ga.play_arc(product=gp.WROUGHT_IRON))
    assert won["won"]
    app._arc_verdict_block(FakeSt(), won)                # the notes branch

    spoiled = ga.final_readout(ga.play_arc(ore=gp.BOG_ORE, product=gp.WROUGHT_IRON))
    assert not spoiled["won"] and spoiled["failures"]
    app._arc_verdict_block(FakeSt(), spoiled)            # the failures branch


def test_arc_play_screen_renders_mid_run_and_finished():
    from game import arc as ga
    from game import products as gp

    app._arc_play_screen(FakeSt(), ga.new_arc(product=gp.CRUCIBLE_STEEL))
    app._arc_play_screen(FakeSt(), ga.play_arc(product=gp.CRUCIBLE_STEEL))


def test_arc_start_screen_smelts_a_bloom_on_the_button():
    app._arc_start_screen(FakeSt(checkbox=True))         # educational panels render, button not pressed
    pressed = FakeSt(button=True)
    app._arc_start_screen(pressed)
    assert app._ARC_KEY in pressed.session_state
    assert not pressed.session_state[app._ARC_KEY].done


def test_arc_plays_every_product_through_a_copied_option():
    """Streamlit's selectbox returns a *copy* of the option, so identity checks (``product is WOOTZ``) fail live.

    Picking wootz crashed the real app with a KeyError while every test here passed: the fake ``st`` hands back
    the module's own object. Play each product exactly as the browser delivers it.
    """
    import copy

    from game import arc as ga
    from game import products as gp

    for product in gp.PRODUCTS:
        chosen = copy.deepcopy(product)
        assert chosen is not product
        ga.final_readout(ga.play_arc(product=chosen, ore=copy.deepcopy(gp.WOOTZ_ORE)))
