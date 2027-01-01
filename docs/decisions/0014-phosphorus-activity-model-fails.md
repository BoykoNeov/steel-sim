# 0014 — A cited activity model for phosphorus fails its bar; Healy stays

Status: Accepted — 2027-01-01
Scope: `steel/slag_lp_activity.py` (new, the grade), `steel/slag.py` (Ban-ya's Fe³⁺ and P⁵⁺ energies added to
the cited table; `iron_oxide_activity` unchanged in value). Answers H1–H3 of `docs/plans/scientific-hurdles.md`.
No engine result changes.

## Context

Healy's L_P climbs from ×1.0 to ×2.0 high with basicity and has no FeO optimum (ADR 0007). The plan asked for a
cited formulation that saturates, graded on the same heats, and pre-registered that the B5 bias should fall
below ×1.3 if saturation is the mechanism.

**Source.** S. Ban-ya, *ISIJ Int.* 33 (1993) 2–11, read from the paper: Table 1 energies, Eqs. 16 and 37.
Drain (2018) is 25 years later and clean. Suito–Inoue (1984) is **secondary**: Ban-ya's figures compare against
data from that group.

**Transcription checks.** All ten cross-terms of his Eq. 38 follow from Table 1. His Eq. 40 prints
ΔG° = +6 280 + 17.9T, but Eqs. 37 and 16 combine to −6 270 + 17.9T, and his own Fig. 12 agrees with the
combination. We treat Eq. 40's sign as a typo (×2.2 in K; the verdict is the same either way).

**Bar, set before grading:** B5 bias below ×1.3, *and* scatter and series-to-series spread no worse than Healy's.
For H3: an FeO optimum between 12 and 28 % FetO.

## Result (Drain, 33 heats)

| | bias | scatter | B2 → B5 | slope per unit basicity | slope per decade FetO |
|---|---|---|---|---|---|
| Healy | ×1.48 | ×1.54 | ×1.02 → ×1.98 | +0.085 ± 0.019 | −0.44 ± 0.12 |
| Ban-ya, all iron Fe²⁺ | ×0.53 | ×1.66 | ×0.52 → ×0.46 | +0.031 ± 0.012 | **+1.19 ± 0.07** |
| Ban-ya, 30 % Fe³⁺ | ×0.19 | ×1.58 | ×0.18 → ×0.17 | +0.038 ± 0.011 | +1.07 ± 0.07 |

Slopes are of the log₁₀ residual, with basicity, FeO and temperature fitted together. Drain's six Fe²⁺
analyses put 22–39 % of the iron as Fe³⁺ (read as elemental Fe²⁺), so the third row is the realistic one.

- **Fails** on B5 (×0.46) and on scatter; passes only on spread. H3 fails too: the optimum exists, but at
  34–47 % FetO.
- **The lime drift mostly goes.** This is a reading made *after* the failure: the pre-registered test did not
  pass, but the part of Healy's error it was meant to explain shrinks by about two thirds.
- **The absolute offset is a weak objection on its own.** Eq. 37's stated σ is a factor ~2.4, wider than the bar.
  The FeO tilt is not covered by it: a constant cannot create a slope.

**Where the fault is.** Suito–Inoue measured the metal's oxygen. On the 11 BaO heats inside the model's range its
oxygen reads ×0.98 with scatter ×1.14. With the *measured* oxygen fed in, the L_P residual still climbs +2.0 per
decade of X_FeO (+2.6 without). So the phosphate activity term is at fault, not the FeO activity.

## Decision

Healy stays, with its bias map. The Ban-ya L_P lives in a validation module, not in `slag.py`: a failed model
should not be one import away from a caller. No constant is rescaled.

## Consequences

- `+` **H7 gets the test ADR 0013 asked for, in part.** Against directly measured oxygen in alumina-free,
  MgO-saturated slag, Ban-ya's FeO activity reads ×0.98 and the Raoultian form ×0.71 on the same constant. The
  ×1.4–1.5 overshoot on the Mohassab heats therefore points at their alumina, their unrecorded Fe³⁺, or the
  gas-side oxygen. The default does not change on this: 11 heats at one temperature, from a secondary source.
- `−` H1 and H3 stay open. H2 stays blocked by the misfit.
- `−` H4 stays a signed edge: the source gives no Ba²⁺ energy, and no Na–Ca or Na–Mg energy.
- **Not separable here:** Drain's low-FeO, high-lime slags may hold undissolved lime, silicate or MgO, which
  would make the liquid richer in FeO than the bulk analysis. That has the right sign for the tilt. The same tilt
  in Suito–Inoue's slags argues against it being the whole cause.
- **The design that would split it:** fully liquid heats at fixed basicity, 5–40 % FetO, with [%O], Fe²⁺/Fe³⁺
  and the phase state all reported.

## Alternatives considered

- **Young's optical-basicity phosphate capacity (1991)** — has both a Λ² term and a negative FeO term. Not graded:
  only a secondary quotation was found, with a garbled P₂O₅ term and no definition of the capacity. Read as the
  gas-based capacity it lands ~14 decades off, so its definition differs. It is the next candidate *if* the
  original report is obtained; guessing the definition from Drain's heats would be a fit.
- **The Assis equation quoted by Drain** — also linear in lime, and Drain already shows the agreement. It
  descends from Suito's model, so it cannot be graded on Suito–Inoue.
- **Rescale Ban-ya's constant to Drain** — rejected: a calibrated constant dressed as a cited one, and it leaves
  the FeO tilt.
