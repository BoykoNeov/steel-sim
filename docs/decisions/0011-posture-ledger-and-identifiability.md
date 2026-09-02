# 0011 — Non-validated constants are ledgered and swept; "the term co-varies" is computed, not narrated

Status: Accepted — 2026-09-02
Scope: two new method-layer modules — `steel/posture.py` (the registry of every calibrated / flagged /
representative / demonstration / fitted-input / labelled-spec constant, rendered to `docs/posture.md`,
with `sweep_bracket`) and `steel/identifiability.py` (variance-inflation, condition, would-be standard
error and design-fix diagnostics on the holdouts already in the repo) — plus `docs/METHOD.md`, the
one-page statement of the validation discipline. **No engine or frozen pipeline is touched**: both
modules *read* the engines and the sibling validation modules and wire into nothing. This ADR records
the two standing rules they make enforceable and the three findings the diagnostics produced.

## Context

By mid-2026 the repo had a mature validation discipline — the triad, the cited-vs-calibrated split,
holdout-graded correlations (ADR 0006–0009), a mechanistically-justified flag (ADR 0010), a refit
recorded as a diagnosis (ADR 0005) — and two structural gaps in how that discipline was *carried*:

1. **The honesty lived in prose.** Which numbers were calibrated, flagged, or representative was stated
   carefully in sixty module docstrings and as many memory notes, and nothing could check it: a
   re-centred constant, a bracket that quietly stopped containing its value, or a verdict that started
   reading a flagged coefficient would surface only if a reader remembered the note. The game's Slice 3
   found exactly that hazard — a cold-short win/lose verdict riding on `grain.ITT_K_P`, which ADR 0010
   leaves a *bracket* — and answered it with a hand-built sweep whose lesson ("a flagged number may be
   reported, never used as a threshold; sweep the bracket and let the sweep set the data") had no home
   outside a memory note.
2. **Three validation legs ended on the same sentence, and the sentence was a metaphor.** ADR 0007/0008
   (Healy's `22350/T`), ADR 0009 (the C_S→L_S `−log a_O` term) and the Slice-3 cementation gate each
   closed with *"the term under test co-varies with the thing you must assume in all clean data"*; ADR
   0005 closed on *"under-identified."* Those are statements about a design matrix. They have numbers —
   a variance-inflation factor, a would-be standard error, and the experiment that would split the
   confound — and until they were computed the repo could neither check whether the prose was right
   nor say what data would end the wall.

**Computed before framed** (the standing discipline), the diagnostics moved two of the three verdicts:

- **Healy's temperature term is not design-confounded on Drain 2018.** VIF(1/T) = 1.0 over the 33 rows
  (the thirty 1650 °C heats spread FetO 5–31 %, decorrelating it from the three-point T-series' FetO
  drift). At the paper's 3.7 % repeatability floor the holdout could pin the coefficient to ±2 %; at
  the cited model's residual (×1.5, dominated by the high-lime basicity bias) it grades it to ±25 %,
  and twelve more fixed-composition temperatures buy only ±14 %. **The wall on the T-term is inherited
  from the lime term** — a model-structure misfit, not a data confound. Pooling with Suito–Inoue's
  single-temperature rows *raises* the VIFs (1/T → 3.4, %CaO → 10.7): a second system moves T with
  composition. A probe of the one cited alternative with a saturating structure available in-repo
  (Suito–Inoue's Eq. (3) `k_P`, transcribed for ADR 0008's guard) on Drain came out **worse** at high lime
  (×2.2–2.5 vs Healy's ×2.0) — linear-basicity correlations over-predict there as a class.
- **The `−log a_O` term genuinely cannot be seen on the clean L_S heats.** r(Λ, log a_O) = −0.76 on the
  eight waterless CO/CO₂ heats (the gas sets FeO); the would-be coefficient carries SE ≈ 3.2 against a
  cited −1 (±320 %) — indistinguishable from zero. **Four matched-Λ heats with the gas pO₂ moved one and
  two decades either way would bring it to ±23 %.** ADR 0009's verdict stands, now with a number and
  the experiment attached.
- **The bainite refit is under-identified in a different place than ADR 0005 said.** Carbon versus
  total alloy *is* separable on the eight atlas steels (r ≈ −0.5; VIF(C) 1.4 reduced, 2.2 full) — which
  is why the one-knob λ could move and land. What the data cannot do is apportion the alloy effect
  among Ni, Cr and Mo (VIF(Ni) ≈ 15, VIF(Mo) ≈ 10: every Ni-bearing atlas steel is a Ni–Cr–Mo grade).
  Plain-carbon additions change nothing; **a Ni-only and a Mo-only steel with a bay at 700 °F** are what
  would split it — and the structural block ADR 0005 named (low-carbon grades above Mₛ at 700 °F)
  applies to those candidates.

## Decision

1. **Every non-validated constant is registered** in `steel/posture.py` with its tier, unit, *documented*
   bracket (or an honest `None` — the registry never invents a band), role, basis, and whether a verdict
   may read it (`threshold_ok`, True only for labelled specs). The fast lane resolves each entry against
   the live engine, checks the bracket, and byte-compares the rendered `docs/posture.md`. **Adding a
   calibrated / flagged / representative constant without a ledger entry is the same class of omission as
   adding a demo without a gallery card.**
2. **A verdict must not read a non-spec constant unswept.** `posture.sweep_bracket(fn, name)` is the
   reusable form of the Slice-3 discipline: evaluate the verdict at both ends of the documented bracket
   (or a *stated* factor when none is documented) and offer only cases the sweep leaves invariant.
3. **Every future "wall" carries an identifiability statement.** A leg that closes on "the term co-varies"
   must record the VIF / would-be SE of the term on its holdout and the design that would split it,
   using `steel/identifiability.py`'s generic diagnostics (`vif`, `condition_number`, `would_be_se`,
   `Design.with_rows`). "Co-varies" without a number is no longer an acceptable closing sentence.
4. **The discipline itself is written once**, in `docs/METHOD.md` — tiers, triad, gates, walls, record,
   checklist — and the ADRs remain authoritative where they disagree.

No parameter is fitted, no posture is upgraded: the identifiability diagnostics are properties of the
*data* computed from the cited models' own columns; they grade nothing and earn no coefficient.

## Consequences

- `+` The cited-vs-calibrated split is **checkable**: 39 constants across six tiers, 7 with documented
  brackets, all resolved live; a drift in any of them fails the fast lane.
- `+` The Slice-3 lesson has a home: the sweep is a helper with a test that reproduces the crucible arc's
  ore placement (0.010 % / 0.400 % P invariant; the 0.15–0.25 % band flips inside the bracket).
- `+` Two prose walls are **corrected** (Healy: misfit-limited, not confounded; bainite: Ni/Mo, not
  carbon) and one is **quantified** (L_S: ±320 %), each with a concrete data requirement now on the
  hurdles plan (`docs/plans/scientific-hurdles.md`).
- `+` **Zero blast radius.** Two new modules + demo + figure + gallery card + README rows + ledger +
  method page + 43 tests; every engine module byte-identical.
- `−` The registry is a **curated** list, not a static scan — a constant a future author forgets to
  register is invisible to it. The mitigation is the checklist in `METHOD.md` §6 and the review habit;
  a linter that flags unregistered `CALIBRATED`/`FLAGGED`-commented constants is a named follow-up.
- `−` The would-be standard errors are **least-squares** errors at the cited model's residual: they
  bracket what a refit *would* carry, they are not confidence intervals on the cited coefficients
  (nothing was refit), and where the residual is structural misfit (Healy) the "observed" end of the
  bracket overstates the noise. The floor/observed pair is reported precisely so that limit is visible.
- `−` The design-fix rows are **hypothetical**: they state what the next holdout must contain; they are
  not data and appear nowhere except in the diagnostic.

## Alternatives considered

- **Keep the posture in docstrings and memory notes only** — rejected: it is exactly the state that let a
  flagged coefficient reach a game verdict, and it cannot be tested.
- **Static-analysis the constants (scan for `calibrated`/`flagged` in comments)** — deferred as the named
  follow-up: a curated registry with live resolution catches the hazards that matter now (drift, bracket
  escape, verdict use) and the scan would only add coverage of the *unregistered*.
- **Refit Healy's lime term on Drain + Suito–Inoue** — rejected on the standing rule (a refit over a
  structural misfit manufactures a coefficient the data cannot support) and on the probe result: the one
  cited alternative structure in-repo is worse at high lime, so the honest next step is a *cited*
  saturating-basicity or phosphate-capacity formulation graded on the same holdouts, not a fit.
- **Report identifiability as prose in the existing ADRs** — rejected: the point is a reusable, tested
  computation the next leg can run in an afternoon, and the numbers changed two of the verdicts.
