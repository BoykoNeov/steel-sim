# Next directions — the forward menu once the named backlog closed

> **Status: catalogue (2026-06-15).** The steel-making front half (F1–F4), the
> make→break→heat-treat triptych, the post-triptych consequence/foil modules, the
> back-half Phases 1–7, and the `steel-production.md` §11 menu are all **built**.
> Wootz banding (`fca1ed8`) closed the one named front-end *physics* gap. So
> "what's next" is no longer a deferral to pick up — it is a direction to choose.
> This file records the candidate directions (the ones the older plans already
> discuss, plus new ones) with an honest size + status per entry, so the choice is
> made against a written menu rather than re-derived each session. It is a
> **catalogue, not a build plan**: a chosen direction still gets its own short plan,
> its own validation triad, and the validated-vs-calibrated discipline.

---

## A. Already discussed in the older plans

### A1. The `game/` historical-methods spinoff — the big named direction
`steel-making.md` §8 + §15 spec a gamified layer where each historical/modern
steelmaking method is a **preset recipe over the F1–F4 engines** behind a firewall
(`game/` orchestrates, never reimplements physics). The method→engine map is
already written (§15.2): bloomery, blast furnace, finery/puddling, cementation,
crucible, wootz, acid Bessemer, Thomas, open hearth, BOF, EAF, ladle, continuous
casting — each a `Heat` recipe + the set of §6 flags it can fire + a per-field
**verified-vs-flavor** label. **Both §15.4 physics gaps are now closed** (P/S slag
partition; wootz V/Mo banding), so this is fully grounded — orchestration + UX, no
physics left to invent. **Size: large.** **Status: build plan written (2026-06-21)
→ `docs/plans/game.md`; Slices 0–3 BUILT ✓ (0/1 2026-06-21, 2 2026-06-22, 3 2026-08-19).** Slice 0 stood the
`game/` package up (the B2 capstone chain made playable behind the F2 blow-endpoint
knob, the immutable-`Heat` turn surface, educational why-cards, the structural tests;
the one engine touch was promoting `demo_capstone`'s casting re-base to the public
`casting.cast_billet_onto` seam). **Slice 1 = the gauntlet** (scope widened from the
plan's "deox knob" by the user): **every stage a decision** (a `Recipe` choices vector
+ `choices.py` option tables + `postmortem.py`, the sealed consequence engines judging
the finished part), with **losability** as the acceptance bar — seven losable knobs
(decarb, dephos, deoxidizer-choice, degas, desulf-via-cleanliness-spec, carbon-pickup,
quench), one test each; casting an honest no-loss pass-through (no pass/fail lever on
4140). **Slice 2 = the era tech tree** (BUILT 2026-06-22) made the §15.2 method map playable as the
converter-era purity ramp, judged as 4140 — and named its own ceiling: the methods that make a *different
product*. **Slice 3 = the crucible arc** (BUILT 2026-08-19) closed that ceiling as **one chain in carbon
order with four exit points and four win conditions** — bloomery wrought iron (wins by forging soundly and
staying tough, and does *not* harden), cementation blister steel (wins when carbon reaches the bar's centre),
crucible cast steel (wins by hardening — 697 HV from the same back end that read 137 on the iron it started
as), wootz (wins on the pattern alone). Its acceptance bar was **four judges, twelve losing levers, and no
product judged by another's spec**; its ore compositions were **set by sweeping the flagged `ITT_K_P`
bracket**, and its cementation tooth gate **ran and returned no tooth** (pack carbon potential and
diffusivity are not separable from the bulk carbon of finished bars — the third sighting of the B3 wall).
One engine touch, pure repack: `carburize.carburize_bar_onto`. **Slice 4+** (economy, scale, discrete
events) remains, as does the deferred verified-vs-flavor chip styling. The repo-split is deferred; the
in-repo `game/` home was authorized.

### A2. P → DBTT slope — **Outcome A BUILT ✓ 2026-06-22 · B-escalation BUILT ✓ 2026-07-10 (ADR 0010)**
`steel-making.md` §14.5 flagged it: the P→strength axis carries teeth (Thiele–Hošek,
+237 MPa/at%), but `grain.cottrell_petch_dbtt_C`'s P→ductile-brittle-transition
slope (`ITT_K_P`) was **representative, not pinned**. **The sourcing gate was run
(2026-06-22) and the slope CANNOT earn teeth** — the bulk-wt% slope is a
path-dependent *reduced form* of grain-boundary *coverage* physics (the clean
teeth-bearing form is GB at% → DBTT, Song 2011, via a McLean isotherm). **Outcome A
(chosen over the new-physics B-escalation):** keep `ITT_K_P` a *flagged* bulk
coefficient but make it **traceable** — anchored to a documented bracket ≈ 40–78 °C/
0.1 wt% (upper anchor 7–7.8 °C/0.01 % P, IDOT PRR-174). The **value does not move** —
it stays the representative **500 °C/wt%** (≈ 50 °C/0.1 wt%, inside the bracket); the
digit is arbitrary within a flagged band, so moving it would only drift the
illustrative DBTT magnitudes downstream. Bloomery PDF assessed (RT-only +
slag-confounded, unusable);
the **McLean GB-coverage model (B) remains deferred** as new physics with its own
triad. One constant + its test band + §14.5; no engine semantics change, no ADR.
**Size: small (as filed).** **Status: BUILT (Outcome A).**

**B-escalation (the McLean GB-coverage model) — BUILT ✓ 2026-07-10 (ADR 0010, `steel/p_segregation_dbtt.py`).**
The escalation was built as the plan promised ("model the coverage pathway so the bulk scatter becomes an
output") — and it **closes on the honest terms the physics supports: it explains the flag but earns no
tooth.** The sourcing gate cleared as *data exists* — measured coverage→DBTT relations across steels (IF
3.12 °C/at%; SA508-4N 6.69–13.31, cited from Chen & Song 2011 and Zhao & Song 2021/2022, verified via the
DOAJ API) — but what the data *shows* is per-steel/cross-**domain** non-transferability. The teeth question
turns on the advisor's domain catch: `grain.ITT_K_P` rides the Pickering **transgranular-cleavage** law,
but **every** coverage→DBTT relation is the **intergranular** GB-segregation axis (IF included — ferritic
matrix, but intergranular for lack of solute carbon, and additionally the fitted steel). So there is **no
in-domain holdout at all** → **no tooth** (the reconciliation with the repo's earlier McLean gate,
[[temper-embrittlement-built]]: that gate failed on the *kinetic nose*; this one on the *domain*). The
computed payoff (compute-before-framing): composing the two non-universal gaps — McLean bulk→coverage
(flagged, underdetermined, T_seg-dependent) × per-steel coverage→DBTT slope — makes the bulk slope span
~5–116 °C/0.1 wt%, order-of-magnitude consistent with the documented 40–78 bracket and *containing* it, so
**the mechanism explains why the flag must be a bracket** (two multiplicative non-universal factors),
without pinning it. `grain.ITT_K_P` stays flagged and **unchanged** (500 °C/wt%); coverage relations are
read, never applied — **no engine touch**. The √d-slope-scaling temptation was caught as confirmation bias
and rejected. New module + demo + figure + gallery/README rows + 19 tests; ADR 0010. **Same class as the
B3 legs and the temper-embrittlement gate — a mechanistic demonstration + bias map, no tooth.**
**Status: BUILT.**

### A3. Yield- / case-depth inversion — Phase 7 v2 → **IN PROGRESS (2026-06-15)**
Inverse design (`design.py`) shipped **hardness-only**; the §14 as-built record
names yield-target and case-depth inversions as separate future inversions (yield
is `nan` in the martensitic regime an inverse-hardness search returns, so it cannot
share a recipe). **This is the direction being built now** — an optimization/UX
layer over already-validated forward models, **no new physics**:
- **Yield inversion** lives in `design.py` (it fits the outer-enumerate ×
  inner-bisect shape), but in the **ferrite-pearlite slow-cool regime** where yield
  is defined: enumerate grade, bisect the austenitizing temperature (monotone:
  hotter → coarser grain → lower yield) over `grain.coupled_grain_properties`. A
  yield recipe is *grade + austenitize T/t under normalized cool* — **no quench
  medium, no temper, no Biot** (a separate recipe space from the hardness search).
- **Case-depth inversion** lives in `carburize.py` next to `analytic_case_depth`:
  a **closed-form** inverse of `x = 2·erfc⁻¹(r)·√(Dt)` (time-at-T, and T-at-t via
  Arrhenius inversion). The D(C) Tibbetts leg is not closed-form invertible (named
  ceiling); a hardness-based effective case depth would couple back into the quench
  model (named extension). **Size: small.**

### A4. The §11 four-option menu — fully consumed
Grain/Hall–Petch (Phase 5), residual-stress & distortion (§18), the KV/bainite-bay
deepening (§19), and inverse design (Phase 7) are all built. **Nothing left here.**

---

## B. New directions (not in the older plans)

### B1. Fracture-side coupling — the one genuine *new-physics* thread — **BUILT ✓ 2026-06-20**
`steel-making.md` §14.5 gestured at it: a P/S **inclusion as the stress
concentrator** that turns §18's sub-critical residual-stress field into an actual
quench crack. It coupled the two existing axes — impurity inclusions
(`slag`/`sulfide_morphology`) and the residual-stress profile (§18) — into a
**fracture-initiation criterion** (Murakami √area vs as-quenched K_Ic, a two-tier
`quench-crack-risk`→`quench-crack` gate). The advisor crux was a **phase-split
yield** (the uniform-raise was falsified by experiment); √area is a *representative*
input (the slag/sulfide-morphology bridge is a named deferral). **Size: medium.**
**Status: BUILT** — no tooth (sign-reversal + martemper consumed from residual).

### B2. Full-chain capstone — ore→billet→part in one narrated run — **BUILT ✓ 2026-06-21**
The apps and notebooks were split front (`making`) / back (heat-treat), and even within `app_making`
each stage was shown **independently** (every stage started from its own fresh origin —
`refining.from_hot_metal` preloads the alloys, `ladle.from_tap` is a separate lean origin,
`casting.cast_billet` emits fresh-trail heats — so nothing ever threaded **one** `Heat` end to end).
**Status: BUILT** (`demo_capstone.py` + `plots.capstone_figure` + 9 tests; gallery entry; no engine
touch, no ADR). One `Heat` is threaded the whole way — hot-metal charge → decarburize → dephosphorize →
deoxidize → degas → desulfurize → trim to grade → cast → quench — on a **single, un-rewritten provenance
trail**. Two heats take the identical chain and differ by a **single knob**, the F2 blow endpoint: the
reference (blown to the grade carbon) lands a **sound** part (on grade, through-hardened, the seeded tramp
P/S driven below spec end to end); the over-blown foil (0.25 %C) is wrong from the blow, caught
**off-grade** at the trim, and **soft-cores** at the quench — the longest propagation in the repo, one
mistake surfaced two stages apart. **Integration + pedagogy, no new physics** — the spine's posture
(structural teeth: continuous trail, ordered field-fill, cross-chain propagation; the reference clears
every sealed-engine spec). The lone front-end seam that takes a `Steel` (casting) is **re-based** onto the
`Heat` via `evolve` (Option A, demo-local; **promotion trigger** = a second surface needing the same glue
→ promote to a `Heat`-consuming casting seam). **Notebook section (slice 2) — BUILT ✓ 2026-06-21**
(`14a55b5`): a static banked `## §capstone` section in `making.ipynb`, placed as the make-arc finale
(between §F4b solidification and the "what goes wrong" pivot) and reusing `demo_capstone.compute` /
`print_summary` verbatim (the inverted-verdict landmine class). The surgical op added 2 cells and edited
2 markdown cells (the section-index table row + an epilogue scope note), leaving 57 of the 59 originals
byte-identical (content-hash proven); gallery `notebook="§capstone"` + both READMEs wired. The promotion
trigger was **not** tripped — the notebook calls `compute()`, so the casting re-base stays inside the
demo. **B2 is now fully closed.**

### B3. Front-end validation deepening — **BUILT ✓ 2026-06-20** (sulfide-capacity slice)
Replicate the §20 bainite cross-composition validation pattern (`cct_validation.py`)
for the front end — benchmark F2 dephosphorization/desulfurization (Healy L_P,
sulfide-capacity L_S) across more measured heats, turning "benchmarked physics" into
a holdout-validated claim. **Size: medium.** **Status: C_S slice BUILT** (`slag_validation.py`
+ `demo_slag_validation.py` + `plots.slag_validation_figure` + 15 tests; ADR 0006). Per the
advisor's "lead with C_S" steer, the Sosinsky–Sommerville sulfide-capacity correlation was
graded against an **independent measured dataset** — Nzotta–Sichen–Seetharaman, *ISIJ Int.* 38
(1998) 1170, Table 6 (Al₂O₃–CaO–MgO–SiO₂, measured after the 1986 fit, MnO/FeO-free so no
fitted Λ is in the loop; the open-access PDF is committed at `docs/sources/`). Verdict: the
model **carries** for basic slags (~×1.4, ×1.2 scatter, *exact* within-temperature ranking,
T-slope reproduced) — a *positive* out-of-sample result that upgraded `slag.py`'s C_S posture;
the **acidic** (Λ ≲ 0.6, ~×4 low) and **MnO** (~×5 high) edges are named, not tuned away. The
data-gate that deferred the scoping spike was cleared by getting the **primary source in hand**
(open-access tabular data, not figure-scraped).

**Healy L_P leg — BUILT ✓ 2026-07-06 (ADR 0007, `steel/slag_lp_validation.py`).** The second leg
cleared the same way: the primary source in hand — Drain et al., *ISIJ Int.* **58** (2018) 1965,
Table 4 (open-access CC BY-NC-ND; 33 measured equilibrium heats, L_P defined exactly as Healy's
`(%P)/[%P]` mass ratio, measured 48 years after the 1970 fit → airtight temporal independence, and no
optical basicity in Healy's formula → even cleaner parametric independence than the C_S leg). The
verdict is deliberately **weaker** than C_S's: Healy comes out **benchmarked with a measured,
basicity-dependent bias map**, *not* upgraded to "validated" — near-exact in its fit domain (B2,
`v≈2`: ×1.02) but over-predicting **~×2 at high lime** (B5, `v≈5`; `%CaO ≥ 55` ≈ ×2.3), because the
linear `+0.08·%CaO` term doesn't saturate where the real L_P does. The temperature direction is
reproduced (magnitude confounded); the ~20 % FetO maximum is a named structural ceiling. Two
transcription guards (per-row `(%P₂O₅)/[%P]/L_P` consistency; the R-series reproducibility
cross-checked against the paper's prose "190 ± 7"). No refit, no engine touch.

**Second slag system (L_P leg #2) — BUILT ✓ 2026-07-10 (ADR 0008, `steel/slag_lp2_validation.py`).**
Closes ADR 0007's stated weakness (one BOS family, one temperature). The trap was found and avoided by
**computing before framing**: the open-access "different systems" with tabulated L_P are hot-metal
dephos sets (Zhou 2017, Im 1996) at 1573 K against **carbon-saturated** iron — where Healy over-predicts
×200–500, ~entirely the `22350/T` term extrapolated 300 K below the fit, a *temperature* test not a
slag-system one → **rejected**. The clean holdout holds T + metal fixed: Suito & Inoue, *Trans. ISIJ*
**24** (1984) 47 (open-access CC BY-NC-ND; printed tables transcribed from the rendered PDF, the
Nzotta/Im pattern) — 23 heats of **liquid low-C iron** vs Na₂O/BaO-fluxed CaO–MgO–FeO_x–SiO₂ slags at
**1550 °C** (in Drain's window; `[%O]` 0.09–0.19 % ⇒ not C-saturated). Verdict = **carries + a signed
edge**: on the **BaO** slags (minor 4 % flux) Healy over-predicts **≈ ×1.56** with the high-lime rows
highest — *independently reproducing Drain from another lab/decade/system* (the generalization result);
on the **Na₂O** (7–13 %) slags it **under**-predicts, the CaO-isolated matched-CaO gap ≈ **+0.69 log
(≈ ×5)** because Healy's basicity term is `%CaO` **alone** and blind to soda — the *signed opposite* of
leg #1's high-lime over-prediction, corroborated (same-paper) by Suito–Inoue's own 1.2× CaO-equivalency.
Two guards (Eq.(3) `k_P` multi-column cross-check; oxide-sum). A **scientific** bias-map extension — the
engine carries no soda/baryta flux, so no behaviour changes. No refit, no engine touch.

**Sulfur metal-partition (C_S→L_S conversion) — BUILT ✓ 2026-07-10 (ADR 0009, `steel/slag_ls_validation.py`).**
Closes the last-named residual gap: C_S was *validated* and L_P *benchmarked*, but the sulfur
**metal**-partition `L_S` that `desulfurize` actually computes — and the `−log a_O` term the conversion
introduces (the module's headline desulfurization physics) — was never graded. **The a_O-provenance gate
is the whole game**: `L_S` is clean only if a_O is set *independently* (gas pO₂), not back-derived from a
deox equilibrium ([Al]/[O]) — which rules out most ladle L_S data and points almost uniquely at
controlled-atmosphere gas–slag–metal work. Holdout = Mohassab 2013 (Utah PhD, Ch. 4; peer-reviewed
*I&EC Res.* 51 (2012) 3639 / *Steel Res. Int.* 86 (2015) 753): MgO-sat CaO–FeO–Al₂O₃–SiO₂ vs liquid
low-C iron under H₂/H₂O·CO/CO₂ gases, 1550–1650 °C. **All Rights Reserved → data transcribed + cited,
PDF not committed** (a deliberate call: the committed-PDF convention was OA convenience, not method — the
discipline is primary-source-in-hand + guards). Verdict = **PROBE, order-of-magnitude, NOT upgraded**:
on the clean waterless CO/CO₂ subset (dilute S ⇒ f_S≈1) the `Λ→C_S→L_S` chain under-predicts a factor of
several (direction robust across the a_O method), but the magnitude is unresolvable — the C_S baseline is
itself unvalidated on these 10–53 % FeO slags (fitted Λ_FeO), the `−log a_O` slope is inseparable from
FeO basicity (gas sets FeO), and a_O carries a standard-state offset. Two signed edges survive: a
measured **atmosphere ladder** (water raises L_S ~×5 via f_S²⁻ — engine atmosphere-blind, so H₂/H₂O heats
are disqualified for grading) and a **~×2-low FeO oxygen anchor**. Two guards (Log(Ls) three-column
self-consistency — which *caught & excluded* a source-inconsistent row S8; oxide-sum). No refit, no
engine touch. **THE META-POINT (the intellectual core): the `−log a_O` slope is non-isolable for the same
reason the L_P T-slope is — the term under test co-varies with composition in *all* clean equilibrium
data. Both B3 residual gaps hit the same structural wall.** **B3 is now fully closed** — C_S validated,
L_P benchmarked (×2 systems), L_S probed; the two residual gaps are resolved as *one shared structural
finding*, not open work.

---

## D. The forward menu after the menu — `scientific-hurdles.md` (2026-09-02)

Every direction above is built, and the last four validation legs each closed on a **wall** rather than a
tooth. The forward menu is therefore no longer a list of features but a list of *hurdles*, and it lives in
its own plan: **[`docs/plans/scientific-hurdles.md`](scientific-hurdles.md)** — twenty hurdles inventoried
by shape (identifiability / model-structure misfit / domain / data starvation / missing physics), what was
**computed** about each, and a resolution path with size and gate. The method layer that pass built —
`steel/posture.py` (the ledger of non-validated constants, `docs/posture.md`) and
`steel/identifiability.py` (the co-variation wall computed on the repo's own holdouts) — is recorded in
**ADR 0011**, and the discipline itself is stated once in **[`docs/METHOD.md`](../METHOD.md)**. Two of the
prose walls moved when computed (Healy's T-term is misfit-limited, not confounded; the bainite refit is
under-identified among Ni/Cr/Mo, not on carbon); the recommended order is in that plan's §3.5.

---

## E. Visuals & performance — `visuals-performance.md` (2026-09-05)

Not a physics direction: the **surfaces** got a pass. The residual-stress solver's inner
bisection became an exact breakpoint solve (~11× on every residual/heat-state/fracture call),
the three Streamlit apps memoize every compute and figure and re-display rendered bytes
(slider moves ~9 s → ~0.5 s), the fast lane dropped ~80 s → ~22 s, and the gallery page gained
a lightbox, a theme toggle and copy buttons. What remains — a figure-by-figure layout audit,
thumbnails for the gallery, the solidification/thermal-march hot spots, a matplotlib house
style — is written up as a step-by-step plan a smaller model can execute:
[`visuals-performance.md`](visuals-performance.md).
