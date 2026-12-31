# Visuals & performance — what was done, and the step-by-step plan for the rest

> **Status: pass 1 BUILT 2026-09-05; passes 2–9 below are the plan.** This file is written so a
> smaller model can execute each remaining step without re-deriving context: every step names the
> files, the exact commands to measure before/after, the invariants that must not move, and the
> "done" check. Work top to bottom; each step is independent unless it says otherwise. Keep the
> repo's rules: no physics changes without a triad (`docs/METHOD.md`), figures are never evidence
> of correctness (ADR 0002), compute stays matplotlib-free, temp files go under
> `M:\claud_projects\temp`, commit + push at the end of each step.

---

## 0. Ground truth — measured 2026-09-05 (before → after pass 1)

| Surface | Before | After | How measured |
|---|---|---|---|
| `residual.quench_residual_stress("4340", 0.0125)` (default 8000 steps) | 8.8 s | 0.76 s | `time.perf_counter()` around one call |
| Back-end app (`steel/app.py`) — cost of ONE slider move | 8.9 s | 0.5–0.6 s | Streamlit `AppTest` rerun (script below) |
| Making app (`steel/app_making.py`) — one slider move | 7.8 s | 0.5–0.9 s | same |
| Consequences app (`steel/app_consequences.py`) — one slider move | 6.3 s | 0.2 s | same |
| Fast lane `pytest -m "not slow"` (1273 tests, 8 workers) | 79 s | 22 s | `--durations=25` |
| Slowest single test (`test_martemper_near_zero_is_resolution_converged`) | 27 s | 3.8 s | same |
| Gallery page weight (45 banked PNGs) | 7.2 MB | 7.2 MB (unchanged — see §2) | `ls -l docs/figures` |

**The `AppTest` timing script** (recreate under `M:\claud_projects\temp\steel-sim-perf\apptest.py`;
it is the one tool that turns "the app feels slow" into a number):

```python
import sys, time, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, r"M:\claud_projects\steel-sim")
from streamlit.testing.v1 import AppTest
for a in ["steel/app.py", "steel/app_making.py", "steel/app_consequences.py", "game/app_game.py"]:
    at = AppTest.from_file(rf"M:\claud_projects\steel-sim\{a}", default_timeout=600)
    t0 = time.perf_counter(); at.run(); first = time.perf_counter() - t0
    t0 = time.perf_counter(); at.run(); rerun = time.perf_counter() - t0      # = one widget change
    print(f"{a:28s} first={first:6.2f}s  rerun={rerun:6.2f}s  exceptions={[e.value for e in at.exception]}")
```

Profile a rerun with `cProfile` around the third `at.run()` and sort by cumulative time — that is how
the `st.pyplot` re-render (6.6 s of the 8.9 s) and the un-cached `martemper_readout` slab march were found.

---

## 1. What pass 1 built (so the rest of the plan reads in context)

1. **`steel/residual.py` — exact membrane solve.** `_solve_membrane_strain` used an 80-iteration
   bisection per time step on 120-cell arrays (640 000 tiny numpy calls per solve). `Σ clip(M(ε−a), ±σ_Y)`
   is piecewise-linear and monotone in `ε`, so the root is now found exactly: sort the `2n` breakpoints
   `a ± σ_Y/M`, accumulate the slope, locate the zero crossing, solve the line, two Newton polish steps.
   Cell-by-cell identical to the bisection to ~1e-16 relative (checked on 2000 random systems and the
   full 4340 history: max |Δσ| = 1.6e-12 MPa). The temperature-only fields `E(T)/(1−ν)` and `σ_Y(T)`
   are now precomputed over the whole `(n_t, n_cells)` history before the march. No physics moved.
2. **All four Streamlit apps memoize.** Every compute helper and figure builder is wrapped in
   `st.cache_resource` inside `main()` (re-wrapping per rerun is free — Streamlit keys the store on the
   function). Builders return their figure through `_release` → `plots.release_figure` (drops pyplot's
   registry hold — the apps used to leak one figure per section per rerun). `plots.figure_png` renders
   a figure **once**, stashing the bytes on the cached figure, capped at Streamlit's 1460 px content
   width (it downsizes anything wider on every rerun); `main()` displays with `st.image(..., width="stretch")`.
   `streamlit>=1.49` is now the `[app]` pin (the `width=` keyword API). `game/tests/test_game_app_smoke.py`'s
   fake `st` gained `image` and `cache_resource`.
