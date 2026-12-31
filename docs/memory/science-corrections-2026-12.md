---
name: science-corrections-2026-12
description: "2026-12-31 code + science review — six corrections (Li/KV bainite ΔT² + grain factors, competing-pool impingement, Roberts lattice slopes, non-uniform face D, solidus front, dropped P/S) with before → after; read this before quoting a number from §13/§17–§20 plans or older memory notes"
metadata:
  node_type: memory
  type: project
---

A line-by-line review against sources. **The dated plans and older memory notes were left as written; where they
quote one of the "before" numbers, this note supersedes them.**

1. **Li/KV rate forms** (`kinetics` §6–7). Li (1998), as reproduced in Collins et al., *Metals* 13 (2023) 1168
   eqs 6/9/12: ferrite `2^(0.41G)·ΔT³`, pearlite `2^(0.32G)·ΔT³`, bainite `2^(0.29G)·ΔT²`. The code had ΔT¹ for
   bainite and 0.41 for all three. *Independent corroboration:* the 4340 bainite nose moves 458 → **426 °C** (atlas ~430).
   Atlas-anchored scales 6.8e3 / 165 (×41) → **63 / 2.5 (×26)**; 1080 t₅₀ holdouts ×1.06/×0.96 → ×0.92/×1.12;
   `PEARLITE_SCALE` 0.50 → 0.78. The BC wall stands (still wrong-signed). §20 table: ρ BC 0.10 → 0.26, PC 0.81 →
   0.83, FC 0.48; spread ×4.6/×6.7/×3.1 → ×4.7/×8.3/×3.7; Bs+grain-only ρ 0.26 → 0.55, so "alloy-driven" is now a
   *lean*, not a clean attribution.
2. **Competing pool** (`unified_kv.transform_competing`). `ΔU·γ_current` counted impingement twice (g(U) already has
   it): a lone reaction stalled at 1 − 1/e. Now competing hazards `−ln[(1−U′)/(1−U)]`, midpoint stepping. Furnace-cooled
   1080: 64 % pearlite + 30 % bainite → **99 % pearlite**; 1080 max bainite 0.34 → 0.09; 4340 max 0.63 → 0.97.
3. **Martensite lattice** (`residual`). The c-axis slope was in nm-per-% on an Å base (×10 too small; a ×5). Roberts:
   a = 2.867 − 0.013C, c = 2.867 + 0.116C, a_γ = 3.555 + 0.044C Å. ε_tr(0.79 %C) 0.86 % → **1.46 %**, now within
   ~0.3 % ΔV/V of the handbook 4.64 − 0.53C. 1080 no longer reads as near-stress-free on a water quench; the
   phase-split 4340 hero 1045 → **1415 MPa**, √area_c 224 → 122 µm (clean survives / dirty cracks unchanged).
4. **Engine face diffusivity** on non-uniform grids (ADR 0012) — no consumer moved.
5. **Solidus front** (`solidification._isotherm_position`): the two no-crossing limits were swapped.
6. **Centerline heat** dropped P and S (read as a perfectly clean heat); liquidus ignored them. Also: a slow cool from
   below 375 °C no longer counts as temper-embrittlement exposure.

**Durable lessons.** A "verified" comment is not a check — pin the *equation* with a second source and an independent
observable (nose temperature, c/a = 1 + 0.045C, handbook ΔV/V). Test the **isolated limit** of any competing model.
When a contract claims two properties, test them *together*.
