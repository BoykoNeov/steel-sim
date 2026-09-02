# The posture ledger — every non-validated constant, in one table

> **Generated** from `steel/posture.py` (`python -m steel.posture`); the fast-lane test
> `test_posture.py` fails when this file is stale, when a registered value differs from the live
> engine value, or when a value leaves its documented bracket. Do not edit by hand.

Every engine module says in prose which of its numbers are cited (teeth), which are calibrated,
flagged, representative, or a labelled spec. This page is that prose made checkable: the
**complement of the validated surface** — everything a reader should treat as a lever, a default,
or a band rather than a measured fact. Cited constants with teeth and standard handbook properties
are deliberately absent (their provenance lives in the `docs/memory/*-source` notes and the ADRs).

**The two rules the ledger enforces** (`docs/METHOD.md` §3): a constant that is not a labelled spec
may be *reported* but never *decide a verdict* (`may gate a verdict?` = no) — where a verdict must
read one, sweep its band with `posture.sweep_bracket` and offer only choices the sweep leaves
invariant (the Slice-3 `ITT_K_P` discipline); and a documented bracket is the only bracket — an
entry with none says so rather than inventing one, and is swept by a stated factor.

## Tiers

| tier | meaning |
|---|---|
| **calibrated** | a knob whose *form* is cited but whose magnitude was set against one benchmark; carries that benchmark's reach and no more |
| **flagged** | a representative value inside a documented bracket; the digit is arbitrary within the band, so it may be reported but never decide a verdict (sweep the bracket) |
| **representative** | a typical property or population value, never fitted to a measurement in this repo; the absolute output scales with it, the structural teeth do not |
| **demonstration** | sets where a standalone illustration sits; nothing in the validated pipeline reads it |
| **fitted-input** | an input coefficient the *source* optimized from the same class of data the correlation predicts — a weak-independence tier, excluded from the clean holdouts |
| **labelled-spec** | a design requirement, not physics: the line where a computed *field* becomes a *defect*; editable per application, and the one tier a verdict may read |

## The ledger

### calibrated (8)

