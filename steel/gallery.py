"""The gallery generator: one catalog, one clickable page, kept honest by a test.

`python -m steel.gallery` renders **docs/index.html** — a self-contained, clickable
front door to every surface of the simulator: the banked **visualizations**, the runnable
**demos**, the **experiments** (the composition x cooling sweep and the what-if app), and
the teaching **notebook**.

Why a generator and not a hand-written page? So it cannot rot. `CATALOG` below is the *single*
source of truth (topic, demo module, banked figure, where the same idea lives in the notebook
and the app, and a one-line blurb). The HTML is derived from it, the figures are referenced by
path so a re-banked PNG shows up automatically, and `steel/tests/test_gallery.py` fails the build
if a demo is added without a catalog entry, a figure goes missing, or the committed page drifts
from what this module would regenerate. To refresh after editing the catalog (or adding a demo):

    python -m steel.gallery        # rewrites docs/index.html in place

The page is **GitHub-Pages-ready** (serve from the `/docs` folder): figure `src`s are relative
(`figures/...`) so they render both on Pages and when the file is opened locally; links out to
source, the notebook, and the READMEs are absolute GitHub URLs (Pages only serves `/docs`).
This module has no third-party imports — it is pure stdlib so it runs in any checkout.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from pathlib import Path

# --- repo geography -----------------------------------------------------------------------
_REPO_ROOT = Path(__file__).resolve().parent.parent
_DOCS = _REPO_ROOT / "docs"
_FIGURES = _DOCS / "figures"
_INDEX = _DOCS / "index.html"

# Absolute GitHub base for out-links (Pages serves only /docs, so these can't be relative).
GH = "https://github.com/BoykoNeov/steel-sim/blob/main"
NOTEBOOK_URL = f"{GH}/steel/steel.ipynb"            # back-end: cooling curve → microstructure
MAKING_NOTEBOOK_URL = f"{GH}/steel/making.ipynb"    # front-end: ore → billet → and what goes wrong
ROOT_README_URL = f"{GH}/README.md"
STEEL_README_URL = f"{GH}/steel/README.md"


@dataclass(frozen=True)
class Entry:
    """One runnable surface. `module` is the `demo_*` stem under `package`/ (so the run command is
    `python -m <package>.<module>` and the source link is <package>/<module>.py); `figure` is the banked
    PNG filename under docs/figures/; `notebook`/`app` name where the same idea lives interactively
    (None when that surface doesn't cover it). `package` is the top-level package the demo lives in —
    "steel" for the library demos, "game" for the playable spinoff (its source/run-command resolve there)."""

    topic: str
    module: str
    figure: str
    title: str
    blurb: str
    notebook: str | None = None  # e.g. "§1-2" — links to the notebook on GitHub
    app: str | None = None  # e.g. "four fates" — text cue only (the app runs locally)
    package: str = "steel"  # the top-level package: "steel" (library) or "game" (the playable spinoff)


# The single source of truth. Order = the suggested learning path (it also drives the README
# "guided tour" table — keep the two consistent, but only the demo *names* are guarded by the
# test; blurb wording may differ between surfaces). Topics are emitted as section headers in order.
CATALOG: tuple[Entry, ...] = (
    Entry(
        "Core", "demo_four_curves", "steel-four-curves.png",
        "Four fates of one steel",
        "One 1080 steel, four quench rates → pearlite → bainite → martensite "
        "— the C-curve mechanism beside the microstructure it produces.",
        notebook="§1-2", app="four fates",
    ),
    Entry(
        "Core", "demo_sweep", "steel-sweep.png",
        "Composition × cooling sweep  —  the experiment surface",
        "Every composition against every cooling rate, side by side — the hardenability "
        "axis the four-curves view can't show. This is the experimentation surface; the app makes "
        "it interactive.",
        notebook="§3", app="grid / build-your-own",
    ),
    Entry(
        "Hardenability", "demo_jominy", "steel-jominy-hardness.png",
        "Jominy end-quench",
        "One end-quench bar: shallow-hardening 1045 against deep-hardening 4140, hardness versus "
        "depth from the quenched end.",
        notebook="§3", app="Jominy",
    ),
    Entry(
        "Hardenability", "demo_ideal_diameter", "steel-ideal-diameter.png",
        "Ideal critical diameter",
        "Critical diameter read *from* the model against measured H-band data — does it rank "
        "the steels' hardenability in the right order?",
        notebook="§3",
    ),
    Entry(
        "Tempering", "demo_tempered_jominy", "steel-tempered-jominy.png",
        "Tempered Jominy traverse",
        "A *tempered* Jominy traverse — per-constituent temper of a mixed structure, not a "
        "single hardness knocked down by one number.",
        notebook="§4", app="quench-and-temper",
    ),
    Entry(
        "Grain size", "demo_grain", "steel-grain.png",
        "Grain refinement",
        "Grain refinement — the lone lever that raises strength *and* toughness at once "
        "(same Hall–Petch form, opposite grain-size signs).",
        notebook="§5", app="§5",
    ),
    Entry(
        "Grain size", "demo_grain_morphology", "steel-grain-morphology.png",
        "Grain morphology swatch",
        "Those two grains drawn to scale — a size-accurate microstructure swatch beside the "
        "schematic.",
        notebook="§5", app="§5",
    ),
    Entry(
        "Process routes", "demo_austemper", "steel-austemper.png",
        "Austempering",
        "Quench past the nose, hold isothermally inside the diagram, grow bainite — the "
        "atlas-anchored isothermal hold.",
        notebook="§6", app="§6",
    ),
    Entry(
        "Process routes", "demo_martemper", "steel-martemper-distortion.png",
        "Martempering",
        "The same hardness as a direct quench, far less distortion — the surface−centre "
        "temperature gap closed before the martensite forms.",
        notebook="§6d", app="martempering",
    ),
    Entry(
        "Process routes", "demo_unified_kv", "steel-unified-kv-bay.png",
        "Bainite bay, opened in continuous cooling",
        "The bainite bay *opened* in continuous cooling — three competing reactions "
        "(ferrite / pearlite / bainite) raced on one shared austenite pool.",
        notebook="§6b", app="§6b",
    ),
    Entry(
        "Process routes", "demo_bainite", "steel-bainite.png",
        "Bainite reaction (the negative result)",
        "The cited bainite reaction on its own, and why its bay *can't* form in a plain continuous "
        "cool — the negative-result companion to the unified model.",
    ),
    Entry(
        "Validation", "demo_cct_validation", "steel-cct-validation.png",
        "Cross-composition bainite wall, measured",
        "Does any cited composition factor predict bainite kinetics *across* steels? Eight atlas "
        "steels say no — the per-steel-only wall, measured and quantified (not just asserted), and "
        "the alloy-vs-carbon diagnosis behind it.",
        notebook="§6c",
    ),
    Entry(
        "Validation", "demo_slag_validation", "steel-slag-validation.png",
        "Sulfide capacity, holdout-validated",
        "Does the cited optical-basicity C_S model predict sulfur affinity *out-of-sample*? An "
        "independent measured dataset (Nzotta 1998, post-dating the 1986 fit, MnO/FeO-free) says "
        "yes for basic slags — ~×1.4 with tight scatter and perfect ranking — and names the acidic "
        "and MnO edges where it doesn't.",
    ),
    Entry(
        "Validation", "demo_slag_lp_validation", "steel-slag-lp-validation.png",
        "Phosphorus partition — a measured bias map",
        "Does the cited Healy phosphorus-partition (L_P) model predict dephosphorization "
        "*out-of-sample*? An independent measured dataset (Drain 2018, 48 years after the 1970 fit) "
        "says it carries at moderate basicity but over-predicts ~×2 at high lime — the vague "
        "'over-predicts at high lime' caveat turned into a quantified, benchmarked bias map.",
    ),
    Entry(
        "Validation", "demo_slag_lp2_validation", "steel-slag-lp2-validation.png",
        "Phosphorus partition — a second slag system",
        "Does that L_P bias map hold on a *different* slag system, at the same converter temperature? "
        "A second independent set (Suito & Inoue 1984, Na₂O/BaO fluxes) says yes with an edge: on BaO "
        "slags Healy carries ~×1.5 — reproducing Drain from another lab — but on soda slags it "
        "under-predicts ~×4–5 at matched lime, because it reads only %CaO and is blind to Na₂O's basicity.",
    ),
    Entry(
        "Validation", "demo_slag_ls_validation", "steel-slag-ls-validation.png",
        "Sulfur partition — probing the C_S→L_S conversion",
        "C_S was validated, L_P benchmarked — but does the sulfur *metal*-partition L_S the ladle step "
        "actually computes carry? Against gas-controlled heats (Mohassab 2013, oxygen fixed by the gas — "
        "the only clean way to test the −log a_O term) it's order-of-magnitude, not an upgrade: the clean "
        "subset under-predicts, and three confounds (FeO-laden C_S baseline, the a_O slope inseparable "
        "from FeO basicity, an a_O standard-state offset) mean the magnitude can't be pinned. Two edges "
        "survive — water raises L_S ~×5 (engine blind), and the FeO oxygen anchor reads ~×2 low.",
    ),
    Entry(
        "Validation", "demo_identifiability", "steel-identifiability.png",
        "The co-variation wall, computed",
        "Three holdout legs closed with 'the term under test co-varies with the thing you must assume'. "
        "That is a statement about a design matrix, so it has numbers: variance-inflation factors, "
        "would-be standard errors bracketed between the repeatability floor and the cited model's residual, "
        "and the smallest experiment that would split the confound. Two prose verdicts move — Healy's "
        "22350/T is *not* confounded on Drain (VIF 1.0; the block is the lime-term misfit) and the bainite "
        "refit is under-identified among Ni/Cr/Mo, not on carbon — and the −log a_O term is as walled as "
        "ADR 0009 said (±320 %), with a four-heat fix. Nothing fitted, no engine touched (ADR 0011).",
    ),
    Entry(
        "Stress", "demo_residual", "steel-residual-stress.png",
        "Residual stress & distortion",
        "The residual stress and distortion a quench locks into a section — the "
        "solid-mechanics axis (incremental elastic–perfectly-plastic, transform dilatation "
        "and all).",
        notebook="§6e", app="residual stress",
    ),
    Entry(
        "Stress", "demo_fracture", "steel-fracture.png",
        "Quench cracking — the inclusion as initiator",
        "Couples the residual-stress field to a representative surface-flaw size through a "
        "fracture-mechanics gate: in the *same* tensile surface, a clean heat survives while a "
        "dirty one quench-cracks — cleanliness decides, not just the stress.",
    ),
    Entry(
        "Case hardening", "demo_carburize", "steel-carburize-gradient.png",
        "Carburizing",
        "A carburized gear tooth: carbon diffused in at the surface, case hardness profiled out "
        "— the same sealed engine as Jominy, a mass-diffusion face. Now inverts closed-form too: "
        "target a case depth, get the cycle (time or temperature).",
        notebook="§8", app="carburizing",
    ),
    Entry(
        "Inverse design", "demo_design", "steel-design.png",
        "Inverse design",
        "Run the simulator backwards: name a target hardness, get a feasible recipe — grade, "
        "quench medium, and temper. v2 also inverts for a target yield (the normalized, slow-cool "
        "regime) and a target case depth.",
        notebook="§7", app="§7",
    ),
    Entry(
        "Equilibrium", "demo_calphad", "steel-calphad.png",
        "CALPHAD equilibrium",
        "Real CALPHAD thermodynamics against the parametrised Fe-C diagram the rest of the sim "
        "uses (needs the optional `.[calphad]` extra).",
    ),
    Entry(
        "Ironmaking (front-end)", "demo_reduction", "steel-ellingham.png",
        "Ellingham diagram — ore → iron",
        "The front end begins: which reductant pulls the oxygen off which oxide, above which "
        "temperature. The carbon→CO line dives under the iron-oxide lines at ~750 °C — where "
        "ironmaking begins — and the oxygen-potential ladder shows why Al and Ca deoxidize a "
        "steel bath that Fe, Mn, Si cannot.",
        notebook="§F1",
    ),
    Entry(
        "Front-end spine", "demo_heat_state", "steel-heat-state.png",
        "Failure propagation — a mistake travels down the chain",
        "The spine that lets steps compose: a Heat record threads through the back end, and an "
        "upstream alloy mistake (under-dosed Cr/Mo) propagates into a downstream defect — the same "
        "oil quench that through-hardens a proper 4140 leaves a soft, ferrite-dominant core, "
        "flagged on the Heat. Not a scripted failure — the back-end martensite fraction crossing a "
        "spec line.",
        notebook="§spine",
    ),
    Entry(
        "Refining (front-end)", "demo_refining", "steel-refining.png",
        "Primary refining — the blow sets carbon, the gas fields fill",
        "The middle of the chain: blow carbon-saturated hot metal to the grade's carbon, kill it with "
        "aluminium, vacuum-degas. The blow's carbon is the one output the validated back end consumes — "
        "over-blow and the same quench leaves a soft core (a real refining mistake, a real downstream "
        "consequence). Alongside, the dissolved O / H / N and inclusion fields the Heat carried empty are "
        "filled: the deoxidation curve with its minimum, the C–O coupling, and Sieverts √p degassing.",
        notebook="§F2a",
    ),
    Entry(
        "Refining (front-end)", "demo_slag", "steel-slag.png",
        "Slag partition — phosphorus out in the converter, sulfur in the ladle",
        "The second half of refining: the two tramp impurities the blast furnace leaves in, partitioned into "
        "slag. The headline is the opposite oxygen dependence — dephosphorization wants the oxidizing "
        "converter (L_P rises with slag FeO), desulfurization wants the reducing ladle (L_S falls with "
        "dissolved oxygen) — two independently sourced correlations whose opposite signs dictate the process "
        "order. It reproduces the purity-control history: acid Bessemer can't dephosphorize (rails crack), "
        "Thomas' basic lining can, and sulfur only comes out once the heat is killed. P/S are carried but "
        "inert in the back end — the chemistry is benchmarked, the embrittlement consequence deferred.",
        notebook="§F2b",
    ),
    Entry(
        "Impurity consequences (front-end)", "demo_impurity_window", "steel-impurity-window.png",
        "Closing the impurity consequences — phosphorus (cold-short) and sulfur (red-short)",
        "What the tramp impurities finally DO. The same high-phosphorus, sulfurous pig iron, made into "
        "cracking steel by the acid Bessemer process and into sound steel by the basic process + Mushet's "
        "manganese + ladle desulfurization. Phosphorus threads the existing Pickering DBTT law (it "
        "strengthens AND embrittles — the signed foil) so the off-spec heat is brittle in the hand; free "
        "sulfur forms a Fe–FeS grain-boundary film above the 988 °C eutectic so it tears when forged "
        "(Mushet's manganese ties it as benign MnS). Together they bracket the workable temperature "
        "window — the consequence F2's slag partition set as state, now closed: phosphorus by propagation "
        "through the toughness law, sulfur through a new hot-working verdict.",
        notebook="§D1",
    ),
    Entry(
        "Impurity consequences (front-end)", "demo_temper_embrittlement", "steel-temper-embrittlement.png",
        "Temper embrittlement — the reversible Ni-Cr-Mo phosphorus trap",
        "Phosphorus' OTHER consequence — the quench-and-tempered (martensitic) path, completing its coverage "
        "(cold-short was the ferritic one). A dirty Ni-Cr forging with residual phosphorus and no molybdenum, "
        "slow-cooled through ~375–575 °C, segregates phosphorus to the prior-austenite grain boundaries and "
        "fractures intergranularly. Four independent cures: a fast cool through the window, molybdenum (the "
        "classic remedy for susceptible Ni-Cr forgings), a clean heat, or a reheat above 600 °C (the "
        "reversibility that names it). The Watanabe J-factor ranks susceptibility — in the registry only the "
        "dirty Ni-Cr victim clears the threshold; 4140/8620 are safe by low J, not their sub-threshold Mo. No "
        "strict tooth — the segregation-C-curve-nose gate was run on paper and could not be pinned (a "
        "tractable model is ~100× too fast and underdetermined; the faithful nose needs Fe₃P-cluster "
        "kinetics, out of scope), so the model was not built to manufacture one.",
        notebook="§D2",
    ),
    Entry(
        "Impurity consequences (front-end)", "demo_p_segregation_dbtt", "steel-p-segregation-dbtt.png",
        "Why phosphorus' bulk DBTT slope stays flagged — the coverage mechanism",
        "Phosphorus' bulk contribution to the ductile-brittle transition (grain.ITT_K_P) has always "
        "been a *flagged bracket* (~40–78 °C per 0.1 wt% P), never a teeth-bearing coefficient — and "
        "this shows *why*, mechanistically. The clean measured form is grain-boundary coverage → DBTT, "
        "separated from the bulk-wt% term by two non-universal gaps: bulk P → coverage (a McLean "
        "isotherm that depends on thermal history — underdetermined) and coverage → DBTT (measured but "
        "per-steel: 3.12 °C/at% in ferritic IF steel up to 13.31 in tempered-martensite SA508-4N, a "
        "4.3× cross-domain span). Composed, the bulk slope becomes a product of two non-universal "
        "factors whose ~20× range *contains* the 40–78 bracket with the engine's flagged 50 mid-range: "
        "the mechanism explains the bracket's width but pins nothing. No independent in-domain holdout "
        "exists, so — like the temper-embrittlement gate — there is no claimable tooth and no engine "
        "touch (ADR 0010).",
    ),
    Entry(
        "Impurity consequences (front-end)", "demo_tempered_martensite_embrittlement",
        "steel-tempered-martensite-embrittlement.png",
        "Tempered-martensite embrittlement — the other trough, irreversible",
        "Reversible temper embrittlement has a sibling on the SAME tempering axis — and the two are opposites. "
        "Temper as-quenched martensite in 260–370 °C and cementite precipitates as films along the interlath / "
        "grain boundaries (fed by retained-austenite decomposition); toughness drops into a trough. It is "
        "carbon-driven, not impurity-driven — so a *clean* medium-carbon steel still embrittles, where the "
        "reversible one needs phosphorus — and it is ONE-WAY: temper above ~400 °C and it recovers, but "
        "re-entering the trough cannot restore the film (the carbide morphology is set by the peak temper). Two "
        "gates, on the same frozen quench the spine uses: 4140 embrittles, 8620 (0.20 %C) is immune even fully "
        "hardened, and a section that did not harden has no tempered martensite to embrittle. No strict tooth — "
        "the trough-from-carbide-kinetics gate was run on paper and failed (the repo carries no stage-III "
        "carbide thermodynamics), so no carbide model was built to manufacture one; the trough window and the "
        "~400 °C recovery are cited, the carbon gate and verdict rule by-construction.",
        notebook="§D3",
    ),
    Entry(
        "Impurity consequences (front-end)", "demo_hydrogen_flaking", "steel-hydrogen-flaking.png",
        "Hydrogen flaking — same ladle hydrogen, the section decides",
        "What dissolved hydrogen finally does — and why it is a *geometric* consequence, not a number. "
        "Refining fills the ladle hydrogen and flags the chemistry-state risk; whether a *part* flakes "
        "(internal hairline cracks) is set by whether the hydrogen can diffuse out before the section cools "
        "into the brittle range. Same 4140 heat at ~3.6 ppm, two sections, same dehydrogenation bake: the "
        "thin section degasses and is sound, the thick one traps it and flakes — and a long enough bake saves "
        "the thick one (the time scales as section²). Two-tier, like cold-short/red-short: refining sets the "
        "risk, this the consequence. Closed-form slab desorption (Crank) — no engine, no ADR. One genuine "
        "tooth: the bake time from an independently-pinned lattice D_H reproduces cited practice without "
        "tuning — a 500 mm forging → ~10 days (heavy forgings → days, the load-bearing anchor; the 1 h/inch "
        "thin-section rule is OoM sanity only) — OoM-grade; the L² scaling and verdict are by-construction.",
        notebook="§D4",
    ),
    Entry(
        "Impurity consequences (front-end)", "demo_gas_porosity", "steel-gas-porosity.png",
        "Gas (CO) porosity — same oxygen spec, the carbon decides",
        "What dissolved oxygen finally does — and why it is a *carbon-aware* consequence, not a single number. "
        "Refining flags a carbon-blind risk (O > 30 ppm); whether a *casting* blows CO holes is set by the "
        "carbon the oxygen reacts with: gas evolves where [%C]·[%O] crosses the same CO equilibrium the "
        "converter runs on. Same light kill, two carbons, both within the 30 ppm spec: the high-carbon 1080 "
        "sits right on the CO line (limit ~25 ppm) and blows holes — carrying *less* oxygen than the sound "
        "low-carbon 8620 (limit ~100 ppm). A full kill saves it (the deox lever). Two-tier, like "
        "cold-short/red-short/flaking: refining sets the risk, this the consequence — and the two disagree "
        "because of carbon. No engine, no ADR, and honestly **no claimable tooth** (the criterion is the "
        "cited C–O equilibrium against held composition); the soft OoM note is 'high-C must be killed, low-C "
        "can be rimmed' from O_crit ∝ 1/C, no tuning. The solidification CO-margin is a conservative "
        "secondary (Scheil over-predicts carbon), not the verdict.",
        notebook="§D5",
    ),
    Entry(
        "Impurity consequences (front-end)", "demo_hot_tear", "steel-hot-tear.png",
        "Hot-tearing — same sulfur, the Mn:S decides (segregation)",
        "What residual sulfur does at the *casting* stage — the segregation-amplified sibling of forging-stage "
        "red-shortness. Slag flags a flat, Mn-blind risk (S > 0.040 %); whether a *casting* grows a Fe–FeS "
        "interdendritic film and hot-tears is set by the Mn:S in the **last liquid to freeze**, which is "
        "Scheil-enriched — sulfur piles up ~10× faster than manganese, so the film Mn:S is ~10× poorer than "
        "the bath. Two heats, same sulfur (both within spec, both clearing bulk MnS stoichiometry): the "
        "lower-Mn one (Mn:S 10) tears because its film falls to ~1.2, the higher-Mn one (Mn:S 22) stays sound "
        "— the Mushet lever again, only the threshold is in the *tens*. Distinct from red-short by **phase + "
        "time** (interdendritic liquid during freezing vs bulk solid at the forge — castability ≠ "
        "forgeability), not duplicated. No engine, no ADR, and **no claimable tooth** (the verdict is cited "
        "Scheil partition feeding cited MnS stoichiometry); the soft OoM note is that segregation amplifies "
        "the stoichiometric 1.71 into the tens — reproducing the empirical 'castings need Mn:S ≳ 20' rule "
        "(Toledo 1993) with no tuning, order-robust but cutoff-tuned. The RDG/feeding driver and the "
        "carbon-peritectic contribution are named deferrals.",
        notebook="§D6",
    ),
    Entry(
        "Impurity consequences (front-end)", "demo_sulfide_morphology", "steel-sulfide-morphology.png",
        "MnS morphology — the signed sulfur foil (same MnS, asset and liability)",
        "The same manganese sulfide is signed: a deliberate **free-machining** asset (the reason the "
        "resulfurized 11xx grades exist — MnS breaks the chip) *and* an unintended **through-thickness "
        "toughness** liability (hot working elongates the plastic MnS into stringers that gut the "
        "short-transverse direction). Slag raises one flat, shape-blind `high-sulfur` risk (S > 0.040 %) that "
        "fires on every free-machining grade by design; this **splits** it into its good and bad halves. The "
        "hero: one resulfurized 1144-type heat read two ways — as-rolled it is free-machining **and** "
        "anisotropic; a calcium treatment globularizes the MnS and it is free-machining **and** isotropic, the "
        "same sulfur, the same MnS *volume* — only the shape changed (the lever is the shape, not the sulfur, "
        "which is why the anisotropy flag is gated on **morphology**, never an S-threshold). A plain low-S heat "
        "is tough but cannot free-machine — the other end of the trade. The worked-product sibling of "
        "forging-stage red-shortness (it reads the *tied* MnS, where red-short reads the *free* sulfur). No "
        "engine, no ADR, and **no claimable tooth**: the MnS amount is cited stoichiometry, its volume a cited "
        "density ratio, the two verdicts by-construction; 'one MnS, two opposite signs' is the pedagogical "
        "point, by construction. The machinability index is the MnS contribution only (hardness/carbon and "
        "Pb/Ca/Te confound the real rating); the transverse debit is its own directional axis (not the hardness "
        "toughness proxy or DBTT). Stringer aspect ratio (∝ rolling reduction) is a named ceiling.",
        notebook="§D8",
    ),
    Entry(
        "Impurity consequences (front-end)", "demo_wootz", "steel-wootz.png",
        "Wootz / Damascus carbide banding — the signed good-impurity foil",
        "The mirror image of every other impurity story: the watered Damascus pattern needs a trace "
        "carbide-forming **\"impurity\"** — chiefly **vanadium** — that a modern clean-steel spec would reject as "
        "off-spec pickup, yet the wootz smith *requires*. So \"bad steel\" and \"good steel\" are the same "
        "statement, signed either way — the one genuine front-end physics gap (`steel-making.md` §14.5 / §15.4), "
        "now filled. The carbide banding develops only through **three gates, all required** (Verhoeven & Pendray "
        "1998): **hypereutectoid carbon** (~1.5 %, so a proeutectoid Fe₃C network exists to band — `fe_c` lever "
        "rule); a **trace former above threshold** (**V ≥ 40 ppm**, or the weaker Mn ≥ 200 ppm); and **cyclic "
        "forging 50–100 °C below A_cm** (the cementite solvus — forge hotter and it dissolves). The hero: the "
        "*same* 1.5 %C steel forged the *same* way — the V-bearing cake waters into Damascus; the clean modern "
        "twin, forged identically, comes out plain and raises **`wootz-pattern-failed`** (\"the smith did "
        "everything right; the ore lacked the vanadium\"). A plain bar never forged as wootz raises no flag — the "
        "flag is gated on **intent**. The reuse beat: the interdendritic former enrichment that aligns the bands "
        "is the *same* Scheil solid-segregation ratio (`casting.segregation_ratio`) that makes centerline "
        "segregation a hardenability *defect* — one engine, two signs (γ coefficients, since hypereutectoid wootz "
        "solidifies as primary austenite). No engine, no ADR, and **no claimable tooth**: the three gates are "
        "cited threshold lines, the cementite is `fe_c`'s lever rule, the enrichment is `casting`'s Scheil. The "
        "band spacing (30–70 µm) is a **cited observation** (it traces the interdendritic spacing), **not** "
        "computed — that would be a manufactured coherence (cake modulus, Chvorinov B, and the SDAS law are all "
        "soft knobs aimed at a 2×-wide target). The enrichment ratio is representative (the pinned Mo former as "
        "the exemplar). The verdict is yes/no, not a rendered etch — a named ceiling.",
        notebook="§D9",
    ),
    Entry(
        "Ladle trim (front-end)", "demo_ladle", "steel-ladle.png",
        "Alloy to grade — where the composition is finalized (and missed)",
        "The seam to the back end: trim an alloy-lean tap up to a grade by ferroalloy additions, sized for "
        "an assumed recovery. A bath that under-delivers (Cr/Mo recovery halved) lands below the cited 4140 "
        "window — F3 flags off-grade — and the same oil quench that through-hardens the on-grade heat leaves "
        "a soft core. One ladle mistake, two flags: the front-end early warning and the validated back-end "
        "consequence — the hero-demo's off-spec input, produced rather than hand-set.",
        notebook="§F3",
    ),
    Entry(
        "Ladle trim (front-end)", "demo_carbon_carry_in", "steel-carbon-carry-in.png",
        "Carbon carry-in — same trim, the ferroalloy carbon grade decides",
        "A *second* ladle mistake beside the recovery shortfall: the carbon the ferroalloys carry. One "
        "alloy-lean 4140 tap, one set of charges sized to reach grade (identical assay/recovery either way) — "
        "but mixed in with cheap high-carbon (charge-grade) ferrochrome/ferromanganese (6–8 % C) the bath "
        "picks up ~+0.18 %C and lands at ~0.56 %C, **off-grade on its own carbon band** and a harder steel "
        "(~700 HV vs the on-grade ~625). The refined low-carbon grades carry the same trim without the "
        "pickup — *this is why low-carbon ferroalloys exist*. The verdict is off-grade fired on the carbon "
        "band through the same window machinery (no new flag); the hardness rise is the validated back end "
        "consuming the carry-in carbon — propagation colour, not a second pass/fail line. No engine, no ADR, "
        "and **no claimable tooth** (mass-balance on cited assays); the ~40 %-of-the-grade's-carbon magnitude "
        "is an order-of-magnitude coherence note. Carbon recovery taken ~full; deox-state-dependent recovery is "
        "now its own panel (next); P/S bands stay deferred.",
        notebook="§F3b",
    ),
    Entry(
        "Ladle trim (front-end)", "demo_deox_recovery", "steel-deox-recovery.png",
        "The F2→F3 seam — dissolved oxygen taxes the oxidizable trim",
        "The seam that closes the ladle module's last named deferral: where demo_ladle *hand-set* the recovery "
        "shortfall and demo_carbon_carry_in turned on the ferroalloy carbon, this one turns on F2's **deox "
        "state**. Trim the same charges into a well-killed bath (Al-killed, O ~4 ppm) and Mn/Si recover in full; "
        "trim them into an under-killed one (a weak, insufficient kill — O ~53 ppm, **porosity-risk**) and the "
        "dissolved oxygen ties up a stoichiometric mass of the oxidizable additions as oxide, so Mn/Si land "
        "short — while the noble Cr/Mo/Ni land identically (**selectivity**: the tax falls only on the alloys "
        "that deoxidize). The magnitude is honest and **modest** — even a fully under-killed bath taxes Mn only "
        "~2 % at 4140's carbon (~4 % at 8620's lower carbon, which sits at higher dissolved O), so the landed Mn "
        "dips but stays *in-window*: the dissolved-O coupling alone cannot trip off-grade — quantitatively why "
        "demo_ladle's gross under-trim hero must be hand-set. The carbon→oxygen→tax coherence ties F2's C–O "
        "coupling straight into F3 recovery (kill-before-you-trim matters most where carbon is lowest). No "
        "engine, no ADR, and **no claimable tooth** (conservation arithmetic on cited oxide stoichiometry; the "
        "gross slag-FeO reoxidation distribution is the named ceiling). The only flag is F2's porosity-risk.",
        notebook="§F3c",
    ),
    Entry(
        "Casting (front-end)", "demo_casting", "steel-casting.png",
        "Casting & solidification — segregation runs front-to-back",
        "The chain closes front-to-back: cast a billet and Scheil microsegregation enriches the "
        "last-to-freeze centerline (S, P, C the worst), so the *same* casting heat-treats "
        "non-uniformly — the enriched centerline over-hardens into a hard band the bulk never "
        "reaches. A real front-end engine produces the Heat the validated back end consumes. "
        "Chvorinov solidification time alongside.",
        notebook="§F4a",
    ),
    Entry(
        "Casting (front-end)", "demo_solidification", "steel-solidification.png",
        "Solidification map & casting defects — validated against Stefan",
        "Casting's deferred half (F4 Slice 2): the latent-heat temperature field of a section freezing "
        "against a chill, solved on the *same sealed heat engine* (enthalpy method, no engine touch). The "
        "iconic solidification map, the latent-heat arrest at the thermal centre, and — the headline tooth "
        "— the numerical freezing front *converging to the analytic one-phase Stefan closed form* "
        "2λ√(αt) under grid refinement, conservation exact. The insulated centre freezes last (the "
        "shrinkage hot spot — the same centerline Slice 1 enriches); the cited Niyama criterion collapses "
        "there. Stefan match is the validated tooth; the Niyama/hot-spot reads are by-construction.",
        notebook="§F4b",
    ),
    Entry(
        "Casting (front-end)", "demo_peritectic", "steel-peritectic.png",
        "Peritectic surface cracking — carbon decides, non-monotonically",
        "The carbon-driven sibling of sulfur hot-tearing: the peritectic transformation L + δ → γ is a "
        "BCC→FCC volume contraction that, concentrated high in the continuous-casting mould, shrinks the thin "
        "shell off the wall into longitudinal facial cracks — so the hypo-peritectic ~0.10–0.16 %C grades are "
        "the worst surface-crackers, and counter-intuitively a *leaner* OR a *richer* steel casts more "
        "soundly. Three plain-carbon heats, carbon the only axis: 0.05 %C (fully δ, sound), 0.11 %C (Wolf's "
        "ferrite potential in the depression band, cracks), 0.45 %C (austenitic, sound) — *more carbon is "
        "safer*. The verdict is Wolf's cited FP = 2.5(0.5 − Cp) band (0.8–1.05); the mechanism is the Fe–C "
        "peritectic lever rule (cited invariants 0.09/0.17/0.53 at 1495 °C, by construction). Reads NOMINAL "
        "carbon (the shell phenomenon), the *reverse* of hot-tear's last-liquid read. A second lever: same "
        "0.20 %C, ferrite stabilizers (Si+Cr) pull Cp into the band — alloying decides. No engine, no ADR, and "
        "**no claimable tooth** (cited classifier + by-construction lever); the soft note is a coherence "
        "(carefully *not* independent — both rest on the Fe–C peritectic): the lever rule and Wolf's empirical "
        "FP place the trouble at the same ~0.1 %C window. The consumed-δ peaks at the band edge (Cγ 0.17), not "
        "the empirical worst — the exact worst-carbon needs δ→γ kinetics + shell mechanics (underdetermined).",
        notebook="§D7",
    ),
    Entry(
        "Full-chain capstone (front-end)", "demo_capstone", "steel-capstone.png",
        "Ore → billet → part — one Heat, the whole chain",
        "The synthesis the front and back halves were each built toward: ONE Heat threaded the whole way "
        "— hot-metal charge → decarburize → dephosphorize → deoxidize → degas → desulfurize → trim to "
        "grade → cast → quench — on a single, un-rewritten provenance trail (until now the stages were "
        "only ever shown independently). Two heats take the identical chain and differ by a SINGLE knob, "
        "the F2 blow endpoint: the reference (blown to the grade carbon) lands a sound part — on grade, "
        "through-hardened, the seeded tramp P/S driven below spec end to end; the over-blown foil "
        "(0.25 %C) is wrong from the blow, caught off-grade at the trim, and soft-cores at the quench — "
        "the longest propagation in the repo, one mistake surfaced two stages apart. Integration, not new "
        "physics: every number comes from a sealed engine, and the lone seam that takes a Steel (casting) "
        "is re-based onto the Heat so the trail stays continuous.",
        notebook="§capstone",
    ),
    Entry(
        "Game (playable spinoff)", "demo_game", "steel-game-blow.png",
        "Make one heat — the production chain, as a gauntlet",
        "The capstone chain made PLAYABLE (the game/ spinoff, Slice 1): EVERY stage is a decision — blow "
        "endpoint, dephosphorization, the kill metal (Al ≫ Si > Mn), the vacuum, desulfurization, the "
        "ferroalloys, the quench. Take every recommendation and the part comes out sound — and reproduces "
        "the sealed capstone golden run EXACTLY; one wrong call plants a latent flaw the finished part is "
        "judged on: a weak kill blows gas porosity, a shallow vacuum flakes, skipped dephos goes cold-short, "
        "carbon pickup runs off-grade. The verdicts are the sealed consequence engines' own, read off the "
        "one Heat in a post-mortem — not scripted branches (the acceptance bar is losability: each knob has "
        "a wrong setting that flips the verdict, pinned by a test). Casting is an honest pass-through (no "
        "pass/fail lever on this grade — said so, not faked). Opt-in educational mode adds a why-card per "
        "decision, every number read live from the engine. The one package that clears no physics triad by "
        "design — game/ orchestrates, it reimplements nothing — so its discipline is structural (firewall + "
        "golden-run determinism + losability). Headless here; the interactive version is "
        "`streamlit run game/app_game.py`.",
        app="make one heat", package="game",
    ),
    Entry(
        "Game — the era tech tree", "demo_game_methods", "steel-game-methods.png",
        "The purity-control ramp — make 4140 across the methods of history",
        "The §15.2 method→engine map made playable (the game/ spinoff, Slice 2): make the SAME grade (4140) "
        "through the methods of history — acid Bessemer (1856), Thomas/basic Bessemer (1879), basic open "
        "hearth, the BOF, modern EAF + ladle metallurgy — each a constrained walk through the same validated "
        "F1–F4 engines, with the era fixing the refining chemistry (which dephosphorization slag runs, "
        "whether the era has a reducing ladle). The PURITY-CONTROL RAMP is the difficulty curve: a phosphoric "
        "ore is cold-short in acid Bessemer (acid slag, L_P≈1 — why Bessemer rails cracked), "
        "phosphorus-fixed-but-still-dirty in Thomas (basic slag, L_P in the hundreds — no ladle desulf yet), "
        "and sound only in the modern ladle era (the reducing slag takes the sulfur). A clean, non-phosphoric "
        "ore is sound even in acid Bessemer — exactly why the early Bessemer trade fought over it. The two "
        "era-gated tramps are phosphorus and sulfur (the benchmarked slag-partition physics); hydrogen, the "
        "kill, speed, scale, and nitrogen are flavor, labelled. The open hearth and BOF share Thomas' "
        "chemistry in this model (their distinction is flavor) — said, and pinned by a test; the bloomery is "
        "the named era-0 floor, not a played 4140 route. No new physics — game/ orchestrates the sealed "
        "engines (firewall + the golden run preserved). Headless here; the interactive version "
        "(pick a method + ore) is `streamlit run game/app_game.py`.",
        app="make one heat", package="game",
    ),
    Entry(
        "Game — the crucible arc", "demo_arc", "steel-game-arc.png",
        "Four products off one chain — and four different ways to win",
        "The methods that make a DIFFERENT PRODUCT, not a different route to the same one (the game/ "
        "spinoff, Slice 3). One chain in carbon order — bloomery iron → cementation → the crucible → wootz "
        "— with four exit points, and the point of the slice is that each is judged by WHAT IT IS FOR. "
        "WROUGHT IRON wins by forging soundly and staying tough, and it does not harden: 137 HV out of a "
        "water quench is the material working as intended, not a defect (grading it against an alloy-steel "
        "spec was the one place this game misrepresented the metallurgy). BLISTER STEEL wins when carbon "
        "has reached the CENTRE of the bar — stop short and the middle is still iron, which the trade "
        "called 'sap'. CRUCIBLE CAST STEEL wins by taking a hardening heat: 697 HV from the same sealed "
        "back end that read 137, with nothing added but carbon — the whole reason for the cementation "
        "detour. WOOTZ wins on the PATTERN alone, and reads soft while doing it. Losing is the feedstock's "
        "doing as often as the smith's: mineral coal instead of charcoal makes the bloom red-short, a "
        "phosphoric bog ore makes it cold-short, and a clean ore can never make wootz however well you "
        "forge it — no vanadium, no pattern. The ore compositions were SET BY sweeping the flagged P→DBTT "
        "bracket so no verdict depends on where in that bracket the coefficient falls, and the clean ore's "
        "analysis is measured (Mackenzie & Whiteman 2006). No new physics — game/ orchestrates the sealed "
        "engines; the one engine touch is a Heat-consuming carburizing seam (pure repack). "
        "Headless here; the interactive version is `streamlit run game/app_game.py`.",
        app="make one heat", package="game",
    ),
)


# --- rendering ----------------------------------------------------------------------------
# The page styles itself for BOTH color schemes via CSS variables: dark is the default,
# `prefers-color-scheme: light` swaps the palette. Figures are banked on white, so the
# thumbnail well (`--shot-bg`) stays white in both schemes.
_LIGHT_VARS = """\
    --bg: #f5f6f8; --panel: #ffffff; --panel2: #eef0f4; --ink: #1d222b; --muted: #5c6572;
    --line: #dcdfe6; --accent: #d3641a; --accent2: #1f6fd6; --code: #eef0f4;
    --cmd-ink: #17457a; --em-ink: #333c4d; --shot-bg: #ffffff; --veil: rgba(245, 246, 248, 0.88);
    --hover-line: #b9bfcb; --shadow: 0 12px 26px rgba(25, 31, 42, 0.10); --lb-veil: rgba(20, 24, 32, 0.78);
"""

# Dark is the base palette; the light one is applied twice — by the system preference (unless the
# visitor pinned dark) and by an explicit pin — so one set of light variables serves both paths.
_CSS = f"""\
:root {{
  --bg: #0e1014; --panel: #161a21; --panel2: #1c212b; --ink: #e8eaef; --muted: #9aa3b2;
  --line: #29303c; --accent: #ff8a3d; --accent2: #6cb5ff; --code: #0a0c10;
  --cmd-ink: #cfe3ff; --em-ink: #c8cee0; --shot-bg: #ffffff; --veil: rgba(14, 16, 20, 0.86);
  --hover-line: #445067; --shadow: 0 12px 32px rgba(0, 0, 0, 0.38); --lb-veil: rgba(6, 8, 12, 0.86);
  color-scheme: dark;
}}
@media (prefers-color-scheme: light) {{
  :root:not([data-theme="dark"]) {{
{_LIGHT_VARS}    color-scheme: light;
  }}
}}
:root[data-theme="light"] {{
{_LIGHT_VARS}  color-scheme: light;
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0; background: var(--bg); color: var(--ink);
  font: 16px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}}
body::before {{ content: ""; display: block; height: 3px;
               background: linear-gradient(90deg, #ff5d1f, #ff8a3d, #ffc46b, #6cb5ff); }}
a {{ color: var(--accent2); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}
.wrap {{ max-width: 1180px; margin: 0 auto; padding: 30px 20px 64px; }}
header h1 {{ margin: 0 0 6px; font-size: 32px; letter-spacing: -0.015em; }}
header h1 .hot {{ background: linear-gradient(90deg, #ff5d1f, #ff9a4d, #ffc46b);
                 -webkit-background-clip: text; background-clip: text; color: transparent; }}
header .tag {{ color: var(--muted); margin: 0 0 10px; font-size: 16px; max-width: 72ch; }}
.stats {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 20px; padding: 0; list-style: none; }}
.stats li {{ font-size: 12.5px; color: var(--muted); border: 1px solid var(--line);
            border-radius: 999px; padding: 2px 11px; background: var(--panel); }}
.stats li b {{ color: var(--accent); font-weight: 600; }}
.ways {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px;
        margin: 0 0 14px; }}
.way {{ background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 14px 16px; }}
.way h3 {{ margin: 0 0 4px; font-size: 15px; }}
.way p {{ margin: 0; color: var(--muted); font-size: 13.5px; }}
code, .cmd {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace; }}
.cmdrow {{ display: flex; align-items: stretch; background: var(--code); border: 1px solid var(--line);
          border-radius: 8px; overflow: hidden; }}
.cmd {{ flex: 1; display: block; padding: 7px 10px; font-size: 13px; color: var(--cmd-ink);
       overflow-x: auto; white-space: nowrap; }}
.copy {{ flex: none; font: inherit; font-size: 11.5px; color: var(--muted); background: transparent;
        border: 0; border-left: 1px solid var(--line); padding: 0 10px; cursor: pointer;
        transition: color .12s, background .12s; }}
.copy:hover {{ color: var(--accent); background: var(--panel2); }}
.copy.done {{ color: #4a9b5e; }}
.note {{ color: var(--muted); font-size: 13.5px; margin: 6px 0 10px; }}
nav.toc {{ position: sticky; top: 0; z-index: 5; display: flex; align-items: center; gap: 8px;
          margin: 0 -20px; padding: 10px 20px;
          background: var(--veil); -webkit-backdrop-filter: blur(10px); backdrop-filter: blur(10px);
          border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }}
nav.toc .chips {{ flex: 1; display: flex; align-items: center; gap: 8px; overflow-x: auto; min-width: 0;
                  scrollbar-width: none; -ms-overflow-style: none; }}
nav.toc .chips::-webkit-scrollbar {{ display: none; }}
nav.toc a {{ flex: none; font-size: 12.5px; color: var(--muted); border: 1px solid var(--line);
            border-radius: 999px; padding: 3px 11px; white-space: nowrap;
            transition: color .12s, border-color .12s; }}
nav.toc a:hover {{ color: var(--accent); border-color: var(--accent); text-decoration: none; }}
nav.toc input {{ flex: none; width: 200px; font: inherit; font-size: 13px; color: var(--ink);
                background: var(--panel); border: 1px solid var(--line); border-radius: 999px;
                padding: 4px 13px; outline: none; }}
nav.toc input:focus {{ border-color: var(--accent); }}
nav.toc input::placeholder {{ color: var(--muted); }}
#theme {{ flex: none; font: inherit; font-size: 16px; line-height: 1; color: var(--muted); background: var(--panel);
         border: 1px solid var(--line); border-radius: 999px; width: 32px; height: 28px; cursor: pointer; }}
#theme:hover {{ color: var(--accent); border-color: var(--accent); }}
#noresults {{ color: var(--muted); font-size: 14px; margin: 28px 0; }}
h2.section {{ display: flex; align-items: baseline; gap: 10px; font-size: 13px;
             text-transform: uppercase; letter-spacing: 0.08em; color: var(--accent);
             border-bottom: 1px solid var(--line); padding-bottom: 6px; margin: 34px 0 16px;
             scroll-margin-top: 62px; }}
h2.section .count {{ font-weight: 400; color: var(--muted); letter-spacing: 0; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 18px; }}
.card {{ background: var(--panel); border: 1px solid var(--line); border-radius: 14px; overflow: hidden;
        display: flex; flex-direction: column;
        transition: border-color .15s, transform .15s, box-shadow .15s; }}
.card:hover {{ border-color: var(--hover-line); transform: translateY(-3px); box-shadow: var(--shadow); }}
.card .shot {{ display: block; background: var(--panel2); border-bottom: 1px solid var(--line);
              overflow: hidden; cursor: zoom-in; }}
.card .shot img {{ display: block; width: 100%; height: 188px; object-fit: contain;
                  background: var(--shot-bg); transition: transform .25s ease; }}
.card:hover .shot img {{ transform: scale(1.025); }}
.card .body {{ padding: 13px 15px 15px; display: flex; flex-direction: column; gap: 9px; flex: 1; }}
.card h3 {{ margin: 0; font-size: 17px; }}
.card .blurb {{ margin: 0; color: var(--muted); font-size: 13.5px; flex: 1; }}
.card .blurb strong {{ color: var(--em-ink); font-weight: 600; }}
.card .blurb code {{ font-size: 12px; }}
.card .links {{ display: flex; flex-wrap: wrap; gap: 6px 12px; font-size: 13px; padding-top: 2px;
               border-top: 1px solid var(--line); margin-top: 2px; }}
.card .links .sep {{ color: var(--line); }}
.chip {{ display: inline-block; font-size: 11px; color: var(--muted); border: 1px solid var(--line);
        border-radius: 999px; padding: 1px 8px; }}
.hide {{ display: none !important; }}
footer {{ color: var(--muted); font-size: 13px; margin-top: 44px; border-top: 1px solid var(--line);
         padding-top: 18px; }}
em {{ color: var(--em-ink); font-style: italic; }}
/* the lightbox — click a card's figure to read it full-size without leaving the page */
#lb {{ position: fixed; inset: 0; z-index: 50; display: flex; flex-direction: column; align-items: center;
      justify-content: center; padding: 24px; background: var(--lb-veil);
      -webkit-backdrop-filter: blur(6px); backdrop-filter: blur(6px); }}
#lb.hide {{ display: none; }}
#lb .frame {{ position: relative; max-width: min(1400px, 100%); width: 100%; background: var(--panel);
             border: 1px solid var(--line); border-radius: 14px; overflow: hidden; box-shadow: var(--shadow);
             display: flex; flex-direction: column; max-height: 100%; }}
