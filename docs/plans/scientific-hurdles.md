# Scientific hurdles — the inventory, the shape of each, and the plan to move it

> **Status: plan (2026-09-02).** The forward menu (`next-directions.md`) is consumed: every named
> direction is built, and the last four validation legs each closed on a *wall* rather than a tooth.
> This document does what the menu could not: it lists every scientific hurdle the repo carries, names
> the **shape** of each (`docs/METHOD.md` §4), records what was **computed** about it this pass, and
> assigns each a resolution path with a size and the gate it must clear. It also carries the
> **project-structure** plan that the science needs (§5). Like the menu, it is a catalogue with a
> recommended order, not a build authorization — each item still gets its short plan, its triad or
> structural discipline, and the validated-vs-calibrated split.
>
> **Built this pass (the method layer, ADR 0011):** `steel/posture.py` + `docs/posture.md` (the ledger of
> 39 non-validated constants, checked live) and `steel/identifiability.py` (+ demo, figure, gallery
> card) which computed three of the walls below and moved two verdicts. `docs/METHOD.md` states the
> discipline once.

---

## 1. The hurdle inventory

Every entry is one of four shapes. **I** = identifiability (the term co-varies with an assumption in
all clean data); **M** = model-structure misfit that reads as a data wall; **D** = domain mismatch (data
exist in the wrong regime / fracture mode); **S** = data starvation or rights. A fifth column marks
hurdles that are *missing physics* rather than a validation wall (**P**).

