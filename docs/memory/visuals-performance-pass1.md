---
name: visuals-performance-pass1
description: "2026-09-05 visuals/performance pass — residual solver exact breakpoint solve (11×), Streamlit apps memoized + render-once (slider ~9 s → ~0.5 s), fast lane 79 s → 22 s, gallery lightbox/theme/copy; plan for the rest in docs/plans/visuals-performance.md"
metadata: 
  node_type: memory
  type: project
  originSessionId: 1589d40a-e99e-4d2b-b920-51c86f17c4f4
  modified: 2026-09-05T15:18:28.218Z
---

**Pass 1 BUILT 2026-09-05** (the session named "steel"): `docs/plans/visuals-performance.md` records the
before/after numbers and holds the 9-step plan for the rest (thumbnails, figure layout audit, shared
solidification fixture, thermal-march defaults, temper section, app smoke tests, `bank_figure`, house style).

What changed and the durable lessons:
- `residual._solve_membrane_strain`: the 80-iteration bisection per step was the *entire* cost of the
  8000-step march. `Σ clip(M(ε−a), ±σ_Y)` is piecewise-linear + monotone → exact breakpoint solve, identical to
  1e-16. **Lesson: a Python loop over tiny numpy arrays is the hotspot shape here; look for an exact solve
  before Numba.**
- Streamlit apps re-run `main()` on every widget move; nothing was cached and `st.pyplot` re-rendered every
  figure at 200 dpi twice per rerun. Fix = `st.cache_resource` on computes + builders, `plots.release_figure`
  (drop pyplot's registry hold), `plots.figure_png` (render once, cap at 1460 px — Streamlit downsizes wider
  images on every rerun). **Lesson: measure with `streamlit.testing.v1.AppTest` + cProfile; the game's fake-`st`
  smoke test must model every `st.*` the app calls (it caught `cache_resource`/`image`).**
- xdist: a module-scoped fixture is rebuilt on every worker that draws a test from the module → pin such modules
  with `xdist_group` (ADR 0003 note added).
- Gallery: lossless PNG re-encode saves nothing (matplotlib already optimizes); palette-256 no-dither = −63 %,
  WebP lossless = −64 % — go via *thumbnails*, never quantize the banked artifacts.
- Port 8765 on this machine is the user's chip-sim docs server — never kill by port/name; use PowerShell
  `Start-Process -PassThru` for a PID you own.

**How to apply:** when asked "what's next" on visuals/perf, open the plan's checklist; run the `AppTest`
timing script from the plan before and after any app change. [[next-directions-catalogue]] [[gallery-page]]