#lb .stage {{ background: #ffffff; display: flex; align-items: center; justify-content: center;
             min-height: 0; flex: 1; }}
#lb .stage img {{ display: block; max-width: 100%; max-height: calc(100vh - 190px); object-fit: contain; }}
#lb .cap {{ padding: 12px 16px 14px; display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 14px;
           border-top: 1px solid var(--line); }}
#lb .cap h3 {{ margin: 0; font-size: 16px; flex: 1 1 100%; }}
#lb .cap p {{ margin: 0; color: var(--muted); font-size: 13.5px; flex: 1 1 100%; }}
#lb .cap .pos {{ color: var(--muted); font-size: 12.5px; }}
#lb .cap .links {{ display: flex; gap: 12px; font-size: 13px; }}
#lb .cap code {{ font-size: 12px; color: var(--cmd-ink); }}
#lb button {{ position: absolute; top: 50%; transform: translateY(-50%); width: 40px; height: 56px;
             border: 1px solid var(--line); border-radius: 10px; background: var(--veil); color: var(--ink);
             font-size: 22px; line-height: 1; cursor: pointer; opacity: .85; }}
#lb button:hover {{ opacity: 1; border-color: var(--accent); color: var(--accent); }}
#lb .prev {{ left: 10px; }}
#lb .next {{ right: 10px; }}
#lb .close {{ top: 10px; right: 10px; transform: none; width: 34px; height: 34px; font-size: 18px; }}
@media (max-width: 640px) {{
  nav.toc input {{ width: 140px; }}
  #lb {{ padding: 8px; }}
  #lb .stage img {{ max-height: calc(100vh - 220px); }}
}}
"""

# The page's script — four small behaviours, vanilla JS, no dependencies, each degrading to nothing:
# the nav filter box (typing narrows the cards by title / blurb / module / topic via each card's
# lowercased `data-search`; sections whose cards all vanish hide with them), the theme toggle
# (system preference by default; a click pins light or dark in localStorage), the lightbox (a card's
# figure opens full-size in an overlay with prev/next + keyboard, instead of a new tab — the plain
# link is still the no-JS fallback), and the copy button on every run command.
_JS = """\
(function () {
  // -- theme: system by default; a click pins light/dark (remembered) ----------------------
  var root = document.documentElement, tbtn = document.getElementById('theme');
  var KEY = 'steel-sim-theme';
  function systemDark() { return window.matchMedia('(prefers-color-scheme: dark)').matches; }
  function current() { return root.getAttribute('data-theme') || (systemDark() ? 'dark' : 'light'); }
  function paint() { if (tbtn) tbtn.textContent = current() === 'dark' ? '\\u2600' : '\\u263E'; }
  try { var saved = localStorage.getItem(KEY); if (saved) root.setAttribute('data-theme', saved); } catch (e) {}
  paint();
  if (tbtn) tbtn.addEventListener('click', function () {
    var next = current() === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem(KEY, next); } catch (e) {}
    paint();
  });

  // -- filter ---------------------------------------------------------------------------
  var q = document.getElementById('q');
  var cards = Array.prototype.slice.call(document.querySelectorAll('.card'));
  var grids = Array.prototype.slice.call(document.querySelectorAll('.grid'));
  var none = document.getElementById('noresults');
  if (q) q.addEventListener('input', function () {
    var t = q.value.trim().toLowerCase();
    var any = false;
    cards.forEach(function (c) {
      var hit = !t || c.getAttribute('data-search').indexOf(t) !== -1;
      c.classList.toggle('hide', !hit);
      if (hit) any = true;
    });
    grids.forEach(function (g) {
      var vis = g.querySelectorAll('.card:not(.hide)').length > 0;
      g.classList.toggle('hide', !vis);
      var h = g.previousElementSibling;
      if (h && h.classList.contains('section')) h.classList.toggle('hide', !vis);
    });
    none.classList.toggle('hide', any);
  });

  // -- copy the run command ----------------------------------------------------------------
  Array.prototype.forEach.call(document.querySelectorAll('.copy'), function (b) {
    b.addEventListener('click', function () {
      var text = b.getAttribute('data-cmd');
      var done = function () { b.textContent = 'copied \\u2713'; b.classList.add('done');
                               setTimeout(function () { b.textContent = 'copy'; b.classList.remove('done'); }, 1400); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, done);
      else { var r = document.createRange(); r.selectNodeContents(b.previousElementSibling);
             var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r); done(); }
    });
  });

  // -- lightbox -----------------------------------------------------------------------------
  var lb = document.getElementById('lb');
  if (!lb) return;
  var img = lb.querySelector('.stage img'), title = lb.querySelector('.cap h3'),
      blurb = lb.querySelector('.cap p'), pos = lb.querySelector('.cap .pos'),
      full = lb.querySelector('.cap .full'), src = lb.querySelector('.cap .src'),
      cmd = lb.querySelector('.cap code');
  var idx = -1;
  function visible() { return cards.filter(function (c) { return !c.classList.contains('hide'); }); }
  function show(i) {
    var vis = visible(); if (!vis.length) return;
    idx = (i + vis.length) % vis.length;
    var c = vis[idx], shot = c.querySelector('.shot'), im = shot.querySelector('img');
    img.src = shot.getAttribute('href'); img.alt = im.alt;
    title.textContent = c.querySelector('h3').textContent;
    blurb.innerHTML = c.querySelector('.blurb').innerHTML;
    cmd.textContent = c.querySelector('.cmd').textContent;
    full.href = shot.getAttribute('href');
    src.href = c.querySelector('.links a[href*="github.com"]').href;
    pos.textContent = (idx + 1) + ' / ' + vis.length;
    lb.classList.remove('hide'); document.body.style.overflow = 'hidden';
    // warm the neighbours so prev/next feel instant
    [idx + 1, idx - 1].forEach(function (j) { var n = vis[(j + vis.length) % vis.length];
      if (n) { var pre = new Image(); pre.src = n.querySelector('.shot').getAttribute('href'); } });
  }
  function hide() { lb.classList.add('hide'); document.body.style.overflow = ''; idx = -1; }
  cards.forEach(function (c) {
    c.querySelector('.shot').addEventListener('click', function (ev) {
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.button === 1) return;   // let 'open in new tab' through
      ev.preventDefault(); show(visible().indexOf(c));
    });
  });
  lb.querySelector('.prev').addEventListener('click', function () { show(idx - 1); });
  lb.querySelector('.next').addEventListener('click', function () { show(idx + 1); });
  lb.querySelector('.close').addEventListener('click', hide);
  lb.addEventListener('click', function (ev) { if (ev.target === lb) hide(); });
  document.addEventListener('keydown', function (ev) {
    if (lb.classList.contains('hide')) return;
    if (ev.key === 'Escape') hide();
    else if (ev.key === 'ArrowRight') show(idx + 1);
    else if (ev.key === 'ArrowLeft') show(idx - 1);
  });
})();
"""


def _esc(s: str) -> str:
    return html.escape(s, quote=True)


def _slug(topic: str) -> str:
    """A stable anchor id for a topic section (lowercase, runs of non-alphanumerics → '-')."""
    return "-".join("".join(ch if ch.isalnum() else " " for ch in topic.lower()).split())


def _rich(s: str) -> str:
    """Escape, then render the blurbs' markdown-lite emphasis (`code`, **strong**, *em*) as real
    HTML — the catalog is written like the READMEs, and raw asterisks on the page read as typos."""
    t = _esc(s)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)
    return t


def _card_html(e: Entry) -> str:
    fig_rel = f"figures/{e.figure}"
    src = f"{GH}/{e.package}/{e.module}.py"
    links = [
        f'<a href="{fig_rel}" target="_blank" rel="noopener">figure ↗</a>',
        f'<a href="{src}" target="_blank" rel="noopener">source ↗</a>',
    ]
    if e.notebook:
        # Front-end topics (all tagged "(front-end)" / "Front-end spine") live in the making
        # notebook; everything else in the back-end one — so a §-link lands in the right notebook.
        nb_url = MAKING_NOTEBOOK_URL if "front-end" in e.topic.lower() else NOTEBOOK_URL
        links.append(
            f'<a href="{nb_url}" target="_blank" rel="noopener">notebook {_esc(e.notebook)} ↗</a>'
        )
    if e.app:
        links.append(f'<span class="chip">app: {_esc(e.app)}</span>')
    links_html = '<span class="sep">|</span>'.join(links)
    search = _esc(f"{e.title} {e.blurb} {e.module} {e.topic}".lower())
    cmd = f"python -m {e.package}.{e.module}"
    return (
        f'    <article class="card" data-search="{search}">\n'
        f'      <a class="shot" href="{fig_rel}" target="_blank" rel="noopener">'
        f'<img src="{fig_rel}" alt="{_esc(e.title)}" loading="lazy" decoding="async"></a>\n'
        '      <div class="body">\n'
        f'        <h3>{_esc(e.title)}</h3>\n'
        f'        <p class="blurb">{_rich(e.blurb)}</p>\n'
        f'        <div class="cmdrow"><code class="cmd">{cmd}</code>'
        f'<button class="copy" type="button" data-cmd="{cmd}" aria-label="Copy the run command">copy</button></div>\n'
        f'        <div class="links">{links_html}</div>\n'
        '      </div>\n'
        '    </article>'
    )


def _topics() -> list[tuple[str, int]]:
    """The topics in catalog order with their card counts (drives the nav and section headers)."""
    out: list[tuple[str, int]] = []
    for e in CATALOG:
        if out and out[-1][0] == e.topic:
            out[-1] = (e.topic, out[-1][1] + 1)
        else:
            out.append((e.topic, 1))
    return out


def _nav_html() -> str:
    """The sticky topic nav: a live filter box, one jump-chip per section, and the theme toggle."""
    chips = "".join(
        f'    <a href="#{_slug(topic)}">{_esc(topic)}</a>\n' for topic, _ in _topics()
    )
    return (
        '  <nav class="toc">\n'
        '    <input id="q" type="search" placeholder="Filter demos…" autocomplete="off"\n'
        '           aria-label="Filter demos by title, blurb, or module name">\n'
        '    <div class="chips">\n'
        f"{chips}"
        '    </div>\n'
        '    <button id="theme" type="button" title="Toggle light / dark" aria-label="Toggle light or dark theme">\u263E</button>\n'
        "  </nav>"
    )


def _sections_html() -> str:
    out: list[str] = []
    counts = dict(_topics())
    current: str | None = None
    for e in CATALOG:
        if e.topic != current:
            if current is not None:
                out.append("  </div>")  # close previous grid
            n = counts[e.topic]
            out.append(
                f'  <h2 class="section" id="{_slug(e.topic)}">{_esc(e.topic)}'
                f'<span class="count">{n} demo{"s" if n != 1 else ""}</span></h2>'
            )
            out.append('  <div class="grid">')
            current = e.topic
        out.append(_card_html(e))
    if current is not None:
        out.append("  </div>")
    return "\n".join(out)


def render_html() -> str:
    """Render the full index page as a string. Deterministic (no timestamps) so the drift test
    can byte-compare it against the committed file."""
    ways = (
        '  <div class="ways">\n'
        '    <div class="way"><h3>▶ Demos &amp; visualizations</h3>'
        '<p>Each card runs one <code>python -m steel.&lt;name&gt;</code> demo, prints its validation '
        'table, and banks the figure shown. Needs only <code>.[viz]</code>.</p></div>\n'
        f'    <div class="way"><h3>\U0001f9ea Experiments</h3>'
        '<p>The <strong>composition × cooling sweep</strong> below, the back-end interactive '
        '<strong>what-if app</strong> (<code>streamlit run steel/app.py</code>) — pick a grade, '
        'quench, and section size and watch the microstructure move — its front-end '
        '<strong>ore→billet twin</strong> (<code>streamlit run steel/app_making.py</code>), and the '
        '<strong>defect-consequences</strong> app '
        '(<code>streamlit run steel/app_consequences.py</code>).</p></div>\n'
        f'    <div class="way"><h3>\U0001f4d3 Notebooks</h3>'
        f'<p>Two narrative teaching paths with sliders. New here? Open the back-end '
        f'<a href="{NOTEBOOK_URL}" target="_blank" rel="noopener">notebook</a> '
        '(cooling curve → microstructure), read "Start here — the 30-second mental model", then go '
        f'top to bottom — or its front-end '
        f'<a href="{MAKING_NOTEBOOK_URL}" target="_blank" rel="noopener">making notebook</a> '
        '(ore → billet → and what goes wrong).</p></div>\n'
        '  </div>'
    )
    n_demos = len(CATALOG)
    n_topics = len(_topics())
    stats = (
        '  <ul class="stats">\n'
        f'    <li><b>{n_demos}</b> runnable demos</li>\n'
        f'    <li><b>{n_topics}</b> topics, ore → part</li>\n'
        '    <li><b>2</b> teaching notebooks</li>\n'
        '    <li><b>3</b> interactive apps + <b>1</b> playable game</li>\n'
        '  </ul>'
    )
    body = (
        '<!doctype html>\n'
        '<html lang="en">\n'
        '<head>\n'
        '  <meta charset="utf-8">\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '  <meta name="color-scheme" content="dark light">\n'
        '  <title>steel-sim — visual gallery &amp; guided tour</title>\n'
        f'  <style>\n{_CSS}  </style>\n'
        '</head>\n'
        '<body>\n'
        '  <div class="wrap">\n'
        '  <header>\n'
        '    <h1><span class="hot">steel-sim</span> — visual gallery &amp; guided tour</h1>\n'
        '    <p class="tag">Composition + cooling in, microstructure and properties out. '
        'Click any card’s figure to open it full-size (arrow keys step through), or copy its run command. '
        'Every surface of the simulator — visualizations, demos, experiments, and the '
        'notebook — in one place.</p>\n'
        f'{stats}\n'
        '  </header>\n'
        f'{ways}\n'
        '  <p class="note">Suggested first pass: '
        '<code>demo_four_curves</code> → <code>demo_jominy</code> → '
        '<code>demo_sweep</code> → <code>demo_tempered_jominy</code>, then branch by interest. '
        'Install &amp; launch commands are in the '
        f'<a href="{ROOT_README_URL}" target="_blank" rel="noopener">README</a>; the physics and '
        f'validation behind each demo are in '
        f'<a href="{STEEL_README_URL}" target="_blank" rel="noopener">steel/README.md</a>.</p>\n'
        f'{_nav_html()}\n'
        '  <p id="noresults" class="hide">No demo matches that filter — try a shorter term '
        '(titles, blurbs, module names, and topics are all searched).</p>\n'
        f'{_sections_html()}\n'
        '  <footer>\n'
        '    This page is generated by <code>python -m steel.gallery</code> from a single catalog '
        'in <code>steel/gallery.py</code>, and a test (<code>test_gallery.py</code>) fails the build '
        'if it drifts — add a demo and its figure, regenerate, and it appears here automatically. '
        f'&nbsp;·&nbsp; <a href="{ROOT_README_URL}" target="_blank" rel="noopener">README</a> '
        f'&nbsp;·&nbsp; <a href="{NOTEBOOK_URL}" target="_blank" rel="noopener">notebook</a> '
        f'&nbsp;·&nbsp; <a href="{MAKING_NOTEBOOK_URL}" target="_blank" rel="noopener">making notebook</a> '
        f'&nbsp;·&nbsp; <a href="https://github.com/BoykoNeov/steel-sim" target="_blank" '
        'rel="noopener">repository</a>\n'
        '  </footer>\n'
        '  </div>\n'
        '  <div id="lb" class="hide" role="dialog" aria-modal="true" aria-label="Figure viewer">\n'
        '    <div class="frame">\n'
        '      <div class="stage"><img src="" alt=""></div>\n'
        '      <div class="cap"><h3></h3><p></p><span class="pos"></span><code></code>'
        '<span class="links"><a class="full" href="#" target="_blank" rel="noopener">full-size ↗</a>'
        '<a class="src" href="#" target="_blank" rel="noopener">source ↗</a></span></div>\n'
        '      <button class="prev" type="button" aria-label="Previous figure">‹</button>\n'
        '      <button class="next" type="button" aria-label="Next figure">›</button>\n'
        '      <button class="close" type="button" aria-label="Close">✕</button>\n'
        '    </div>\n'
        '  </div>\n'
        f'  <script>\n{_JS}  </script>\n'
        '</body>\n'
        '</html>\n'
    )
    return body


def write_index(path: Path = _INDEX) -> Path:
    """Write the rendered page to `path` with LF newlines (so the byte-compare test is stable on
    Windows + autocrlf). Returns the path written."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_html(), encoding="utf-8", newline="\n")
    return path


if __name__ == "__main__":
    written = write_index()
    print(f"wrote {written.relative_to(_REPO_ROOT)}  ({len(CATALOG)} entries)")
