---
name: game-slice3-built
description: "A1 game/ Slice 3 (the crucible arc — four different-product methods, four win conditions) BUILT 2026-08-19; the durable catches are the flagged-slope sweep and the negative tooth gate"
metadata: 
  node_type: memory
  type: project
  originSessionId: 38a68478-7019-461d-b176-18f75e7c306e
  modified: 2026-08-19T06:07:32.635Z
---

**A1 `game/` Slice 3 BUILT ✓ 2026-08-19 — "the crucible arc"**, closing the different-product deferral
[[game-slice2-built]] named. User chose it over the economy/flavor slice (now Slice 4+) on the ground that it
removes the one place the game *misrepresented* the physics; then chose the **full four-product scope** and
authorized the engine touch. `game/products.py` + `game/arc.py` + `demo_arc.py` + figure + app route + **48
tests (142 game, 1209 repo)**.

**THE REFRAME that made it one build, not four:** the four §15.2 methods are not parallel presets — they are
**one chain in carbon order**, each step consuming the last (bloom → wrought iron → blister → crucible steel
→ wootz), with four **exit points**. The player names the product; the chain runs that far and is judged
*there*.

**FOUR WIN CONDITIONS IS A FINDING, NOT A DESIGN FLOURISH.** Probing showed martensite **fraction falls** as
carbon rises (Ms drops, retained austenite) — so the modern route's 90 % spec **fails a good crucible steel
for a correct reason**. A test pins that inversion. Wrought iron wins by forging soundly + staying tough and
**does not harden** (137 HV, reported as a *note*, never a failure); blister wins when carbon reaches the
centre (else the period `'sap'` core, gated on the engine's own `CASE_DEPTH_CARBON`); crucible steel wins on
**hardness** (697 HV from the same back end that read 137 — nothing added but carbon); wootz wins on the
**pattern** alone, while reading soft.

**DURABLE #1 — a flagged coefficient must not leak into gameplay (blocking advisor catch).** A cold-short
win/lose verdict rides on `grain.ITT_K_P`, which ADR 0010 leaves a **bracket** (400–780 °C/wt%), not a pinned
number. I first proposed lose-thresholds sitting *inside* that band. Fix: **sweep the bracket and let it set
the data** — clean ore P 0.010 %, bog ore P 0.400 %, both on shelves where the verdict holds at *either* end;
the ambiguous 0.15–0.25 % band is **not offered as a choice at all**; the tempting grain-coarsening lever was
**dropped** (flag-dependent by construction). A parametrized invariance test is now the guard. Generalizes:
**anything flagged may be reported, never used as a pass/fail threshold, and a UI label does not fix it.**

**DURABLE #2 — the tooth gate ran and returned NO TOOTH, for a structural reason.** Source in hand (measured,
peer-reviewed, open access): **Mackenzie & Whiteman, *Historical Metallurgy* 40(2) (2006) 138–149** — ICP +
metallography of 10 wrought-iron and 10 blister bars, two being the author's own cementation conversions. Its
threshold claim (below ~1.0 % overall carbon a bar shows a low-carbon `'sap'` centre; above it, "a more even
carbon distribution") **couples mean carbon to the surface−core spread, so T and t drop out** — a genuinely
parameter-free test. It **fails**: at mean 1.0 %C the engine still holds a 0.49–1.49 %C spread; an even bar
needs mean ≈1.5–1.7 %. The saturated-pack boundary (`fe_c.austenite_C_with_cementite`) — the very move meant
to *remove* the free parameter — is what the data **rejects**. Root cause: **pack carbon potential and
diffusivity are not separable from the bulk carbon of finished bars** — the data pins the boundary condition,
so it cannot also grade `D`. **This is the SAME wall [[slag-ls-validation-built]] named** (term under test
co-varies with the thing you must assume), a third independent sighting — worth more than the tooth.
Method note: I **pre-registered and committed the prediction grid before consulting any source**.

**Also durable:** the advisor caught that `C_core + mass_uptake/length == C.mean()` is *arithmetic over one
array*, not a conservation tooth — the real leg is already pinned inside `carburize`'s own suite, so the game
**reuses** a tooth and earns none (its test is a regression guard). And "the bloomery cannot remove
phosphorus" was corrected to "**this model makes no dephosphorization claim for the bloomery**" (real
fayalitic slag does take some P; don't park a factual overclaim beside a correct methodological one). Running
Healy at bloomery temperature was rejected as the same temperature-strawman [[slag-lp2-validation-built]] hit.

**DURABLE #3 — a one-knob-at-a-time losability suite is BLIND to laundering paths (advisor catch, post-build).**
Every losing lever passed, but the advisor asked what happens when *two* knobs move: a **sap-cored** bar
(short cementation) could win the crucible product, **silently**, with the defect flag still riding on the
`Heat` the judge then called sound — and the melt would "dilute" a bar to any target carbon, inventing
wrought iron the run never made. The resolution is instructive: melting **genuinely does** destroy the
gradient (that IS what the crucible was for — Huntsman's point was that blister bars were unreliable), so
the rescue is *correct*; what was wrong was that it was **silent**. Now the melt **clears the flag with a
stated reason in the trail** and **refuses to dilute**. Generalizes: *when a stage legitimately undoes an
upstream defect, say so in the trail — a carried-but-ignored flag is the worst of both.* And: **add
combined-knob cases to any losability suite.** The refusal then exposed that my crucible reference was
over-cementing and diluting back — fixed by making the references historically honest (all three lower
products share the default 10-day pack; **only wootz charges carbon in the crucible**, which is the route
that historically did). That in turn surfaced a real lesson now pinned as a losing lever: **past ~1.06 %C
the melt is TOO carbon-rich to harden well** (Ms falls, austenite retained) — why crucible tool steel sat
near 1 %C, not 1.4.

**Engine touch (authorized, pure repack):** `carburize.carburize_bar_onto` — the `Heat`-consuming twin of
`solve_carburize`, mirroring `casting.cast_billet_onto` at the same documented promotion trigger. The carbon
**profile rides on the frozen `ArcState`**, because a `Heat`'s single composition vector cannot express a
gradient and widening the converter route's stage contract was rejected (its golden run is pinned unchanged).

**Named ceilings, stated in code and demo output:** slag stringers not modelled (the defining feature of real
wrought iron); the crucible homogenizes the **cross-section only** (Doncaster 1967: the along-the-bar
variation is what actually drove Huntsman — my first draft had this backwards); the bloom composition is
**asserted**, with F1's crossover cited live for *why*, not computing it; the back end austenitizes fully, so
hypereutectoid melts read soft (which is *why* wootz is judged on the pattern). [[next-directions-catalogue]]