| # | hurdle | where it lives | shape | what is known (computed) | posture today |
|---|---|---|---|---|---|
| H1 | Healy L_P over-predicts ×2 at high lime; linear `+0.08·%CaO` does not saturate | `slag.phosphorus_partition`, ADR 0007/0008 | **M** | bias climbs monotonically B2 ×1.0 → B5 ×2.0 (Drain), reproduced on BaO slags ×1.56 (Suito–Inoue). **Probe this pass:** Suito–Inoue's own cited `k_P` (Eq. 3, with P₂O₅ self-term and MgO) is *worse* on Drain at high lime (×2.2–2.5) — linear-basicity correlations fail there **as a class** | benchmarked, bias-mapped; activity model graded, **fails** (ADR 0014) |
| H2 | Healy's `22350/T` temperature slope "cannot be isolated" | same | **M** (was thought **I**) | **VIF(1/T) = 1.0 on Drain** — not confounded. Would-be SE ±2 % at the repeatability floor, ±25 % at the cited model's residual; 12 more fixed-composition temperatures buy only ±14 %. The residual is H1's misfit. Pooling with Suito–Inoue *raises* VIFs (1/T 3.4, %CaO 10.7) | direction confirmed, magnitude blocked by H1 |
| H3 | Healy's monotonic `+2.5·log %Fe_t` cannot represent the ~20 % FetO optimum | same | **M** | Drain documents the maximum; Healy has no turning point by construction | named ceiling; Ban-ya's optimum is at 34–47 %, not ~20 % (ADR 0014) |
| H4 | Healy is blind to non-CaO bases (Na₂O under-predicted ×5 at matched CaO) | same, ADR 0008 | **M** | order-consistent with the paper's 1.2× CaO-equivalency; engine carries no soda/baryta field | signed edge, no behaviour |
| H5 | The C_S→L_S conversion's `−log a_O` term is order-of-magnitude only | `slag.sulfur_partition`, ADR 0009 | **I** | r(Λ, log a_O) = −0.76 on the 8 clean CO/CO₂ heats; **would-be SE ±320 %** (cannot be told from zero). **Fix computed: 4 matched-Λ heats with pO₂ moved ±1 and ±2 decades → ±23 %** | probed, not upgraded |
| H6 | C_S itself is unvalidated on FeO/MnO-bearing slags (Λ_FeO = Λ_MnO = 1.00 are *fitted* inputs) | `slag._OPTICAL_BASICITY`, ADR 0006 | **S** + **I** | the C_S leg excluded them by design; the MnO diagnostic over-predicts ~×5; H5 rides on this baseline and cannot apportion its error | fitted-input tier (ledgered) |
| H7 | The `metal_oxygen_for_feo` Raoultian anchor reads ~×2 low | `slag.metal_oxygen_for_feo`, ADR 0009 | **M** | located against gas-fixed a_O; a cited activity model (Ban-ya 1993) confirms the sign but overshoots to ×1.4–1.5 high, same scatter | **closed as a negative** (ADR 0013); default unchanged |
| H8 | Engine has no atmosphere term (water raises L_S ~×5) | `slag`, ADR 0009 | **P** (out of scope) | measured ladder CO/CO₂ 1.0 → mix 2.3 → H₂/H₂O 5.0; a real ladle is not under controlled H₂/H₂O | documented data property |
| H9 | Bainite kinetics are per-steel only; the cited `BC` cannot rank across compositions | `kinetics.BC`, `austemper`, ADR 0005 | **I** (relocated) | **carbon vs Σalloy is separable** (VIF 1.4) — the axis ADR 0005's λ turned; **Ni/Mo are not** (VIF 15 / 10: every Ni steel is Ni–Cr–Mo). Fix computed: a Ni-only + a Mo-only 0.5 %C steel with a bay at 700 °F → VIF 1.5 | per-steel anchored (vindicated) |
| H10 | No measured **continuous-cooling** validation of the bay (the atlas is isothermal) | `unified_kv`, §19/§20 | **S** | CCT atlases are largely copyrighted; nothing redistributable found | named gap |
| H11 | P→DBTT bulk slope is a flagged bracket (400–780 °C/wt%) | `grain.ITT_K_P`, ADR 0010 | **D** | every coverage→DBTT relation is intergranular; the engine's law is transgranular cleavage; the composed bulk slope spans 5–116 °C/0.1 wt% and *contains* the bracket | flagged (ledgered, swept in the game) |
| H12 | McLean bulk→coverage is underdetermined (T_seg-dependent; omits C co-segregation) | `p_segregation_dbtt`, `temper_embrittlement` | **I** | the same wall twice: the kinetic nose (TE gate) and the domain (ADR 0010) | sensitivity overlay only |
| H13 | Cementation pack carbon potential and `D` are not separable from finished-bar carbon | `carburize`, game Slice 3 | **I** | Mackenzie–Whiteman threshold rejected the saturated-pack boundary; the data pin the BC, so cannot grade `D` | no tooth (pre-registered) |
| H14 | Hardenability magnitude is one calibrated exponent; 4340's Ni potency under-predicted | `kinetics.HARDENABILITY_SCALE`, `ideal_diameter` | **M** | D_c ranking correct; 4340 under-predicted (Cr-Mo-calibrated scale) | calibrated (ledgered) |
| H15 | Tempering magnitude is two calibrated breakpoints; bainite / RA temper-inert | `properties` §3b/§16 | **M** | independent 4140 1 h response holds loosely; bainite's own temper response unbuilt | calibrated (ledgered) |
| H16 | Residual stress absolute magnitude rides on representative σ_Y, α; no TRIP | `residual`, §18 | **P** | teeth structural only (sign reversal, ∫σ = 0) | representative (ledgered) |
| H17 | Fracture gate reads a representative √area and K_Ic (one flaw per class, no extreme-value population) | `fracture`, B1 | **P** | the slag / sulfide-morphology → √area bridge is the named deferral | representative (ledgered) |
| H18 | Slag–metal **mass-transfer rate** absent: every F2 stage is an equilibrium endpoint | `refining`, `slag`, `ladle` | **P** | the "wall = transport kinetics" named at the front-end plan's birth; the game's τ-curves are labelled flavor | scope ceiling |
| H19 | Wrought iron's slag stringers not modelled; crucible homogenizes the cross-section only; bloom composition asserted | `game/products`, `arc` | **P** | stated in code and demo output | named ceilings |
| H20 | Full Charpy curve (shelf energies, the tempering-axis troughs as *energies*) | `properties.toughness_index` | **P** | direction-only index; TE/TME as flags, not J | named ceiling since 3b |

---

## 2. What this pass changed about the hurdles (the computed part)

1. **H2 was mis-shaped.** It is not an identifiability wall — the 33 Drain rows see the temperature term
   on its own. It is H1 wearing a temperature costume: the lime misfit inflates the residual, so the
   T-coefficient grades to ±25 % instead of the ±2 % the data could give. The lever is the lime term.
