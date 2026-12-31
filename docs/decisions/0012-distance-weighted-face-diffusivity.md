# 0012 — Distance-weighted face diffusivity on non-uniform grids

Status: Accepted — 2026-12-31
Scope: `engines/diffusion` (`Diffusion1D._operator`). Corrects the implementation to match what
`CONTRACT.md` already promised; no API, no consumer and no uniform-grid result changes.

## Context

The contract states that interior face diffusivity gives **exact flux continuity across a
D-discontinuity**, and that the scheme's exactness holds on **non-uniform grids**. The two claims were
each sealed, but never together: conservation was tested on a non-uniform grid with constant `D`, and the
two-layer `D(x)` steady state was tested on a uniform grid.

A code review found that the combination failed. The face value was the plain harmonic mean
`2·D₁D₂/(D₁+D₂)`, which treats the two half-cells beside a face as equally thick. Between cells of
different width they are not, so an interface that coincides with a change of cell size got the wrong
series resistance. Mass was still conserved (fluxes telescope whatever the face value is); the *profile*
was wrong.

## Decision

Use the series resistance of the two half-cells:

    D_face = D₁·D₂ / (w·D₂ + (1 − w)·D₁),   w = Δx₁/(Δx₁ + Δx₂)

For `Δx₁ = Δx₂` this is the plain harmonic mean; for `D₁ = D₂` it is `D`. The seal gains one test: the
two-layer steady state on a grid whose cell width jumps where `D` does.

## Consequences

- `+` The contract's claim is now true as written, and tested as written.
- `+` No consumer moves: everything in `steel/` that has a varying `D` uses `uniform_grid`, where the
  weights are ½. Existing results agree to round-off (one rounding order, ~1e-16 relative), so this is a
  correction *under* v1.1, not a new version of the surface.
- `−` Uniform-grid results are equal to round-off rather than bit-for-bit. Every seal and golden test
  passes unchanged.

## Alternatives considered

- **Narrow the contract** ("exact on uniform grids") — rejected: the correct formula is one line, and
  meshing a thin layer finely is the reason to have non-uniform grids at all.
- **Branch on `dx[i] == dx[i+1]`** to keep bit-identity — rejected: two code paths to preserve the last bit.
