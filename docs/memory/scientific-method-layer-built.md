---
name: scientific-method-layer-built
description: "The method layer BUILT 2026-09-02 (ADR 0011): posture ledger of every non-validated constant + sweep_bracket helper, identifiability diagnostics that computed three walls and moved two verdicts, METHOD.md, and the scientific-hurdles plan"
metadata: 
  node_type: memory
  type: project
  originSessionId: eafa6cad-b71a-5141-95bd-e9b96efe16bb
---

**The method layer BUILT 2026-09-02 (ADR 0011)** — the user asked to "solve the scientific hurdles, improve
project structure and plan." Rather than a new physics phase, the pass built the layer the discipline lacked and
computed the walls the last four legs had only narrated. `steel/posture.py` + `docs/posture.md` (generated,
drift-guarded) + `steel/identifiability.py` + `demo_identifiability.py` + `plots.identifiability_figure` +
`docs/METHOD.md` + `docs/plans/scientific-hurdles.md` + 43 tests (fast lane 1273 → green; **also green with
matplotlib uninstalled**, now a CI job). No engine touched.

**DURABLE #1 — the honesty must be checkable, not just careful.** 39 calibrated / flagged / representative /
demonstration / fitted-input / labelled-spec constants were scattered in docstrings; the registry resolves each
against the live engine, checks its *documented* bracket (7 have one; the rest say `None` — **never invent a
bracket**), and records `threshold_ok` (True only for labelled specs). `sweep_bracket(fn, name)` is the Slice-3
`ITT_K_P` sweep as a helper; its test reproduces the crucible-arc ore placement (0.010/0.400 % P invariant, the
0.15–0.25 % band flips). Rule: a new non-validated constant without a ledger entry = a demo without a gallery card.

**DURABLE #2 — "the term co-varies" is a design-matrix statement; compute it.** VIF, condition number, would-be
SE (bracketed floor ↔ observed residual), and the *design fix* (rows appended to X). Computed on Drain / Mohassab /
the atlas: (1) **Healy's 22350/T is NOT confounded on Drain (VIF 1.0)** — ±2 % at the repeatability floor, ±25 %
at the cited residual because the *lime-term misfit* inflates it; 12 more temperatures buy only ±14 %; pooling
with Suito–Inoue *raises* VIFs. The wall was mis-shaped (model misfit, not identifiability). (2) **−log a_O:
r(Λ, log a_O) = −0.76, would-be SE ±320 %** — cannot be told from zero; **4 matched-Λ heats with pO₂ moved ±1, ±2
decades → ±23 %** (the experiment, priced). (3) **Bainite: carbon vs Σalloy IS separable (VIF 1.4); Ni/Mo are
not (VIF 15/10)** — ADR 0005 located the under-identification on the wrong axis; a Ni-only + Mo-only steel with a
bay at 700 °F is the ask. Rule (ADR 0011): every future wall carries the VIF/SE and the design that splits it.

**DURABLE #3 — probe the cited alternative before framing "a better structure".** Suito–Inoue's own k_P (already
transcribed for the ADR 0008 guard) graded on Drain is *worse* at high lime (×2.2–2.5 vs Healy ×2.0): linear-
basicity correlations fail there **as a class** → the next L_P step is a *cited saturating* (phosphate-capacity)
form on the same holdouts, pre-registered (B5 bias should fall below ×1.3 if saturation is the mechanism).

**Structure:** README layout block was stale (said ADRs 0001–0004, one plan); the two Claude-auto-named plans
(`steady-puzzling-axolotl`, `dazzling-mixing-honey`) renamed to `phase-7-inverse-design.md` /
`unified-kv-rebuild.md`; a viz-free fast-lane CI job enforces ADR 0002's "compute core stays headless". The
subpackage re-layout is **deferred with a shim rule and a trigger** (hurdles plan §5.3) — the notebooks are the
risk. Forward order (§3.5): H7 FeO-activity anchor → phosphate-capacity L_P leg → inclusion-population √area
bridge → H5/H6 sourcing → bainite second observation T → slag–metal mass transfer as the next physics phase.
[[next-directions-catalogue]]; [[slag-ls-validation-built]]; [[cross-composition-validation]]; [[game-slice3-built]]