3. **Test lane.** `test_solidification.py` and `test_demo_solidification.py` are pinned to their own
   `xdist_group`s so their ~10 s module-scoped fixture builds once, not once per worker (ADR 0003 note).
4. **Gallery (`steel/gallery.py` → `docs/index.html`).** Lightbox (click a figure; ← → step, Esc closes,
   neighbours pre-fetched; ctrl/shift-click still opens the raw PNG), light/dark toggle (system default,
   pinned choice remembered in `localStorage`), a copy button on every run command, the chip strip scrolls
   without a visible scrollbar and the toggle stays pinned. Still stdlib-only, deterministic, drift-guarded.

---

## 2. Gallery thumbnails — page weight 7.2 MB → ~1.5 MB  *(medium; self-contained)*

**Why.** The page lazy-loads, so first paint is fine, but scrolling the whole page pulls all 45 full-size
PNGs (each 1.6–2.2 k px wide, 70–260 KB) into a 188 px-tall card. Measured on the banked set:

| Encoding | Total | Notes |
|---|---|---|
| current PNG (RGBA, matplotlib) | 7.20 MB | — |
| PNG re-saved RGB + `optimize=True` | 7.06 MB | **lossless gains nothing** — do not bother |
| PNG 256-colour palette, no dither | 2.67 MB | visually indistinguishable at card size; faint banding possible full-size on heat-maps |
| WebP lossless | 2.63 MB | zero quality loss; needs `<picture>` fallback thinking |
| WebP q=90 | 3.91 MB | worse than lossless here (line art) |

**Do not** quantize the banked full-size PNGs themselves (they are the artifacts the README and the
notebooks link to). Generate **thumbnails** for the cards and keep the full-size PNG behind the click.

**Steps.**
1. In `steel/gallery.py` add `THUMBS = _FIGURES / "thumbs"` and a function `write_thumbs()` that, for
   every `CATALOG` entry, opens `docs/figures/<figure>`, resizes to **720 px wide** (`Image.LANCZOS`),
   converts to RGB, quantizes to 256 colours **without dither**, and saves `docs/figures/thumbs/<figure>`
   with a `tEXt` chunk `source-sha256=<sha256 of the full-size PNG bytes>` (use `PIL.PngImagePlugin.PngInfo`).
   Skip the write when the existing thumb already carries the current hash (keeps the generator idempotent).
   Import PIL **lazily inside** `write_thumbs` and keep `render_html()` PIL-free (the module docstring promises
   stdlib-only rendering; only the thumbnail step needs PIL, which ships with the `[viz]` extra).
2. In `_card_html` point the `<img src>` at `figures/thumbs/<figure>` and keep `href` on the full-size
   file; add `width="720" height="<computed>"`? — no: heights vary per figure and the CSS fixes the box at
   188 px with `object-fit: contain`, so leave the attributes off.
3. `__main__`: call `write_thumbs()` then `write_index()`; print both counts.
4. `steel/tests/test_gallery.py`: add `test_every_thumbnail_is_current` — for each entry, `pytest.importorskip("PIL")`,
   open the thumb, read its `source-sha256` text chunk and compare with the hash of the full-size file;
   fail with the message *"run `python -m steel.gallery` after re-banking <figure>"*. Also assert width == 720.
5. `.gitignore` already allows `docs/**/*.png`; commit the thumbs. Update the README "Prefer a clickable page?"
   paragraph and the gallery footer sentence to mention that regenerating also refreshes thumbnails.
6. **Done check:** `python -m steel.gallery`, `pytest steel/tests/test_gallery.py -n0`, total of
   `docs/figures/thumbs` ≤ 2 MB, open the page and confirm the lightbox still shows the full-size file.

---

## 3. Figure-by-figure layout audit  *(large, mechanical; do the learning-path six first)*

**Why.** The figures are correct but several have layout defects a reader notices: in
`steel-four-curves.png` the *"nose 550 °C, 1.0 s"* annotation sits on top of the water cooling curve, the
legend covers the top of the C-curve, and the phase legend floats far below the right panel leaving a band
of white. None of this is physics; all of it is `steel/plots.py` layout.

