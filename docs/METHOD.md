# The method — how this repo decides what a number is allowed to mean

> The validation discipline of steel-sim in one page, extracted from the ADRs and sixty session notes
> so it can be read before a build instead of rediscovered during one. The ADRs (`docs/decisions/`)
> are the *decisions*; the memory notes (`docs/memory/`) are the *record*; this page is the *rule*.
> Where they disagree, the ADR wins and this page is stale — fix it.

## 1. The posture tiers (what a number may claim)

Every quantity an engine carries sits in exactly one tier, and the tier is written down where the
number lives. From strongest to weakest:

| tier | what it means | where the proof lives |
|---|---|---|
| **validated** | a cited law graded against an **independent holdout** it was never fit to, and it carried (ADR 0006's C_S: ~×1.4, ranking exact) | the `*_validation.py` module + its ADR |
| **cited (teeth)** | a published coefficient the engine reads unchanged, with at least one falsifiable leg in the triad (Pickering's grain term reproducing "10→1 µm lowers DBTT ~250 K"; the F1 crossover at 746 °C) | the `docs/memory/*-source.md` note |
| **benchmarked** | a cited law with a **measured bias map** rather than a pass (Healy L_P: ×1.0 at v≈2 → ×2 at high lime, ADR 0007/0008) | the validation module + ADR |
| **probed / order-of-magnitude** | graded, but the data cannot isolate the term (L_S conversion, ADR 0009) | the validation module + ADR |
| **calibrated** | cited *form*, magnitude set against **one** benchmark; carries that benchmark's reach and no more (`HARDENABILITY_SCALE`, the tempering breakpoints) | [`docs/posture.md`](posture.md) |
| **flagged** | a representative value inside a **documented bracket**; the digit is arbitrary within the band (`ITT_K_P`, 400–780 °C/wt%) | `docs/posture.md` + ADR 0010 |
| **representative** | a typical property or population value, never fitted here; the absolute output scales with it, the structural teeth do not (`σ_Y,20`, `K_Ic`, the quench `h` presets) | `docs/posture.md` |
| **demonstration / flavor** | sets where an illustration sits; nothing validated reads it (`BAINITE_KINETIC_SCALE`; the game's τ-trajectories) | `docs/posture.md`; game labels |
| **labelled spec** | a design line, not physics — where a computed *field* becomes a *defect* (`MIN_MARTENSITE_SPEC`) | `docs/posture.md` |

Two consequences the tiers enforce:

- **A tier is earned, never asserted.** Moving a number up a tier needs the leg that proves it (a holdout,
  a source in hand, a transcription guard); moving it down needs only honesty. "Validated" is *not* the
  default posture of a cited correlation — it is the posture of the two that have been graded and carried.
- **Only a labelled spec may gate a verdict.** A flagged / calibrated / representative number may be
  *reported* in a verdict's rationale but must never *decide* it. Where a verdict has to read one, sweep
  its band (`steel.posture.sweep_bracket`) and offer only the cases the sweep leaves invariant — the
  Slice-3 `ITT_K_P` discipline, and the reason the crucible arc's ores sit at 0.010 % and 0.400 % P with
  the 0.15–0.25 % band not offered at all.

## 2. The validation triad (what a new physics module must clear)

Every engine module earns its place with three legs, each written before the module is called done:

1. **Analytical limit** — a closed form the numerics must reproduce (Stefan's 2λ√(αt); erfc case depth;
   the lumped-capacitance cooler; ASTM `G↔d` exact).
2. **Conservation / invariant** — a quantity that must not move (∫σ = 0 to machine precision; solute mass
   through the Scheil profile; the grain-growth dissipative monotone; the round-trip identity of a `Heat`).
3. **Published benchmark with teeth** — a number the model can *fail* against: a **holdout** (fit 900 & 1200
   °C → predict 1000 & 1100), a **cross-source coherence** (Al ≫ Si > Mn from Ellingham reproducing the
   deoxidizer ranking), or an **independent measured dataset** (Nzotta, Drain, Suito–Inoue, Mohassab, the
   1951 atlas).

What does **not** count as leg 3, and is named as such wherever it appears: a *by-construction*
consistency (the Pickering sign-opposition; `yield ≤ UTS` in-window), a *wiring check* (a registry
recipe's own hardness recovered from the grid), a *window overlap* (four chosen inputs landing in a
historical range), and *arithmetic over one array* (a mass average equalling the mean). These may be
kept as smoke tests or demonstrations; they are never dressed as benchmarks.

Non-physics layers — the `Heat` spine, `sweep`, `design`, `game/` — clear **no triad by design**. Their
discipline is *structural*: round-trip identity, immutability, firewall, golden-run determinism,
label-correctness, and (for the game) **losability** with **combined-knob** cases.

## 3. The gates (what must be passed before a number is baked)

Named in the order they bit. Each is a question with a yes/no answer and a record of who asked it.

| gate | the question | the leg that first hit it |
|---|---|---|
| **circularity** | is the holdout data the correlation could **not** have seen (temporal, laboratory, parametric independence)? | C_S (Nzotta 1998 vs the 1986 fit), ADR 0006 |
| **primary-source-in-hand** | is every number transcribed from the *source's tables* (never a figure scrape, never a review's citation, never an AI-extracted table without an independent read)? | `di-crosscheck-source` (the dropped "Table A7"); every B3 leg |
| **transcription guard** | does a *chemically linked* column redundancy (P₂O₅/[P]/L_P; the three Log(Ls) columns; the oxide sum; the source's own fit) run in the suite and catch a fat-fingered digit? | ADR 0007 (and the S8 typo it caught in ADR 0009) |
| **provenance of the lever** | is the independent variable under test set **independently** of the model that reads it (gas-fixed a_O, never [Al]/[O]-back-derived)? | L_S, ADR 0009 |
| **temperature strawman** | does the "second system" hold T and metal fixed, or is it a `22350/T` extrapolation 300 K below the fit? | L_P #2, ADR 0008 |
| **domain** | is the holdout in the **same fracture mode / regime** as the engine's law (intergranular coverage data cannot grade a transgranular-cleavage term)? | P→DBTT, ADR 0010 |
| **pre-registration** | was the prediction grid computed and committed **before** the source was consulted? | cementation timescale, game Slice 3 |
| **compute-before-framing** | were the numbers run before the sentence was written (the ×0.65 that became "under-predicts"; the within-table soda "tooth" that was CaO-confounded)? | ADR 0008 / 0009 |
| **identifiability** | can the data see the term at all — VIF, would-be standard error at the observed residual, and the **experiment that would split** it — stated as numbers, not as "co-varies"? | `steel/identifiability.py`, ADR 0011 |
| **verify AI-extracted numbers** | any table an assistant read is cross-checked against an independent direct read before a number is baked | `di-crosscheck-source` |

A leg that fails a gate is **recorded as a negative**, with the gate that failed, in the module docstring
and its ADR — "no tooth" is a result, not an absence of one.

## 4. The walls (the recurring failure shapes, and the response to each)

Four shapes account for every "no tooth" in the repo. Naming the shape is what turns a dead end into a
plan item (`docs/plans/scientific-hurdles.md` carries the plan).

- **Identifiability** — the term under test co-varies with something the model must assume (a_O with
  FeO basicity; pack carbon potential with `D`; Ni with Mo across the atlas grades). *Response:* compute
  the VIF and the would-be SE, state the design that splits it, and put that design on the sourcing
  list. Do **not** refit — a refit over a confound manufactures coherence.
- **Model-structure misfit masquerading as a data wall** — Healy's T-term is *identifiable* on Drain
  (VIF 1.0) but graded only to ±25 % because the linear lime term's misfit inflates the residual.
  *Response:* the lever is the structure (a saturating basicity term from a **cited** source), not more
  temperatures; and the probe first — Suito–Inoue's cited `k_P` was tried on Drain and is *worse* at high
  lime (×2.2–2.5), so linear-basicity correlations fail there **as a class**.
- **Domain mismatch** — clean data exist, in the wrong fracture mode or regime. *Response:* a separate law
  in the right domain with its own triad, never a graft.
- **Data starvation / rights** — the measurement exists but is figure-only, paywalled, All-Rights-Reserved,
  or pre-dates the fit. *Response:* cite and transcribe with guards (ADR 0009's convention), or defer with
  the gate named.

## 5. The record (what gets written, where)

- **A module docstring** carries the cited-vs-calibrated split, the named ceilings, and the verdict —
  computed, in the docstring's own words, so a reader of the code sees the posture without the docs.
- **An ADR** for any decision that changes a *posture* (an upgrade, a refusal to refit, an engine
  unfreeze) — never for pure re-composition.
- **A memory note** (`docs/memory/<topic>.md`, one fact per file, one line in `MEMORY.md`) for what was
  learned, especially the *durable* catches: the mistakes that would recur.
- **The ledger** (`docs/posture.md`, generated) for every non-validated constant, with a drift guard.
- **The gallery** (`docs/index.html`, generated) for every demo, with a drift guard.
- **A banked figure** per module, drawn only from computed values (ADR 0002): the plot layer draws,
  it never computes.

## 6. The checklist (before a build is called done)

1. Which tier does each new number claim, and where is that written?
2. Which leg of the triad is the *teeth*, and could it have failed?
3. Which gates did the sourcing pass, and which did it fail (recorded as a negative)?
4. Was the prediction computed before the framing sentence was written?
5. Does any verdict read a non-spec constant? If so, where is the sweep?
6. Is every number in the demo read **live** from the engine (no hardcoded copies)?
7. Are the ledger and the gallery regenerated, and do their drift guards pass?
8. Are the named ceilings in the docstring, the demo output, and the README row?
9. If a wall was hit: is its shape named (§4), and is the design that would split it on the plan?
10. Engine byte-identical unless an ADR says otherwise?
