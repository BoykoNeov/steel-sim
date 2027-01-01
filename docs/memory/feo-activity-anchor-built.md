---
name: feo-activity-anchor-built
description: "H7 closed 2027-01-01 as a recorded negative (ADR 0013) — Ban-ya's FeO activity flips the oxygen anchor from ×2.3 low to ×1.4–1.5 high; default unchanged. Includes the Eq. 16 sign typo"
metadata:
  node_type: memory
  type: project
---

H7 graded `slag.iron_oxide_activity` (Ban-ya 1993 regular solution, opt-in) on the 55 Mohassab heats.
**Right sign, over-corrects, same scatter → `metal_oxygen_for_feo` unchanged.** Bar (< ×1.3) set beforehand.

* **Trap: Ban-ya's printed Eq. 16 has the wrong sign.** Use `−128 100 + 57.99T`; check: 0.210 wt% O at 1600 °C.
* The 1993 PDF is open on J-STAGE and its tables are legible only as page images (the text layer is garbled).
  Its Table 1 also carries the **P⁵⁺ energies**, and its §7 the phosphorus equilibrium — a candidate for
  H1–H3, **but** it is compared there with Suito et al., so check circularity before grading on Suito–Inoue.
* H5's standard-state confound is *not* removed. Next in the plan's order: the phosphate-capacity leg (H1–H3).

Related: [[slag-ls-validation-built]], [[scientific-method-layer-built]].
