"""Residual stress & distortion on quench — the solid-mechanics axis (Steel Phase 6f / §11 Option-#2).

Every phase up to here answered *what the steel becomes* (microstructure, hardness, yield, DBTT).
This module answers a different question — *what the quench does to the part*: the **residual stress**
locked into a section by a quench, and the quench-crack / distortion risk that follows. It is the one
genuinely new modelling axis left on the §11 menu, the first to introduce **solid mechanics**, and the
piece that makes the §17 martempering distortion story *quantitative in stress* instead of a thermal proxy.

Why a quench leaves stress behind (the mechanism)
-------------------------------------------------
A quench drives two stress-free ("eigen") strains that vary through the section because temperature and
phase vary through the section:

1. **Thermal contraction** ``ε_th = α·(T − T_ref)`` — the surface cools (contracts) before the core.
2. **Transformation dilatation** ``ε_tr·f_M`` — austenite (FCC, dense) shearing to martensite (BCT)
   *expands* ~1.5 % linear; the surface reaches ``Mₛ`` and expands while the core is still austenite.

Neither strain alone leaves residual stress: if the part ends uniform in temperature and phase the
eigenstrain is uniform and a purely elastic body relaxes to zero. **Residual stress is path-dependent** —
it is locked in by *plastic yielding while the steel is hot and soft*. That is why this is genuinely
solid mechanics and not an elastic misfit calculation: the model must march the quench incrementally and
let fibres yield (temperature-dependent yield strength), so the order in which regions contract and
transform is permanently recorded.

The two competing residual-stress signs (the headline teeth)
------------------------------------------------------------
* **Thermal alone** (or transformation suppressed): the surface contracts first and is stretched by the
  hot core, the hot core yields in compression, then on final equalisation the plastically-shortened core
  pulls the surface into **compression** (core tension). Surface compression — *benign*, even beneficial.
* **With transformation** (a through-hardening quench): the surface transforms (expands) first and is
  locked in compression, then the **core transforms last** and its late expansion stretches the now-hard
  martensitic surface into **tension** (core compression). Surface tension — the **quench-crack-prone**
  state. The transformation dilatation *flips the sign*.

So the same steel and quench give opposite surface signs depending on whether transformation is active —
the cleanest demonstration of the mechanism (and the way to show *both* signs, since both anchored atlas
steels are through-hardeners: see :func:`quench_residual_stress` with ``transform=True``/``False``).

The mechanical model (1-D plate, equibiaxial, perfectly plastic)
----------------------------------------------------------------
A planar slab of full thickness ``2·half_thickness`` cooled symmetrically on both faces — exactly the
geometry :func:`steel.martemper.slab_thermal_history` already marches on the **frozen heat engine**
(:mod:`engines.diffusion`). For an infinite plate with traction-free faces the through-thickness stress
is zero and the in-plane stress is **equibiaxial** ``σ(x) = σ_yy = σ_zz``; by compatibility every fibre
shares one membrane strain ``ε*`` (the plate stays flat, symmetric ⇒ no bending), and equilibrium is the
single condition **∫σ dx = 0** (zero net in-plane force). The elastic law for the equibiaxial state is

    σ(x) = E(T)/(1 − ν) · ε_el(x),     ε_el = ε* − ε_free − ε_pl,

and von Mises yield for equibiaxial stress is simply ``|σ| ≤ σ_Y(T)``. Each time step is a standard
return-map: form the elastic-trial stress, clip it to ``±σ_Y`` (the excess becoming plastic strain),
and solve ``∫σ dx = 0`` for ``ε*`` (the clipped stress is monotone and piecewise-linear in ``ε*`` ⇒ an
exact breakpoint solve). The residual field is the stress at the final uniform-temperature state — non-zero because the **plastic strain** left
behind is non-uniform, and self-equilibrated (``∫σ dx = 0``) by construction (the free conservation leg).

Cited vs representative (the discipline — no number fitted to a stress measurement)
-----------------------------------------------------------------------------------
* **CITED** — the martensite/austenite **lattice parameters** that set the transformation dilatation
  (Roberts' Fe–C relations, :func:`transformation_dilatation`); the **Eurocode 3** elevated-
  temperature reduction factors for steel modulus ``E(T)`` and yield ``σ_Y(T)`` (the standard cited
  elevated-T property curves, :func:`youngs_modulus` / :func:`yield_strength`); Andrews ``Mₛ`` and
  Koistinen–Marburger (inherited); the frozen conduction solver and ``ρ, c_p, k`` (inherited).
* **REPRESENTATIVE** — ``ν = 0.30``, the room-temperature base modulus ``E₂₀ = 210 GPa``, the
  representative yield base ``σ_Y,20`` and the mean thermal-expansion ``α`` (same status as ``ρ, c_p, k``).
* **NOT FITTED** — nothing here is calibrated to a residual-stress dataset. The **absolute** stress
  magnitude scales with the representative yield base and ``α`` (a named scope edge); the **teeth are
  structural** — the surface-sign reversal (transformation ON vs OFF), self-equilibrium to machine
  precision, peak ``|σ|`` of order the yield, and martemper < direct-quench surface tension — none of
  which depend on the exact property values. This is the same "read the shape, not the absolute number"
  stance as §14/§16/§17.

Named scope edges (each a real limit, not hidden)
-------------------------------------------------
* **No transformation plasticity (TRIP / Greenwood–Johnson).** The dominant *secondary* mechanism —
  enhanced plastic flow under stress *during* transformation (Leblond) — is a whole second model and is
  **not** included. It would raise the locked-in stresses; the signs and rankings are unaffected. The
  #1 deferred refinement.
* **Through-hardening (martensitic) only.** Every cell is taken to martensite by Koistinen–Marburger on
  its own thermal history — i.e. a *through-hardening* section (the anchored 1080-thin / 4340 case). The
  hardenability-limited case (a slow core forming pearlite/bainite with a *different*, smaller dilatation)
  is **not** modelled — the diffusional-product misfit is a deferred edge. (This is why the route
  comparison is honest: both routes through-harden, so the difference is the *timing*, not the product.)
* **One-way coupling, no latent-heat feedback.** Mechanical dissipation does not reheat the part, and the
  transformation latent heat is not fed back into the frozen thermal solve (it would slightly slow the
  near-``Mₛ`` cooling). Standard one-way thermo-mechanical staggering.
* **Elastic–perfectly-plastic, single σ_Y(T).** No strain hardening, no creep, and yield is *not* phase-
  split (the much harder martensite is not given a separate high yield) — so the surface-tension peak is
  capped at the representative ``σ_Y,20`` rather than the martensite strength. A representative magnitude.
* **Absolute magnitude is property-sensitive.** Scales with ``σ_Y,20``, ``α`` and the cited dilatation;
  the model targets signs / rankings / orders, not a specific published stress profile (geometry- and
  heat-transfer-specific — the named fitting trap, avoided).

Units: lengths m, temperatures °C, time s, stress Pa (reported MPa via the ``*_MPa`` helpers), strains
dimensionless. Compositions wt%, fractions in [0, 1] — matching :mod:`kinetics` / :mod:`martemper`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from engines.diffusion import uniform_grid

from . import cooling
from .austemper import ATLAS_STEELS
from .kinetics import KM_ALPHA, andrews_Ms
from .martemper import SlabHistory, slab_thermal_history

# --------------------------------------------------------------------------- #
# 1. Representative mechanical / thermal constants (cited where it matters)
# --------------------------------------------------------------------------- #
POISSON = 0.30                  # Poisson's ratio ν (standard for steel; constant)
E_REF_20C = 210.0e9             # room-temperature Young's modulus E₂₀ (Pa) — standard
SIGMA_Y_REF_20C = 400.0e6       # representative room-temperature yield base σ_Y,20 (Pa)
# Representative room-temperature yield of *as-quenched* (untempered) martensite — the hard surface phase.
# Used ONLY by the optional ``phase_split_yield`` path (see :func:`quench_residual_stress`): the default
# single-yield solve keeps capping every cell at ``SIGMA_Y_REF_20C`` (the named scope edge in the module
# docstring). Untempered martensite genuinely yields ~1200–1800 MPa (≈ 3.3·HV with HV ~ 600–800); 1.5 GPa
# is a representative figure (magnitude is property-sensitive — the same named edge as σ_Y,20). When the
# hard surface can *hold* tension without yielding, the soft austenite core still yields to *generate* the
# eigenstrain mismatch — so the surface tension is no longer clipped at 400 MPa but at the martensite yield.
SIGMA_Y_MARTENSITE_20C = 1500.0e6
ALPHA_THERMAL = 1.5e-5          # representative mean linear thermal-expansion coefficient (1/K)
T_REF_STRAIN = 25.0             # reference T for thermal strain (°C) — immaterial to σ (absorbed by ε*)

# Eurocode 3 Part 1-2 elevated-temperature reduction factors for carbon steel (Table 3.1): the
# standard *cited* temperature dependence of the Young's modulus (k_E) and effective yield (k_y).
# Used as the multiplicative T-shape on the representative room-T bases above — so the *temperature
# dependence* is cited, not invented, and only the room-T magnitudes are representative.
_EC3_T = np.array([20.0, 100.0, 200.0, 300.0, 400.0, 500.0, 600.0,
                   700.0, 800.0, 900.0, 1000.0, 1100.0, 1200.0])
_EC3_KE = np.array([1.000, 1.000, 0.900, 0.800, 0.700, 0.600, 0.310,
                    0.130, 0.090, 0.0675, 0.0450, 0.0225, 0.000])
_EC3_KY = np.array([1.000, 1.000, 1.000, 1.000, 1.000, 0.780, 0.470,
                    0.230, 0.110, 0.060, 0.040, 0.020, 0.000])


def youngs_modulus(T: float | np.ndarray) -> float | np.ndarray:
    """Young's modulus ``E(T)`` (Pa) — ``E₂₀`` scaled by the cited Eurocode-3 reduction factor ``k_E(T)``.

    Monotonically decreasing in ``T`` (steel softens when hot): ``E₂₀ = 210 GPa`` at room temperature,
    falling to ~30 % near 600 °C and a small residual at the austenitizing temperature. ``T`` in °C may
    be a scalar or array; values outside the tabulated 20–1200 °C range are clamped to the end factors.
    """
    k = np.interp(np.asarray(T, dtype=float), _EC3_T, _EC3_KE)
    out = E_REF_20C * k
    return float(out) if out.ndim == 0 else out


def yield_strength(T: float | np.ndarray) -> float | np.ndarray:
    """Yield strength ``σ_Y(T)`` (Pa) — ``σ_Y,20`` scaled by the cited Eurocode-3 factor ``k_y(T)``.

    The temperature-dependent flow stress that governs how much the section yields *while hot* (the
    plastic lock-in that creates residual stress). Full ``σ_Y,20`` up to ~400 °C, then dropping steeply
    (hot austenite is soft). ``T`` in °C, scalar or array; clamped outside 20–1200 °C. **Single yield
    for all phases** — the harder martensite is not given a separate value (a named scope edge), so the
    locked surface tension is capped at the representative ``σ_Y,20``.
    """
    k = np.interp(np.asarray(T, dtype=float), _EC3_T, _EC3_KY)
    out = SIGMA_Y_REF_20C * k
    return float(out) if out.ndim == 0 else out


# --------------------------------------------------------------------------- #
# 2. Transformation dilatation from cited lattice parameters
# --------------------------------------------------------------------------- #
# Lattice-parameter relations (Å, wt% C), all from Roberts (Trans. AIME 197 (1953) 203). Austenite FCC
# (4 atoms/cell): a_γ = 3.555 + 0.044·C (as quoted by Self et al., Ultramicroscopy 6 (1981) 29).
# Martensite BCT (2 atoms/cell): a = 2.867 − 0.013·C, c = 2.867 + 0.116·C (as quoted by Hutchinson et
# al., ISIJ Int. 64 (2024) 176, there in nm: 0.2867 − 0.0013·C, 0.2867 + 0.0116·C). The γ→α′ *volume*
# change is V_α′/V_γ − 1 with V_γ = a_γ³/4, V_α′ = a²c/2; the **linear** transformation strain is ⅓ of it.
# UNIT TRAP: the nm slopes are ten times smaller than the Å ones. Until 2026-12 this block carried
# c = 2.8664 + 0.0116·C *in Å* (tetragonality ten times too weak), which made the expansion collapse to
# ~1.8 % by volume at 1 %C where the measured figure is ~4 %. The absolute dilatation remains
# source-sensitive in the last ~0.5 % (a named edge: it is a small difference of large volumes).
_A_GAMMA_0 = 3.555
_A_GAMMA_C = 0.044
_A_MART_0 = 2.867
_A_MART_C = -0.013
_C_MART_0 = 2.867
_C_MART_C = 0.116


def volume_change_gamma_to_martensite(C: float) -> float:
    """Relative **volume** change ``ΔV/V`` for austenite → martensite at carbon ``C`` (wt%).

    From the cited lattice parameters: ``V_γ = a_γ³/4`` (FCC) and ``V_α′ = a²c/2`` (BCT). Positive (the
    transformation expands); decreases with carbon (austenite expands with C faster than martensite),
    but only gently: ~4.8 % at low carbon to ~4.4 % near the eutectoid, within ~0.3 % of the handbook
    line ``4.64 − 0.53·C`` (%). High-carbon martensite does **not** stop expanding.
    """
    a_g = _A_GAMMA_0 + _A_GAMMA_C * C
    a_m = _A_MART_0 + _A_MART_C * C
    c_m = _C_MART_0 + _C_MART_C * C
    V_gamma = a_g**3 / 4.0
    V_mart = a_m**2 * c_m / 2.0
    return V_mart / V_gamma - 1.0


def transformation_dilatation(C: float) -> float:
    """**Linear** transformation strain ``ε_tr = ⅓·ΔV/V`` for γ → martensite at carbon ``C`` (wt%).

    The isotropic linear eigenstrain a fully-martensitic cell carries relative to austenite — the
    quantity multiplied by the local Koistinen–Marburger martensite fraction in the eigenstrain field.
    ~1.5 % for both anchored steels; the source of the surface-tension sign flip.
    """
    return volume_change_gamma_to_martensite(C) / 3.0


# --------------------------------------------------------------------------- #
# 3. The incremental elastic–perfectly-plastic membrane solve
# --------------------------------------------------------------------------- #
def _solve_membrane_strain(
    M: np.ndarray, a: np.ndarray, sigma_Y: np.ndarray, n_polish: int = 2
) -> tuple[np.ndarray, float]:
    """Find the membrane strain ``ε*`` enforcing ``mean(σ) = 0`` for clipped trial stress, and return ``σ``.

    Per cell the elastic-trial stress is ``σ_trial = M·(ε* − a)`` with ``a = ε_free + ε_pl`` (the part of
    the total strain already spent on eigenstrain + accumulated plastic strain), and the actual stress is
    the von-Mises clip ``σ = clip(σ_trial, ±σ_Y)``. Uniform cells make ``∫σ dx = 0`` equivalent to
    ``Σσ = 0``. Returns ``(σ, ε*)``.

    ``g(ε*) = Σσ`` is continuous, non-decreasing and **piecewise-linear**: cell ``j`` sits at ``−σ_Y,j``
    below ``a_j − σ_Y,j/M_j``, at ``+σ_Y,j`` above ``a_j + σ_Y,j/M_j``, and contributes slope ``M_j`` in
    between. So the root is found *exactly* — sort the ``2n`` breakpoints, accumulate the slope across
    them, evaluate ``g`` at every breakpoint by cumulative sum, locate the segment where it crosses zero,
    and solve that segment's line. Two Newton steps on the unclipped cells then polish the cumulative-sum
    round-off to machine precision. This replaces the original 80-iteration bisection (identical result to
    ~1e-16 relative — checked cell-by-cell against it — at ~10× less time per step, which is the whole
    cost of the 8000-step march).
    """
    half = sigma_Y / M
    b = np.concatenate((a - half, a + half))            # breakpoints: leave the −σ_Y clip / enter the +σ_Y clip
    ds = np.concatenate((M, -M))                        # slope change of g at each breakpoint
    order = np.argsort(b, kind="stable")
    b = b[order]
    S = np.cumsum(ds[order])                            # slope of g on (b[i], b[i+1])
    g = np.empty_like(b)
    g[0] = -sigma_Y.sum()                               # every cell at its compressive clip
    g[1:] = g[0] + np.cumsum(S[:-1] * np.diff(b))
    k = int(np.searchsorted(g, 0.0))                    # first breakpoint with g ≥ 0 (g[-1] = +Σσ_Y > 0)
    if k == 0:
        eps_star = float(b[0])
    else:
        slope = S[k - 1]
        eps_star = float(b[k - 1] - g[k - 1] / slope) if slope > 0.0 else float(b[k - 1])
    for _ in range(n_polish):                           # Newton on the exact g: removes cumsum round-off
        trial = M * (eps_star - a)
        slope = float(M[np.abs(trial) < sigma_Y].sum())
        if slope <= 0.0:
            break
        eps_star -= float(np.clip(trial, -sigma_Y, sigma_Y).sum()) / slope
    sigma = np.clip(M * (eps_star - a), -sigma_Y, sigma_Y)
    return sigma, eps_star


@dataclass(frozen=True)
class ResidualStressField:
    """The residual-stress solution for a quenched plate — the room-temperature locked-in profile.

    ``x`` are cell-centre depths from the centreline (m, ``0`` = core, ``half_thickness`` = surface);
    ``sigma`` is the final in-plane residual stress profile (Pa, tensile +); ``sigma_history`` the full
    ``(n_t, n_cells)`` stress field through the quench (for the figure/animation). ``surface_stress`` /
    ``center_stress`` are the surface and core residuals (Pa); ``peak_tension`` / ``peak_compression`` the
    profile extremes. ``mean_stress`` is the self-equilibrium residual (``∫σ dx`` ÷ thickness — ``≈ 0`` to
    machine precision, the conservation leg). ``transform`` records whether the transformation dilatation
    was active (the ON/OFF toggle); ``phase_split`` whether the yield was phase-dependent (hard martensite
    surface / soft austenite core — the path that lifts the σ_Y,20 surface-tension cap, used by the
    fracture coupling); ``route`` the quench path; ``slab`` the underlying thermal history.
    """

    steel: str
    route: str
    transform: bool
    phase_split: bool
    half_thickness: float
    Ms: float
    x: np.ndarray
    sigma: np.ndarray
    sigma_history: np.ndarray
    surface_stress: float
    center_stress: float
    peak_tension: float
    peak_compression: float
    mean_stress: float
    slab: SlabHistory

    @property
    def surface_MPa(self) -> float:
        """Surface residual stress in MPa (tensile +) — the quench-crack-risk number."""
        return self.surface_stress / 1.0e6

    @property
    def center_MPa(self) -> float:
        """Core (centreline) residual stress in MPa (tensile +)."""
        return self.center_stress / 1.0e6

    @property
    def crack_risk(self) -> bool:
        """Whether the surface ends in **tension** — the quench-crack-prone state (transformation sign)."""
        return self.surface_stress > 0.0

    def sigma_MPa(self) -> np.ndarray:
        """The residual profile in MPa (tensile +)."""
        return self.sigma / 1.0e6


def quench_residual_stress(
    steel: str,
    half_thickness: float,
    route: str = "direct",
    transform: bool = True,
    phase_split_yield: bool = False,
    T0: float = 850.0,
    T_bath: float | None = None,
    t_hold: float | None = None,
    h_quench: float = cooling.H_WATER,
    h_slow: float = cooling.H_AIR,
    T_env: float = 25.0,
    n_cells: int = 120,
    n_t: int = 8000,
) -> ResidualStressField:
    """Residual stress locked into a quenched plate of a named atlas steel — the solid-mechanics solve.

    Marches :func:`steel.martemper.slab_thermal_history` for the through-thickness temperature field
    ``T(x, t)`` (``route="direct"`` = single-stage water quench; ``route="martemper"`` = quench into a
    bath ``Mₛ + 20`` °C, hold, slow-cool), then advances the incremental elastic–perfectly-plastic
    equibiaxial-plate mechanics on it: at each step the eigenstrain (thermal contraction + the
    Koistinen–Marburger martensite dilatation, the latter only if ``transform=True``) drives a
    return-mapped membrane solve enforcing ``∫σ dx = 0``. The returned ``sigma`` is the residual at the
    final uniform-temperature state.

    Set ``transform=False`` for the **thermal-only** reference (no transformation dilatation) — paired
    with the default ``transform=True`` it exhibits the surface-sign reversal (compression → tension)
    that is the model's headline tooth. ``steel`` must be an anchored atlas steel
    (:data:`~steel.austemper.ATLAS_STEELS`); ``route`` one of ``"direct"`` / ``"martemper"``.

    ``phase_split_yield`` (default ``False``) lifts the module's named **single-yield scope edge**: instead
    of capping every cell at ``SIGMA_Y_REF_20C``, the local yield is interpolated between the soft austenite
    base (``SIGMA_Y_REF_20C``) and the hard as-quenched-martensite base (:data:`SIGMA_Y_MARTENSITE_20C`) by
    the local martensite fraction ``f_M`` — the standard quench-residual-FEM treatment. The soft hot core
    still yields to *generate* the eigenstrain mismatch, but the hard transformed surface can now *hold*
    far higher tension without yielding, so the surface tension is no longer clipped near 400 MPa. This is
    the path the :mod:`steel.fracture` coupling consumes (it needs the physical, martensite-bounded surface
    tension to drive the fracture gate); the default ``False`` leaves every existing residual result — and
    its teeth — unchanged.
    """
    if steel not in ATLAS_STEELS:
        raise ValueError(f"no atlas anchor for steel {steel!r} — anchored: {sorted(ATLAS_STEELS)}")
    if route not in ("direct", "martemper"):
        raise ValueError(f"route must be 'direct' or 'martemper', got {route!r}")

    s = ATLAS_STEELS[steel]
    C = s.comp["C"]
    Ms = andrews_Ms(**s.comp)
    eps_tr = transformation_dilatation(C)

    if T_bath is None:
        T_bath = Ms + 20.0
    if route == "martemper" and t_hold is None:
        # A generous equalisation hold (several conduction times) — the §17 default.
        alpha = cooling.K_STEEL / (cooling.RHO_STEEL * cooling.CP_STEEL)
        t_hold = 6.0 * half_thickness**2 / alpha

    slab = slab_thermal_history(
        half_thickness, T0, h_quench, T_bath,
        t_hold=(t_hold if route == "martemper" else None),
        h_slow=h_slow, T_env=T_env, n_cells=n_cells, n_t=n_t,
    )

    T = slab.T                                  # (n_t+1, n_cells), col 0 = centre, col -1 = surface
    n_steps = T.shape[0]

    # Koistinen–Marburger martensite fraction is athermal & irreversible → set by the *deepest*
    # undercooling reached so far: f_M(x, t) = KM(running-min T(x, ·≤t), Ms). Vectorised over the field.
    T_min = np.minimum.accumulate(T, axis=0)
    if transform:
        under = np.clip(Ms - T_min, 0.0, None)
        f_M = 1.0 - np.exp(-KM_ALPHA * under)    # vectorised kinetics.koistinen_marburger over the field
    else:
        f_M = np.zeros_like(T)

    eps_free = ALPHA_THERMAL * (T - T_REF_STRAIN) + eps_tr * f_M

    # The temperature-only material fields are computed once over the whole (n_t, n_cells) history —
    # only the plastic strain couples the steps, so the march below carries just the return-map.
    M_field = youngs_modulus(T) / (1.0 - POISSON)          # equibiaxial stiffness E/(1−ν)
    if phase_split_yield:
        # Phase-dependent yield base: soft austenite (generates the mismatch) → hard martensite (holds
        # the tension), blended by the local martensite fraction, then softened by the cited k_y(T).
        base = SIGMA_Y_REF_20C * (1.0 - f_M) + SIGMA_Y_MARTENSITE_20C * f_M
        sigma_Y_field = base * np.interp(T, _EC3_T, _EC3_KY)
    else:
        sigma_Y_field = yield_strength(T)

    eps_pl = np.zeros(T.shape[1])
    sigma_history = np.empty_like(T)
    sigma_history[0] = 0.0                       # uniform T0, no transformation, no plastic strain → σ=0
    for i in range(1, n_steps):
        M = M_field[i]
        sigma_Y = sigma_Y_field[i]
        a = eps_free[i] + eps_pl                          # strain already spent (eigen + plastic)
        # Return-map: solve ε* for equilibrium with the clipped (yield-capped) stress, then read the
        # plastic increment as the clipped overflow. On elastic cells σ_trial = σ ⇒ no plastic increment;
        # on yielded cells the excess (σ_trial − ±σ_Y)/M is absorbed into ε_pl.
        sigma, eps_star = _solve_membrane_strain(M, a, sigma_Y)
        sigma_trial = M * (eps_star - a)
        eps_pl = eps_pl + (sigma_trial - sigma) / M
        sigma_history[i] = sigma

    sigma_final = sigma_history[-1]
    return ResidualStressField(
        steel=steel, route=route, transform=transform, phase_split=phase_split_yield,
        half_thickness=half_thickness, Ms=Ms,
        x=uniform_grid(half_thickness, n_cells).centers,  # cell-centre depths (0 = core)
        sigma=sigma_final,
        sigma_history=sigma_history,
        surface_stress=float(sigma_final[-1]),
        center_stress=float(sigma_final[0]),
        peak_tension=float(sigma_final.max()),
        peak_compression=float(sigma_final.min()),
        mean_stress=float(sigma_final.mean()),
        slab=slab,
    )


# --------------------------------------------------------------------------- #
# 4. The route comparison — making the §17 distortion story quantitative in stress
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class ResidualComparison:
    """Direct-quench vs martemper residual stress for one slab — the §17 payoff, now in stress.

    ``surface_direct`` / ``surface_martemper`` are the surface residual stresses (Pa, tensile +) of the
    two routes; ``reduction`` the factor by which martempering shrinks the surface tension's magnitude
    (the quantitative quench-crack benefit). The §17 ``DistortionComparison`` read a surface−centre
    *temperature* gradient as a distortion *proxy*; this reads the actual residual *stress* the gradient
    produces. The two :class:`ResidualStressField` objects carry the full profiles for the figure.
    """

    steel: str
    half_thickness: float
    Ms: float
    surface_direct: float
    surface_martemper: float
    reduction: float
    direct: ResidualStressField
    martemper: ResidualStressField

    @property
    def surface_direct_MPa(self) -> float:
        """Direct-quench surface residual stress (MPa, tensile +)."""
        return self.surface_direct / 1.0e6

    @property
    def surface_martemper_MPa(self) -> float:
        """Martemper surface residual stress (MPa, tensile +)."""
        return self.surface_martemper / 1.0e6


def residual_comparison(
    steel: str,
    half_thickness: float,
    T0: float = 850.0,
    h_quench: float = cooling.H_WATER,
    h_slow: float = cooling.H_AIR,
    T_env: float = 25.0,
    n_cells: int = 120,
    n_t: int = 8000,
) -> ResidualComparison:
    """Compare the residual stress of a direct quench and a martemper of the same atlas-steel slab.

    Runs :func:`quench_residual_stress` twice (``route="direct"`` and ``route="martemper"``, both with
    transformation active) and reads the surface residual of each. Martempering equalises the section
    below the nose and takes it through ``Mₛ`` slowly and near-uniformly, so the surface transforms
    almost in step with the core — far less of the late-core-expansion that stretches a direct-quenched
    surface into tension. The ``reduction`` factor is the quantitative, stress-based statement of the
    §17 distortion benefit (which measured only the thermal gradient proxy).
    """
    direct = quench_residual_stress(
        steel, half_thickness, route="direct", transform=True,
        T0=T0, h_quench=h_quench, h_slow=h_slow, T_env=T_env, n_cells=n_cells, n_t=n_t,
    )
    marte = quench_residual_stress(
        steel, half_thickness, route="martemper", transform=True,
        T0=T0, h_quench=h_quench, h_slow=h_slow, T_env=T_env, n_cells=n_cells, n_t=n_t,
    )
    s_d = direct.surface_stress
    s_m = marte.surface_stress
    reduction = abs(s_d) / abs(s_m) if s_m != 0.0 else float("inf")
    return ResidualComparison(
        steel=steel, half_thickness=half_thickness, Ms=direct.Ms,
        surface_direct=s_d, surface_martemper=s_m, reduction=reduction,
        direct=direct, martemper=marte,
    )