2. **H1 is a class property, not a Healy defect.** The one cited alternative structure available in the
   repo (Suito–Inoue's `k_P`, steeper 0.145/%CaO basicity slope, P₂O₅ self-term) does *worse* at high lime
   on Drain. So the next step is not "a better linear correlation" but a **cited saturating formulation**
   — a phosphate-capacity / optical-basicity form (e.g. the Sommerville–Young `C_PO₄³⁻`(Λ, T) family) —
   graded on the same two holdouts. That is a new *sourcing* item, not a refit.
3. **H5 has a price tag.** Four gas-controlled heats at one slag composition spanning two decades of pO₂
   pin the `−log a_O` slope to ±23 %. That experiment does not exist in the open literature we found;
   it is now a stated requirement rather than a lament.
4. **H9 was mis-located.** ADR 0005's "carbon/alloy confounded" is *not* what the atlas set fails on; it
   fails on apportioning Ni vs Mo. The right ask is single-alloy grades with a bay at 700 °F — and the
   Mₛ constraint ADR 0005 named bites exactly there.
5. **H11 and every calibrated / representative constant now has one home** (`docs/posture.md`) with a
   test that it stays inside its bracket and a helper that sweeps it wherever a verdict must read it.

---

## 3. The resolution plan, by shape

### 3.1 Identifiability walls (H5, H6, H9, H12, H13) — *state the design, source the data, never refit*

- **H5 — the `−log a_O` experiment.** Sourcing gate: gas–slag–metal equilibration at fixed slag and
  ≥2 decades of pO₂, low-C liquid iron, S dilute, tabulated. Candidates to check in order: the Mohassab
  corpus' *other* chapters / papers (same lab, same method, other compositions); the Utah flash-ironmaking
  follow-ups; classic gas-equilibration sulfur work (Fincham–Richardson 1954 is the C_S origin and
  gas-controlled — check whether any table holds slag fixed across pO₂). **Size: small if data exist**
  (the module is ADR 0009's, plus a subset); the identifiability module already says what "enough" is.
- **H6 — Λ_FeO / Λ_MnO.** A C_S holdout on FeO-bearing slags with gas-fixed pO₂ (the same source class as
  H5 — one dataset could serve both if it tabulates C_S and L_S). **Size: small–medium.** Until then
  the fitted-input tier in the ledger is the honest label.
- **H9 — the atlas design.** The single-alloy steels are the ask; the atlas has Ni-only (23xx/25xx) and
  Mo-only (40xx) grades but their bays sit above Mₛ at 700 °F or lack a separable bay. **Option:** read
  the 50 %-line at a *second* observation temperature where those grades are in-window and carry the
  temperature through the ΔT¹·Arrhenius shape (already validated per-steel ×1.3). That trades one
  confound (Ni/Mo) for a modelled T-dependence — say so. **Size: medium** (two more atlas reads at
  factor-2, plus the T-transfer leg). The payoff is bounded: even split, a five-coefficient refit on
  ~10 factor-2 reads stays a diagnosis.
- **H12 / H13 — leave as recorded negatives.** Both are "the data pin the boundary condition, so cannot
  grade the rate" walls; the design that splits them (in-situ coverage vs time at fixed bulk P; carbon
  profiles at *known* t, T, pack) is a laboratory programme, not a sourcing item. Keep the flags.

### 3.2 Model-structure misfits (H1–H4, H7, H14, H15) — *a cited alternative structure, graded on the same holdouts*

- **H1/H2/H3 together — the phosphate-capacity leg. GRADED 2027-01-01 (ADR 0014): Ban-ya's model fails, Healy
  stays; Young's optical-basicity form waits on its original report.** As planned: source a cited `C_PO₄` or `L_P` formulation with a
  saturating basicity dependence and an FeO optimum (optical-basicity phosphate-capacity correlations of
  the Sommerville / Young / Bergman family, or the IRSID-type basicity ratios). Grade on Drain + Suito–Inoue
  exactly as ADR 0007/0008 did, with the identifiability report attached. **Pre-register** the expectation
  (from this pass: the B5 bias should fall below ×1.3 if saturation is the mechanism; if it does not, the
  mechanism is not saturation). If it carries, `slag` gains a *second cited* partition behind an opt-in
  switch — no engine default changes without an ADR. **Size: medium.** Gates: primary source in hand;
  circularity (the formulation must not be fit to Drain); the temperature strawman.
- **H4 — soda/baryta.** Only if H1's replacement carries a Na₂O term natively; otherwise stays a signed edge.
- **H7 — the FeO activity anchor. DONE 2027-01-01 (ADR 0013): overshoots, default kept, H5's confound
  stays.** As planned: replace the Raoultian `a_FeO ≈ X_FeO` with a cited activity model for
  FeO in basic slags (a regular-solution or a tabulated `γ_FeO`(basicity)) and re-grade the ×2 against the
  gas-fixed a_O in the L_S module. **Size: small**, and it *also* cleans one of H5's three confounds.
- **H14 — Ni potency.** The D_c cross-check names it; a Ni-inclusive re-anchor of `HARDENABILITY_SCALE`
  would be a second calibrated knob. Prefer: add 4340 to the *reported* bias map (it is) and leave the
  scale — until a measured multi-steel Jominy set (SAE J1268 H-bands are already in `ideal_diameter`) is
  used as a holdout for a *cited* Ni-aware potency (Grossmann's own Ni factor is in `GROSSMANN_B`; the
  exponent is the calibrated part). **Size: small probe first.**
- **H15 — bainite temper response.** Deferred unless a cited bainite tempering curve appears; the RA cap
  in `design` is the honest scope edge.

### 3.3 Domain walls (H11) — *a separate law in the right domain*

- A **coverage-based intergranular DBTT** model next to `temper_embrittlement.py` (its natural domain),
  with the Chen & Song / Zhao & Song relations as *that* law's data, and its own triad. It never touches
  `grain.ITT_K_P`. **Size: medium.** Only worth building if a consumer needs an intergranular DBTT number
  (the TE flag today is a J-factor spec, not a temperature).

### 3.4 Missing physics (H8, H16–H20) — *directions, ranked by teeth available*

| item | teeth available? | size | recommendation |
|---|---|---|---|
| H17 inclusion population → √area bridge (`sulfide_morphology`/`slag` → `fracture`) | yes — Murakami's extreme-value statistics are cited and closed-form | small–medium | **first**: closes B1's named deferral with cited statistics |
| H16 TRIP in the residual solve | cited Greenwood–Johnson / Leblond forms exist; benchmark hard (heat-specific) | medium | second; structural teeth only |
| H18 slag–metal mass-transfer rate | cited film-theory / penetration models; endpoint = today's equilibrium (an analytical limit for free) | medium–large | the front-end's real physics frontier; the game's τ-curves become verified |
| H20 Charpy energies | no honest general law (heat-specific, non-monotone) | — | keep the direction-only index |
| H19 stringers / along-bar variation / bloom composition | archaeometallurgical data are RT-only and slag-confounded (assessed in A2) | — | keep as stated ceilings |
| H8 atmosphere term | no ladle runs under controlled H₂/H₂O | — | out of scope by construction |
| H10 measured CCT | rights-blocked | — | reopen only with a redistributable source |

### 3.5 Recommended order

1. ~~**H7**~~ — done 2027-01-01, a recorded negative (ADR 0013) →
2. ~~**H1/H2/H3 phosphate-capacity leg**~~ — graded 2027-01-01, a recorded negative (ADR 0014) →
3. **H17 inclusion-population bridge** (small–medium, cited statistics, closes B1) →
4. **H5 / H6 sourcing** (data-gated; the identifiability module defines "enough") →
5. **H9 second observation temperature** (medium, bounded payoff) →
6. **H18** as the next genuine physics phase, with its own plan.

Every item inherits the ADR 0011 rule: a leg that closes on a wall records the VIF / would-be SE and the
design that would split it.

---

## 4. Method hurdles (the process, not the physics)

- **UQ is still interval-by-sweep, not distributional.** The ledger + `sweep_bracket` give bracket-end
  verdicts; nothing propagates a distribution. The next step, *if* a consumer needs it, is a small
  Monte-Carlo over the ledger's bracketed entries through `sweep.evaluate` — but the honest observation is
  that most brackets are undocumented (`None`), so a distribution would be invented. **Do not build until
  the brackets are sourced.**
- **The registry is curated.** A constant added without a ledger entry is invisible (ADR 0011 names the
  linter follow-up: flag any module-level constant whose trailing comment says calibrated / flagged /
  representative and is not registered). **Size: small.**
- **Advisor catches are the best tests we have and they are unrecorded as tests.** The recurring ones —
  combined-knob laundering, a panel surfacing an excluded input, arithmetic-over-one-array dressed as
  conservation — could each be a structural test pattern. `METHOD.md` §6 is the checklist; turning three
  of its items into `game/` structural tests is a small, high-value slice.
- **The notebooks are execution-smoke-tested, not verdict-tested** (by design, per the notebook memory).
  The inverted-verdict landmine was found by reading every banked output. A cheap guard: a test that the
  notebook's banked verdict strings match the demo's `print_summary` for the sections that reuse
  `compute()` verbatim. **Size: small.**

---

## 5. Project-structure plan (what the science needs from the tree)

The repo is one 60-module flat package plus `game/` and `engines/`, with 12 k lines of plan/memory prose.
The science does not need a rewrite; it needs three things kept honest by the tree, and one deferred
re-layout done with shims when the flat package next hurts.

### 5.1 Done this pass
- `docs/METHOD.md` (the discipline, once), `docs/posture.md` (generated ledger), ADR 0011.
- `steel/posture.py`, `steel/identifiability.py` — the **method layer**: modules that read engines and
  validation data and fit nothing. They sit beside the `*_validation.py` modules, which are the same
  class (see 5.3).
- README layout block corrected (ADR range, plans, docs dirs); the two auto-named plans renamed to what
  they are (`phase-7-inverse-design.md`, `unified-kv-rebuild.md`).
- CI: a **viz-free fast-lane job** (`pip install -e .[test]` only) so a stray top-level `import matplotlib`
  in a compute module fails the build — the ADR 0002 "compute core stays headless" claim is now enforced,
  not asserted. (Verified locally: the fast lane is green with matplotlib uninstalled; the figure tests skip.)

### 5.2 Rules the tree should keep (cheap, now)
- **Every new number is registered** (posture) and **every new demo is catalogued** (gallery) — both have
  drift guards; the checklist in `METHOD.md` §6 points at them.
- **Validation modules never import each other's verdicts** — they import *data* (`HOLDOUT`) and engine
  functions. `identifiability` follows this (it reads `lv.HOLDOUT`, never `lv.summary()`).
- **Plots only draw** (ADR 0002). `plots.py` is 4.4 k lines and growing by one function per module; that
  is fine as long as no computation creeps in — the figure tests only assert "builds".

### 5.3 The deferred re-layout (do it with shims, when the flat package next hurts)
Proposed shape, chosen so every existing import keeps working through re-export shims for one release:

```
steel/
  engines/        fe_c, kinetics, pathint, cooling, jominy, properties, carburize, grain, austemper, martemper,
                  residual, unified_kv, ideal_diameter, calphad_backend, calphad_reference, design, sweep
  making/         reduction, heat_state, refining, slag, ladle, casting, solidification
  consequences/   fracture, hot_tear, gas_porosity, hydrogen_flaking, peritectic, temper_embrittlement,
                  tempered_martensite_embrittlement, sulfide_morphology, wootz, hot_work, p_segregation_dbtt
  validation/     slag_validation, slag_lp_validation, slag_lp2_validation, slag_ls_validation, cct_validation,
                  identifiability, posture
  demos/          demo_*.py            (gallery + README guards updated to the new path)
  ui/             app.py, app_making.py, app_consequences.py, plots.py, gallery.py
  steel.ipynb, making.ipynb            (unchanged paths — the kernel tests depend on them)
```
**Migration rule:** move a module, leave `steel/<old>.py` as `from .validation.<old> import *` with a
one-line deprecation docstring, run the full gate (the notebook kernel tests are the risk — they import
`steel.demo_*` by old name), regenerate gallery + ledger, remove shims one release later. **Trigger:** the
first session where a contributor cannot find a module by name, or when `steel/` passes ~80 files. Not
before — the flat layout costs nothing today and every move risks the two notebooks.

### 5.4 CI matrix (small, after the viz-free job proves stable)
Fast lane on Python 3.10 and 3.13 in addition to the 3.12 full gate (`requires-python >= 3.10` is
currently claimed and untested).