**Procedure per figure** (one commit per figure or per small batch):
1. `python -m steel.demo_<name>` re-banks `docs/figures/<figure>.png` (and a copy under `outputs/`).
2. Open the PNG (the `Read` tool shows images) and list: overlapping text, clipped labels/titles, legends
   hiding data, dead whitespace, ticks colliding, unreadable font sizes at card scale.
3. Fix in the matching `*_figure` function in `steel/plots.py` only: `ax.annotate(... xytext=...)`,
   `ax.legend(loc=...)`, `fig.subplots_adjust`/`constrained_layout`, `fig.set_size_inches`. Never change
   which numbers are drawn.
4. Re-run the demo, look again, then `pytest steel/tests/test_demo_<name>.py -n0` (the figure tests
   assert axes counts and sometimes titles — keep them).
5. `python -m steel.gallery` if §2 is built (thumbnail hash), and `pytest steel/tests/test_gallery.py -n0`.

**Order.** The README's learning path first: `four_curves`, `jominy`, `sweep`, `tempered_jominy`,
`grain`, `grain_morphology`; then the 39 others in `CATALOG` order. Keep a checklist in this file
(add a `- [x] steel-four-curves.png — moved nose label, legend lower-left, tightened right panel` line per figure).

**Known specifics to start from.**
- `four_curves_figure` (`steel/plots.py`): move the nose annotation to the left of the nose (`xytext=(-70, -8)`)
  or below the C-curve; put the TTT legend at `loc="lower left"`; give the right panel `fig.legend`'s
  `bbox_to_anchor` a `y` closer to the axes (or use `ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12))`).
- Multi-panel front-end figures at 1768×1248 (e.g. `steel-hydrogen-flaking.png`, `steel-gas-porosity.png`)
  have small 7–8 pt captions: check readability at the 1460 px app width, not just full-size.

---

## 4. Remaining test-lane hot spots  *(small; ~5 s of wall time)*

From the post-pass-1 `--durations` tail:

| Test | Time | What it is |
|---|---|---|
| `test_demo_solidification.py` fixture | 8.5 s | `demo_solidification.compute()` |
| `test_app_making.py::test_solidification_overview_figure_builds_when_viz_present` | 8.4 s | the **same** `compute()` on another worker |
| `test_solidification.py::test_numerical_front_converges_to_analytic_stefan` | 5.9 s | a refinement study (three solves) |
| `test_residual.py::test_martemper_near_zero_is_resolution_converged` | 3.8 s | two solves at `n_t` 3000 / 12000 |

**Step.** Share the demo object across both modules with a **session-scoped fixture in
`steel/tests/conftest.py`** (create the file; `pythonpath` already covers imports):
`@pytest.fixture(scope="session") def solidification_demo(): from steel.demo_solidification import compute; return compute()`.
Make `test_demo_solidification.py`'s module fixture return it, and have the `test_app_making` test take it
and call `solidification_overview_figure(solidification_demo)`. Pin **both** modules to the *same*
`xdist_group("solidification")` so the session fixture is built on one worker (a session fixture is
per-worker under xdist). **Done check:** `pytest -m "not slow" --durations=10` shows the 8.4 s entry gone
and the lane ≤ ~18 s. Leave the refinement studies alone — they *are* the convergence teeth.

---

## 5. The thermal march (`martemper.slab_thermal_history`)  *(optional; touches the sealed engine only if re-sealed)*

After §1 the residual solve is 0.76 s, of which **0.45 s is the thermal history**: 8000 calls of
`engines.diffusion.Diffusion1D.step` at ~55 µs each, dominated by `scipy.linalg.solve_banded`
refactoring the **same** tridiagonal matrix every step (constant `α`, fixed `dt`, fixed BCs).

Two routes, in order of preference:
1. **Consumer-side, no engine change:** the residual/martemper teeth are resolution-robust
   (`test_teeth_are_resolution_robust`, `test_martemper_near_zero_is_resolution_converged`). Measure whether
   `n_t=4000` keeps every residual/martemper/fracture/heat-state test green and the banked figures
   unchanged to the eye; if yes, lower the defaults in `residual.quench_residual_stress` and
   `martemper.distortion_comparison` and note it in their docstrings. Expected: another ~2× on those calls.
