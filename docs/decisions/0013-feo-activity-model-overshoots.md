# 0013 — A cited FeO activity model overshoots the oxygen anchor; the Raoultian default stays

Status: Accepted — 2027-01-01
Scope: `steel/slag.py` (`iron_oxide_activity`, new, opt-in), `steel/slag_ls_validation.py` (the grade).
Closes H7 of `docs/plans/scientific-hurdles.md`. No default result changes.

## Context

ADR 0009 located a signed edge: `metal_oxygen_for_feo` (`[%O] = 0.213·X_FeO`) reads ~×2 below the
gas-fixed oxygen on the 55 Mohassab heats, and blamed FeO's positive deviation in basic slags. That was an
explanation, not a test. H7 asked for a cited activity model, graded on the same heats.

**Source.** S. Ban-ya, *ISIJ Int.* 33 (1993) 2–11, read from the paper itself: interaction energies (Table 1,
including Al³⁺), the quadratic formalism (Eq. 3), the FeO reference-state conversion (Eq. 20) and the
metal-side equilibrium (Eqs. 14–16). It reads no Mohassab number.

**Transcription checks.** All six cross-terms printed in his Eq. 17 follow from the Table 1 values. Eq. 16 is
printed as `ΔG° = 128 100 − 57.99T`; that sign would put ~2.6 wt% O in iron under pure FeO. Reversed, it gives
0.210 wt% at 1600 °C, against the engine's separately sourced 0.213. We treat the printed sign as a typo.

**Bar, set before grading:** adopt only if the bias falls below ×1.3 *and* the scatter does not grow.

## Result

| anchor, against gas-fixed oxygen (55 heats) | bias | scatter |
|---|---|---|
| Raoultian `a_FeO ≈ X_FeO` (engine) | reads ×2.27 **low** | ×1.36 |
| Ban-ya activity, engine `k_Fe` | reads ×1.52 **high** | ×1.36 |
| Ban-ya activity, his own T-dependent Fe–O constant | reads ×1.39 **high** | ×1.35 |

On the eight clean CO/CO₂ heats the overshoot is larger (×2 high), where the Raoultian form was ×1.7 low.

- **The sign of ADR 0009's explanation holds.** γ_FeO > 1 in these slags. It is not a uniform factor: the
  model raises the anchor on the basic converter slag (×1.9) and *lowers* it on the acid Bessemer slag (×0.8).
- **The magnitude fails the bar.** The model is nearer on average, but it over-corrects.
- **The scatter is untouched**, so composition-dependent activity is not what spreads these heats.

## Decision

Keep `metal_oxygen_for_feo` as it is. Ship `iron_oxide_activity` as a cited, opt-in function with the grade
attached. Do not rescale it to the data: one factor fitted to these heats would be a calibrated constant
dressed as a cited one.

## Consequences

- `+` The edge is now bracketed from both sides by two parameter-free forms (×2.3 low, ×1.4–1.5 high).
- `−` H5's third confound (the oxygen standard-state offset) is **not** removed, as the plan had hoped.
- **What we cannot separate:** the model's extrapolation to these slags (10–26 % MgO and 5–23 % Al₂O₃ together,
  outside the slags his Fig. 3 tests), all slag iron being read as Fe²⁺, and error in the gas-side oxygen.
- **The design that would:** dissolved oxygen measured *directly* in the metal of MgO-saturated
  CaO–FeO–SiO₂ heats, with and without Al₂O₃. That splits the model error from the gas-side conversion.
  *(Half-met in ADR 0014: on 11 alumina-free Suito–Inoue heats this activity reads ×0.98, the Raoultian ×0.71.)*

## Alternatives considered

- **Adopt it because it is nearer on average** — rejected: it fails the bar set beforehand, is worse on the
  clean subset, and adds 17 constants to an order-of-magnitude link.
- **Average the two anchors** — rejected: a fit by another name.