| constant | value | unit | documented bracket | may gate a verdict? | role | basis |
|---|---|---|---|---|---|---|
| `kinetics.HARDENABILITY_SCALE` | 1.13 | exponent | — | no | exponent on the Grossmann potency ratio → the alloy C-curve time shift M (Phase 2b) | set so 4140's Jominy traverse lands in its published band; 1045 ≈ identity falls out. The Grossmann ratio alone gives ≈6×, this nudges it up (kinetics.py §2b). |
| `kinetics.FERRITE_KINETIC_SCALE` | 8 | – | — | no | KV→project time-base for the proeutectoid-ferrite reaction (Phase 6a) | the largest value keeping a 0.2 %C core inside its published ~30–40 HRC band; larger over-softens low-C cores, smaller leaves 1045 too deep (kinetics.py §5). |
| `kinetics.PEARLITE_KINETIC_SCALE` | 0.5 | – | — | no | KV→project time-base for the pearlite reaction (standalone default) | 1080 pearlite nose ≈ the frozen ~1 s four-curves nose; unified_kv derives the exact value at import so the two never drift (kinetics.py §7). |
| `properties.HJ_CONSTANT` | 20 | – | — | no | the Hollomon–Jaffe constant C (T in K, t in h) of the tempering master curve (Phase 3b) | a cited literature value ≈20 for low-alloy steel (Hollomon & Jaffe 1945), defaulted not fitted; mildly carbon-dependent in the source, left as a per-call override. |
| `properties.P_TEMPER_ONSET` | 8500 | HJ parameter | — | no | where fractional softening begins on the master curve (≈150 °C / 1 h) | the two breakpoints reproduce the well-known 1 h tempering response of ~0.4 %C martensite (ASM/Grange charts) — asserted only with loose sanity bands (properties.py §3b). |
| `properties.P_OVERTEMPERED` | 19500 | HJ parameter | — | no | the spheroidite floor of the master curve (≈700 °C / 1 h) | as P_TEMPER_ONSET. |
| `grain.YIELD_K_PEARLITE` | 2 | MPa per % pearlite | 1.5 – 2.5 | no | the pearlite term in the Pickering yield law (Pickering's own equation is ferrite-matrix-controlled) | rule of mixtures: eutectoid pearlite lower-yield 400–450 MPa vs ferrite matrix 200–250 MPa ⇒ (150–250)/100 MPa per %; NOT tuned to the 5c figure (grain.py §3). |
| `grain.FERRITE_PAGS_RATIO` | 0.5 | – | — | no | ferrite grain size / prior-austenite grain size at one normalized cooling rate (Phase 5c) | ~0.5 is a representative air-cool value; it folds the cooling-rate effect at one rate (the 3c single-quench move). Changes absolute grain sizes, never the co-benefit direction (grain.py §4). |

### flagged (2)

| constant | value | unit | documented bracket | may gate a verdict? | role | basis |
|---|---|---|---|---|---|---|
| `grain.ITT_K_P` | 500 | °C per wt% P | 400 – 780 | no | phosphorus' bulk contribution to the Cottrell–Petch DBTT (cold-short) | A2 Outcome A: documented engineering bracket 40–78 °C per 0.1 wt% P (IDOT PRR-174 upper anchor); ADR 0010 shows the bulk slope is a product of two non-universal factors, so a bracket is the only honest form. Value deliberately unchanged at 500 (arbitrary within the band). |
| `grain.DEFAULT_N_FREE_PCT` | 0.005 | wt% | — | no | default free nitrogen in the Pickering yield/DBTT pair (√N raises both) | a default, not a measurement: ~50 ppm semi-killed; a clean Al-killed steel ~0.002. Override per call. |

### representative (17)

| constant | value | unit | documented bracket | may gate a verdict? | role | basis |
|---|---|---|---|---|---|---|
| `cooling.H_FURNACE` | 8 | W/(m²·K) | — | no | convective heat-transfer coefficient of the 'furnace' cooling preset | an illustrative severity-ladder value; real baths vary with agitation (cooling.py). |
| `cooling.H_AIR` | 25 | W/(m²·K) | — | no | still-air preset (also the Jominy bar's lateral loss) | as H_FURNACE. |
| `cooling.H_OIL` | 400 | W/(m²·K) | — | no | unagitated oil-bath preset | as H_FURNACE. |
| `cooling.H_WATER` | 1500 | W/(m²·K) | — | no | agitated water-quench preset | as H_FURNACE. |
| `jominy.H_QUENCH_WATER` | 15000 | W/(m²·K) | — | no | the end-quench water-jet severity — the one free thermal knob of the Jominy model (Phase 2a) | disciplined by the lumped-limit test and the standard distance↔cooling-rate equivalence; the value Phase 2c calibrates the hardness benchmark around (jominy.py). |
| `properties.TOUGH_HV_TOUGH` | 200 | HV | — | no | the soft end of the relative toughness index (index → 1) | a direction, not a Charpy energy: real toughness is heat-specific and non-monotone (the embrittlement troughs are the named ceiling); use for the trade-off only (properties.py §3b). |
| `properties.TOUGH_HV_BRITTLE` | 600 | HV | — | no | the hard end of the relative toughness index (index → 0) | as TOUGH_HV_TOUGH. |
| `residual.SIGMA_Y_REF_20C` | 4e+08 | Pa | — | no | room-temperature yield base of the elastic–perfectly-plastic quench-stress solve (§18) | the absolute stress magnitude scales with it (a named scope edge); the teeth are structural — transform ON/OFF sign reversal, ∫σ = 0, martemper < direct quench (residual.py). |
| `residual.SIGMA_Y_MARTENSITE_20C` | 1.5e+09 | Pa | 1.2e+09 – 1.8e+09 | no | as-quenched martensite yield for the optional phase-split path (B1 fracture coupling) | ≈3.3·HV with HV 600–800 ⇒ 1.2–1.8 GPa; 1.5 GPa is the representative figure (residual.py). |
| `residual.ALPHA_THERMAL` | 1.5e-05 | 1/K | — | no | mean linear thermal-expansion coefficient of the quench-stress solve | standard-property tier (same status as ρ, c_p, k); the Eurocode T-shape on top is cited. |
| `fracture.K_IC_AS_QUENCHED_MPA` | 18 | MPa·√m | 15 – 25 | no | as-quenched martensite fracture toughness in the Murakami quench-crack gate (B1) | published values scatter ~15–25 and fall with hardness/carbon; the crack threshold scales with K_Ic², so this is a ranking knob, never a benchmark (fracture.py). |
| `fracture.SQRT_AREA_CLEAN_UM` | 30 | µm | — | no | largest surface inclusion √area of a clean (Ca-treated / degassed) heat | a single flaw per cleanliness class, not an extreme-value population (a named ceiling); chosen to straddle √area_c at thick-section stresses (fracture.py). |
| `fracture.SQRT_AREA_DIRTY_UM` | 400 | µm | — | no | largest surface inclusion √area of a dirty / reoxidized heat | as SQRT_AREA_CLEAN_UM. |
| `peritectic.DELTA_GAMMA_VOLUME_CONTRACTION` | 0.004 | volumetric strain | — | no | the δ→γ contraction drawn in the peritectic figure — narrative only | ~0.4 % volumetric near the peritectic is representative; the FP-band verdict does not read it (peritectic.py §4, 'ILLUSTRATIVE ONLY'). |
| `sulfide_morphology.MACHINING_GAIN_PER_VOLPCT` | 0.55 | per vol % MnS | — | no | machinability-index slope per vol % MnS (the free-machining asset) | the MnS contribution only; hardness / carbon / Pb confound the real AISI rating (sulfide_morphology.py). |
| `sulfide_morphology.ANISOTROPY_SLOPE_PER_VOLPCT` | 0.45 | per vol % MnS | — | no | short-transverse toughness debit per vol % of *elongated* MnS (the liability) | a representative debit slope; globular (shape-controlled) MnS carries no debit (sulfide_morphology.py). |
| `hot_tear.EMPIRICAL_MN_S_CASTING` | 20 | Mn:S ratio | 6 – 36 | no | the cited reference Mn:S below which continuously-cast carbon steel shows poor hot ductility | Toledo et al. 1993; literature band ~6–36 (sulfur-dependent), ~20 the commonly-cited line. An external anchor for the order-of-magnitude note — NOT a threshold the verdict uses (hot_tear.py). |

### demonstration (1)

| constant | value | unit | documented bracket | may gate a verdict? | role | basis |
|---|---|---|---|---|---|---|
| `kinetics.BAINITE_KINETIC_SCALE` | 10 | – | — | no | where the standalone bainite isothermal nose sits beside the pearlite nose (Phase 6b) | unanchored — the reaction is not wired into pathint, so there is nothing to calibrate it against; austemper derives per-steel atlas-anchored scales instead (ADR 0005). |

### fitted-input (2)

| constant | value | unit | documented bracket | may gate a verdict? | role | basis |
|---|---|---|---|---|---|---|
| `slag._OPTICAL_BASICITY[FeO]` | 1 | Λ | — | no | the Duffy–Ingram optical basicity of FeO feeding the sulfide-capacity Λ | optimized from sulfide-capacity data, not measured optically (the source-sensitive tier). The C_S holdout (ADR 0006) excluded FeO/MnO slags for exactly this reason; the L_S probe (ADR 0009) cannot separate the conversion from this baseline (slag.py §1). |
| `slag._OPTICAL_BASICITY[MnO]` | 1 | Λ | — | no | the Duffy–Ingram optical basicity of MnO feeding the sulfide-capacity Λ | as FeO; the MnO diagnostic in the C_S leg over-predicts ~×5 in the steep high-Λ regime (ADR 0006). |

### labelled-spec (9)

| constant | value | unit | documented bracket | may gate a verdict? | role | basis |
|---|---|---|---|---|---|---|
| `heat_state.MIN_MARTENSITE_SPEC` | 0.9 | fraction | — | yes | through-hardened spec — the soft-core line (martensite fraction at the core) | a design requirement, editable per application; the physics that computes the fraction is what is benchmarked (heat_state.py). |
| `refining.MAX_DISSOLVED_OXYGEN_PPM` | 30 | ppm | — | yes | under-killed line → porosity-risk (and the gas-porosity CO gate) | spec threshold, not fitted physics (refining.py). |
| `refining.MAX_HYDROGEN_PPM` | 2 | ppm | — | yes | the classic heavy-section flaking / hairline-crack limit → hydrogen-flaking-risk | spec threshold, not fitted physics (refining.py). |
| `temper_embrittlement.J_SUSCEPTIBLE` | 150 | J-factor | — | yes | the temper-embrittlement acceptance line on the cited Watanabe J-factor | clean pressure-vessel practice targets J < ~100–180; the J *value* is cited, this line is where we call it unacceptable (temper_embrittlement.py). |
| `tempered_martensite_embrittlement.MIN_CARBON_FOR_TME` | 0.25 | wt% C | — | yes | the carbon floor for the interlath-cementite-film mechanism (the verified/game boundary) | a by-construction band boundary (classically 0.3–0.5 %C low-alloy; <~0.2 %C lath martensite immune), NOT a pinned constant (tempered_martensite_embrittlement.py). |
| `sulfide_morphology.FREE_MACHINING_MIN_VOLPCT` | 0.3 | vol % MnS | — | yes | the free-machining floor (plain steels ~0.1 vol % do not; 11xx ~0.5–1.5 do) | a labelled line like MIN_MARTENSITE_SPEC, not a benchmark (sulfide_morphology.py). |
| `sulfide_morphology.MIN_TRANSVERSE_RATIO_SPEC` | 0.5 | fraction | — | yes | the short-transverse / longitudinal toughness acceptance line | a labelled spec, not a benchmark (sulfide_morphology.py). |
| `design.MARTENSITE_TEMPER_MIN` | 0.5 | fraction | — | yes | martensite-dominance gate for tempering a phase mixture in inverse design (§16 steps 4–6) | data-grounded, not guessed: temperable grades at 10 mm sit far above it (design.py). |
| `design.RA_TEMPER_MAX` | 0.05 | fraction | — | yes | the retained-austenite cap that keeps inverse design off the non-monotone RA-on-temper edge | the load-bearing guard: the 1080-water hazard sits at RA 0.175, temperable grades ≤ 0.035 (design.py). |

## Counts

- 39 registered constants across 6 tiers; 5 carry a documented bracket, 34 do not (sweep by a stated factor).
- 9 may sit on a pass/fail line (labelled specs); the other 30 may not.
