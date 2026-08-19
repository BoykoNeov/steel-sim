---
name: p-dbtt-coverage-mechanism-built
description: "A2-B McLean GB-coverage mechanism BUILT 2026-07-10 — explains why grain.ITT_K_P must be a flagged bracket, earns NO tooth; the DURABLE catch = fracture-mode DOMAIN boundary"
metadata: 
  node_type: memory
  type: project
  originSessionId: 94b969c5-e8b7-4c29-8a62-0b0e16cca3dd
---

**A2-B (the deferred "B-escalation": model the P grain-boundary-coverage pathway so the bulk P→DBTT
slope becomes an output) BUILT ✓ 2026-07-10, ADR 0010, `steel/p_segregation_dbtt.py`.** User chose
"build as demo + bias map" once the gate showed no clean tooth was possible. Closes the A2 thread
([[impurity-consequence-built]] / [[next-directions-catalogue]] §A2). New module + demo + figure +
gallery/README rows + 19 tests; **`grain.ITT_K_P` byte-identical (500 °C/wt%), no engine touch.** Same
class as the B3 legs + [[temper-embrittlement-built]]: a mechanistic demonstration + bias map, **no tooth.**

**THE DURABLE ADVISOR CATCH — the fracture-mode DOMAIN boundary (and a self-test that codified my error).**
The teeth question turns entirely on one gate: is there an *independent in-domain holdout*? `grain.ITT_K_P`
rides the Pickering **transgranular-cleavage** DBTT law. But **every** measured coverage→DBTT relation is
the **intergranular** GB-segregation axis (a DBTT-vs-AES-GB-coverage fit measures intergranular
embrittlement). So none is in the engine's domain → **no in-domain holdout → no tooth.** Mid-session I
reasoned this correctly, then in the code mis-classified the IF steel as `transgranular`/in-domain **and
baked it into a self-test** — the exact [[tempered-martensite-embrittlement-built]] trap ("the demo's own
test codified the over-reach; a self-check only confirms the code does what the code does"). Advisor caught
it. **IF is ferritic in *matrix* but embrittles *intergranularly* (interstitial-free → no solute carbon
competes with P at the boundaries; the P-IF cold-work-embrittlement literature is explicit) AND is the
fitted steel** — so reclassifying it made the no-tooth result *stronger* (nothing is in-domain at all).
Verified the IF fracture mode by web search + mechanism, not the paywalled paper.

**RECONCILIATION with the repo's earlier McLean gate** (the load-bearing "does A2-B escape it?"): the
temper-embrittlement gate failed on the **kinetic nose** (segregation C-curve ~100× too fast,
underdetermined); A2-B fails on the **domain** (transgranular law vs intergranular data). Different legs of
the same isotherm — A2-B does NOT escape into teeth; it lands as Outcome-A-plus-mechanism.

**THE COMPUTED PAYOFF (compute-before-framing — confirmed, not killed).** Two independently non-universal
gaps: (1) **bulk P → GB coverage** = Langmuir-McLean isotherm, cited `ΔG_seg = −34469 + 22.9·T` J/mol
(reused from [[temper-embrittlement-built]]) — FLAGGED/underdetermined (T_seg-dependent; single-solute form
*under-predicts* absolute coverage → a **sensitivity leg only**, never a coverage benchmark); (2) **coverage
→ DBTT** = measured, linear, **per-steel** (IF 3.12 °C/at% → SA508-4N 13.31, a **4.3×** span; +**2×** by
PAGS). Composing them, the bulk slope spans **~5–116 °C/0.1 wt%** — order-of-magnitude consistent with and
*containing* the documented **40–78** bracket, engine flag (50) mid-range. **The point is NOT derivation of
the 40–78 band** (it rides the flagged McLean leg — advisor trimmed "reproduces the bracket's magnitude"):
it is that **two multiplicative non-universal factors make the bulk slope irreducibly steel-/path-dependent
→ a flagged bracket is the only honest form.** The mechanism explains the flag's *width*; pins nothing.
Same structural wall as the B3 residual gaps ([[slag-lp2-validation-built]] / [[slag-ls-validation-built]]):
the term co-varies with composition/microstructure/thermal-history in all clean data.

**Also durable:**
- **√d-slope-scaling = confirmation bias, rejected** (before any code): SA508's two-grain-size slopes
  (13.13 @34µm vs 6.69 @112µm, ratio 1.96) tempt a Hall-Petch √d reading (grain.py's own axis, predicts
  1.81) — but two points fit exponent −0.57 not −0.50, the authors' own mechanism is GB-area/volume (d⁻¹),
  and the ratio is hardness-confounded. Motivated reasoning; killed.
- **Sources & the anti-bot route:** IF 3.12/−118.87 = Chen & Song, MSEA 528 (2011) — already cited in
  grain.py. SA508-4N 13.31/−339.28, 13.13/−335.70, 6.69/−223.87 = Zhao & Song, *J. Mater. Res. Technol.*
  11 (2021) / 18 (2022), doi:10.1016/j.jmrt.2021.11.092 & .2022.03.122. **ScienceDirect/DOAJ/MDPI all 403
  WebFetch (anti-bot); the clean route was the DOAJ *API* (`doaj.org/api/v2/search/articles/doi:...`) +
  Crossref + Unpaywall — JSON, un-walled, gives author-written abstracts verbatim = genuine source-in-hand
  for the equations.** Semantic Scholar API is rate-limited (429).