2. **Engine-side (only with the contract):** `engines/diffusion/CONTRACT.md` is sealed v1.1 (ADR 0004
   shows the re-seal procedure). A step that caches the banded LU (`scipy.linalg.lu_factor` is dense; for
   banded use `scipy.linalg.solve_banded` once per *matrix*, or implement the Thomas algorithm in numpy
   with cached forward coefficients) would cut per-step cost ~3–5×. Only do this with the engine's own
   suite (`engines/diffusion/tests`) green, the contract text unchanged (the API and results are
   identical), and an ADR note "0012 — engine step caches its factorisation".

---

## 6. `st.line_chart` in the temper section  *(small)*

Four `st.line_chart` calls in `steel/app.py`'s quench-and-temper section cost ~0.55 s per rerun
(Altair spec generation), now the largest remaining rerun item. Either build one cached matplotlib figure
(a `temper_overview_figure(grade, t_hours)` builder in `app.py`, through `_release` + `figure_png` like
the others — four small subplots sharing the `temper_C` axis) or cache an Altair chart object with
`st.cache_resource` and pass it to `st.altair_chart`. Keep `temper_curve_data` (tested) as the data source.
**Done check:** app rerun ≤ 0.2 s in the `AppTest` script.

---

## 7. A headless smoke test for the apps  *(small; catches what pass 1 nearly missed)*

No test executes `main()` of the three `steel/app*.py` (ADR 0002 keeps UI out of the unit suite), so a
broken display call only shows up in `streamlit run`. Add `steel/tests/test_apps_smoke.py`:
`pytest.importorskip("streamlit")`, `@pytest.mark.slow`, `@pytest.mark.xdist_group("heavy")`, one test per
app that does `AppTest.from_file(...).run(timeout=600)` and asserts `not at.exception` and that at least one
image element rendered (`at.get("imgs")`). It belongs in the slow tail (each first run is 8–20 s of real
compute). Note in ADR 0002/0003 that this is a *renders-without-raising* smoke, not a correctness check
(exactly the game's `test_game_app_smoke.py` stance).

---

## 8. One banking helper for the 45 demos  *(mechanical; pairs with §9)*

Every demo carries the identical block

```python
for target in (DOCS_FIGURE, OUTPUT_FIGURE):
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=130)
```

Add `plots.bank_figure(fig, *targets, dpi=130)` doing exactly that (plus `plt.close(fig)` at the end so a
demo run leaves no open figure) and replace the block in all 45 demos (`steel/demo_*.py`, `game/figures.py`)
with `bank_figure(fig, DOCS_FIGURE, OUTPUT_FIGURE)`. No output changes; `git diff --stat` should be
−135/+45 lines. **Done check:** run every demo (`for m in steel/demo_*.py; do python -m steel.$(basename $m .py); done`),
`git status` shows only byte-identical or trivially re-banked PNGs.

---

## 9. A matplotlib house style  *(last; high churn, needs a visual review of all 45 figures)*

The figures use matplotlib defaults with per-figure font sizes. A single `plots.HOUSE_RC` dict applied via
`with plt.rc_context(HOUSE_RC)` inside `bank_figure` (§8) and the app builders would give consistent
fonts, thinner spines, a light grid and identical dpi everywhere. Because every figure is hand-laid-out,
this **must** be done after §3 and reviewed figure by figure — otherwise it re-introduces the overlaps §3
removed. Keep the phase/medium colour tables (`PHASE_COLORS`, `MEDIUM_COLORS`) untouched: they are the
legend vocabulary the notebooks and README describe.

---

## Checklist

- [x] §1 pass 1 (2026-09-05)
- [ ] §2 gallery thumbnails
- [x] §3 figure audit — learning-path six (2026-12-31)
- [x] §3 figure audit — the rest (2026-12-31; label rules held by `steel/tests/test_figure_style.py`)
- [ ] §4 shared solidification fixture
- [ ] §5.1 resolution defaults (measure first)
- [x] §6 temper section (2026-12-31: one strength chart with a measure picker, beside toughness)
- [x] §7 app smoke tests (2026-12-31: `steel/tests/test_apps_render.py`)
- [ ] §8 `bank_figure`
- [x] §9 house style (2026-12-31: `plots.house_style`, applied per builder rather than through
  `bank_figure`; `PHASE_COLORS` **did** change — the old set failed colour-blind separation)
