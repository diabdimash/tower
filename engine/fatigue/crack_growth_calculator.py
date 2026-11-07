# engine/fatigue/crack_growth_calculator.py
"""
Crack growth calculation engine.

Implements the core fCrackGrow6 algorithm from MATLAB:
- Cycle-by-cycle crack growth using Paris law
- FAD assessment using STATIC design stresses (Pm0, Pb0)
- Geometry limit checking
- History recording

===============================================================================
MATLAB SOURCE FILES:
    fCrackGrow6.m       - Main crack growth loop
    evalFlawSize3.m     - K and FAD coordinate calculation
    getCrackGrowthParam.m - Paris law parameters
    checkCrackDimLimits.m - Geometry limit checks
===============================================================================

CRITICAL MATLAB PARITY NOTES:
1. FAD check uses STATIC design stresses (Pm0=444 MPa, Pb0=0) - NOT histogram stresses
   MATLAB: [Kri, Lri, Kr, Lr, P] = evalFlawSize3(...) where Kr=Krilim, Lr=Lrilim
   MATLAB: in = inpolygon(Lr, Kr, ...) checks the LIMIT values
   
2. km = 1.1 hardcoded (MATLAB d1d.m always returns 1.1)

3. Mk factors:
   - EXTERNAL/INTERNAL: calculated by m1112
   - EMBEDDED/EMBEDDED_PLATE/PLATE: all Mk = 1.0 (overridden in evalFlawSize3.m)

4. EMBEDDED vs EMBEDDED_PLATE differences (CRITICAL!):
   - EMBEDDED: a grows at 2×, p updates, ref stress uses a/2
   - EMBEDDED_PLATE: a grows at 1×, no p update, ref stress uses full a

5. Paris law threshold: dK < dK_0 (strict <, not <=)

6. Units: K in MPa*sqrt(m)m throughout (NOT converted to MPa*sqrt(m))
"""

import numpy as np
import math
from dataclasses import dataclass, field
from typing import Optional, List, Tuple, Callable
from datetime import datetime
import logging

from engine.fatigue.types import (
    PipeGeometry, MaterialProperties, SCFValues, WeldGeometry,
    ParisLawParams, InitialCrack, LoadingCondition, FatigueHistogram,
    AnalysisControl, CrackLocation, WeldType, FailureMode,
    CrackState, CrackGrowthHistory, CrackGrowthResult, FADCurve,
    BS7910Version,
)
from .bs7910 import (
    calculate_fad_curve,
    FADCalculator,
)
from .bs7910.stress_intensity import calculate_stress_intensity, SIFResult
from .bs7910.reference_stress import calculate_reference_stress
from .bs7910.weld_factors import calculate_weld_Mk_factors
from .bs7910.geometry_limits import check_geometry_limits

logger = logging.getLogger(__name__)


# ===============================================================================
# CONSTANTS (from MATLAB UnstableFractureInputData.m)
# ===============================================================================

# MATLAB d1d.m: km = 1.1 (hardcoded, formula calculated but ignored)
KM_MISALIGNMENT = 1.1

# MATLAB fCrackGrow6.m line 151: if nHistLoops * Blocks > 5000
MAX_HISTOGRAM_LOOPS = 5000

# MATLAB fCrackGrow6.m line 85: if accumLife < 60
DEFAULT_MAX_YEARS = 60


@dataclass
class CrackGrowthInput:
    """Complete input for crack growth calculation."""
    joint_id: str
    
    # Geometry
    geometry: PipeGeometry
    weld_geometry: WeldGeometry
    
    # Material (selected based on weld type)
    material: MaterialProperties
    
    # SCF (selected based on weld type)
    scf: SCFValues
    
    # Crack definition
    initial_crack: InitialCrack
    crack_location: CrackLocation
    weld_type: WeldType
    
    # Loading - used for Pm0/Pb0 reference
    loading: LoadingCondition
    histogram: FatigueHistogram
    
    # Paris law
    paris_law: ParisLawParams

    # Control
    control: AnalysisControl


class CrackGrowthCalculator:
    """
    Core crack growth calculator matching MATLAB fCrackGrow6.m.
    
    ===========================================================================
    ALGORITHM (from MATLAB fCrackGrow6.m):
    
    while in (stable)
        if accumLife < 60
            for icrem = 1:Increments           % OUTER loop
                for iN = 1:nRows               % INNER loop (histogram bins)
                    Pm = loadHisto(iN,1)
                    Pb0 = loadHisto(iN,2)
                    
                    % Get K and FAD coordinates
                    [Kri, Lri, Kr, Lr, P] = evalFlawSize3(...)
                    
                    % FAD check uses Kr, Lr (= Krilim, Lrilim from Pm0, Pb0)
                    in = inpolygon(Lr, Kr, pGon(:,1), pGon(:,2))
                    
                    % Geometry check
                    [limitFlag, errMsg] = checkCrackDimLimits(...)
                    
                    if in
                        % Paris law
                        dK90 = P.K90; dK0 = P.K0;
                        if dK90 < dK_0: dadN = 0
                        elseif dK90 <= dK(2): dadN = C(1)*dK90^m(1)
                        else: dadN = C(2)*dK90^m(2)
                        
                        % Grow crack
                        if EMBEDDED: a = a + 2*dadN*dN
                        else: a = a + dadN*dN
                        twoC = twoC + 2*dcdN*dN
                        
                        % EMBEDDED only: update p
                        if EMBEDDED: p = p - dadN*dN
                    end
                end
            end
        else
            in = 0
        end
        nHistLoops = nHistLoops + 1
        if nHistLoops * Blocks > 5000: in = 0
    end
    ===========================================================================
    """
    
    def __init__(self, inputs: CrackGrowthInput):
        """Initialize calculator with inputs."""
        self.inputs = inputs
        self.joint_id = inputs.joint_id
        
        logger.debug(f"DEBUG INIT: crack_location={inputs.crack_location}")
        logger.debug(f"DEBUG INIT: crack_location.value={inputs.crack_location.value}")
        # =======================================================================
        # GEOMETRY (from MATLAB Inp structure)
        # =======================================================================
        self.B = inputs.geometry.wall_thickness_mm      # Inp.B
        self.ri = inputs.geometry.inner_radius_mm       # Inp.ri
        self.ro = inputs.geometry.outer_radius_mm       # Inp.ro
        self.W = inputs.geometry.width_mm               # Inp.W (mid-wall circumference)
        
        # =======================================================================
        # MATERIAL (from MATLAB Inp structure, selected by weld type)
        # =======================================================================
        self.sigma_y = inputs.material.yield_strength_mpa   # Inp.Y
        self.sigma_u = inputs.material.ultimate_strength_mpa # Inp.U
        self.E = inputs.material.elastic_modulus_mpa         # Inp.E
        self.nu = inputs.material.poisson_ratio              # Inp.poisson
        
        # Kmat in MPa*sqrt(m)m (MATLAB: Inp.Kc)
        # NOTE: MATLAB uses Kc directly, no unit conversion in evalFlawSize3
        self.Kmat_mpa_sqrt_mm = inputs.material.kmat_mpa_sqrt_mm
        self.Kmat_mpa_sqrt_m = inputs.material.kmat_mpa_sqrt_m
        
        design_yield_for_pm0 = 555.0  # MPa - MUST match MATLAB's value
        self.Pm0 = inputs.loading.get_Pm0()      
        self.Pb0 = inputs.loading.get_Pb0()      
        self.km = inputs.loading.km_misalignment
        
        logger.info(f"Static FAD design stresses: Pm0={self.Pm0:.1f} MPa, Pb0={self.Pb0:.1f} MPa")
        
        self.ktm = inputs.scf.ktm   # SCF(2) - membrane stress intensity
        self.ktb = inputs.scf.ktb   # SCF(3) - bending stress intensity
        self.ksr = inputs.scf.ksr   # SCF(1) - reference stress
        
        # =======================================================================
        # WELD GEOMETRY (from MATLAB Inp.L, Inp.wHiLow)
        # =======================================================================
        self.L = inputs.weld_geometry.attachment_length_mm  # Inp.L
        self.e = inputs.weld_geometry.hi_low_mm             # Inp.wHiLow
        
        # =======================================================================
        # CRACK LOCATION (from MATLAB crackType)
        # =======================================================================
        self.crack_location = inputs.crack_location
        self.weld_type = inputs.weld_type
        
        # =======================================================================
        # MISALIGNMENT km = 1.1 (HARDCODED per MATLAB d1d.m)
        # MATLAB d1d.m line 25: km = 1.1; %from 2h report
        # The formula is calculated but IGNORED
        # =======================================================================
        # self.km = inputs.km_misalignment if inputs.km_misalignment is not None else KM_DEFAULT
        
        # =======================================================================
        # PARIS LAW (from MATLAB getCrackGrowthParam.m)
        # fCrackGrow6.m line 63-66: C=Inp.C; m=Inp.m; dK=Inp.dK;
        # =======================================================================
        self.paris = inputs.paris_law
        
        logger.debug(f"Paris: C1={self.paris.C1}, m1={self.paris.m1}, "
               f"C2={self.paris.C2}, m2={self.paris.m2}, "
               f"threshold={self.paris.delta_K_th}, "
               f"transition={self.paris.delta_K_transition}")
        
        # =======================================================================
        # FAD CURVE (from MATLAB kLimit.m)
        # fCrackGrow6.m line 68: [FAD, Lrmax, ~, figFAD] = kLimit(Inp.Y, Inp.U, Inp.E, Inp.stdVer)
        # =======================================================================
        self.fad_calculator = FADCalculator(
            inputs.material, 
            inputs.control.bs7910_version
        )
        self.fad_curve = self.fad_calculator.calculate()
        self.Lr_max = self.fad_curve.Lr_max
        
        logger.debug(f"FAD: Lr_max={self.Lr_max:.3f}, Kmat={self.Kmat_mpa_sqrt_m:.1f} MPa*sqrt(m)")
        
        # =======================================================================
        # HISTOGRAM (from MATLAB loadHisto)
        # fCrackGrow6.m: loadHisto has 3 columns [Pm, Pb, N]
        # =======================================================================
        self.load_array = inputs.histogram.to_load_array()
        self.total_cycles_per_year = inputs.histogram.total_cycles  # Ntot
        self.n_bins = len(self.load_array)  # nRows
        
        logger.debug(f"HIGH STRESS BINS (Lr > 1.0 region):")
        for i in range(max(0, self.n_bins - 15), self.n_bins):
            Pm = self.load_array[i, 0]
            N = self.load_array[i, 2]
            est_Lr = (Pm * self.ksr) / self.sigma_y  # Rough approximation
            logger.debug(f"  Bin {i}: Pm={Pm:.4f} MPa, N={N:.0f}, est_Lr~{est_Lr:.3f}")
        # =======================================================================
        # CONTROL PARAMETERS (from MATLAB Inp.Block, Inp.Increment)
        # =======================================================================
        self.n_blocks = inputs.control.n_blocks         # Inp.Block (Blocks)
        self.n_increments = inputs.control.n_increments # Inp.Increment (Increments)
        self.max_years = inputs.control.max_years       # accumLife < 60 check
        self.store_history = inputs.control.store_history
        self.history_interval = inputs.control.history_interval
        
        # =======================================================================
        # STATE
        # =======================================================================
        self.history = CrackGrowthHistory() if self.store_history else None
        self._step_count = 0
    
    def run(self, progress_callback: Optional[Callable[[float, str], None]] = None) -> CrackGrowthResult:
        """
        Run the crack growth analysis.
        
        Implements MATLAB fCrackGrow6.m main loop with FULL PARITY.
        
        Returns:
            CrackGrowthResult with final crack state and history
        """
        started_at = datetime.now()
        
        logger.debug("\n========== PYTHON INPUT VALUES ==========")
        logger.debug("GEOMETRY:")
        logger.debug(f"  B (wall thickness) = {self.B:.6f} mm")
        logger.debug(f"  ri (inner radius) = {self.ri:.6f} mm")
        logger.debug(f"  ro (outer radius) = {self.ro:.6f} mm")
        logger.debug(f"  W (width) = {self.W:.6f} mm")
        logger.debug(f"  L (weld length) = {self.L:.6f} mm")
        logger.debug(f"  e (hi-low) = {self.e:.6f} mm")
        
        logger.debug("\nMATERIAL:")
        logger.debug(f"  sigma_y (yield) = {self.sigma_y:.6f} MPa")
        logger.debug(f"  sigma_u (ultimate) = {self.sigma_u:.6f} MPa")
        logger.debug(f"  E (modulus) = {self.E:.6f} MPa")
        logger.debug(f"  nu (poisson) = {self.nu:.6f}")
        logger.debug(f"  Kmat = {self.Kmat_mpa_sqrt_mm:.6f} MPa*sqrt(mm)")
        
        logger.debug("\nSCF:")
        logger.debug(f"  ktm = {self.ktm:.6f}")
        logger.debug(f"  ktb = {self.ktb:.6f}")
        logger.debug(f"  ksr = {self.ksr:.6f}")
        
        logger.debug("\nSTATIC DESIGN:")
        logger.debug(f"  Pm0 = {self.Pm0:.6f} MPa")
        logger.debug(f"  Pb0 = {self.Pb0:.6f} MPa")
        
        logger.debug("\nPARIS LAW:")
        logger.debug(f"  C1 = {self.paris.C1:.6e}")
        logger.debug(f"  C2 = {self.paris.C2:.6e}")
        logger.debug(f"  m1 = {self.paris.m1:.6f}")
        logger.debug(f"  m2 = {self.paris.m2:.6f}")
        logger.debug(f"  delta_K_th = {self.paris.delta_K_th:.6f}")
        logger.debug(f"  delta_K_transition = {self.paris.delta_K_transition:.6f}")
        
        logger.debug("\nCONTROL:")
        logger.debug(f"  n_blocks = {self.n_blocks}")
        logger.debug(f"  n_increments = {self.n_increments}")
        logger.debug(f"  max_years = {self.max_years}")
        
        logger.debug("\nCRACK:")
        logger.debug(f"  a0 = {self.inputs.initial_crack.depth_mm:.6f} mm")
        logger.debug(f"  c0 (half-length) = {self.inputs.initial_crack.half_length_mm:.6f} mm")
        logger.debug(f"  2c0 = {self.inputs.initial_crack.length_mm:.6f} mm")
        logger.debug(f"  p (embedment) = {self.inputs.initial_crack.embedment_mm:.6f} mm")
        logger.debug(f"  crack_location = {self.crack_location.value}")
        
        logger.debug("\nHISTOGRAM:")
        logger.debug(f"  Bins = {self.n_bins}")
        logger.debug(f"  Pm range = [{self.load_array[:, 0].min():.6f}, {self.load_array[:, 0].max():.6f}] MPa")
        logger.debug(f"  Pb range = [{self.load_array[:, 1].min():.6f}, {self.load_array[:, 1].max():.6f}] MPa")
        logger.debug(f"  Ntot = {self.total_cycles_per_year:.6e} cycles/year")
        logger.debug(f"  First bin: Pm={self.load_array[0, 0]:.6f}, Pb={self.load_array[0, 1]:.6f}, N={self.load_array[0, 2]:.0f}")
        logger.debug(f"  Last bin: Pm={self.load_array[-1, 0]:.6f}, Pb={self.load_array[-1, 1]:.6f}, N={self.load_array[-1, 2]:.0f}")
        logger.debug("==========================================\n")

        a = self.inputs.initial_crack.depth_mm          # a
        c = self.inputs.initial_crack.half_length_mm    # twoC/2 (we use half-length)
        p = self.inputs.initial_crack.embedment_mm      # Inp.p
        
        a_prev = a
        c_prev = c

        Nc = 0.0              # Accumulated cycles
        n_hist_loops = 0      # nHistLoops
        
        # Track state
        failure_mode = FailureMode.STABLE
        final_Kr = 0.0
        final_Lr = 0.0
        initial_a = a
        max_delta_K_seen = 0.0
        
        # =======================================================================
        # DEBUG: Log initial state
        # =======================================================================
        logger.info(f"Initial: a={a:.3f}mm, c={c:.3f}mm, B={self.B:.1f}mm, p={p:.1f}mm")
        logger.info(f"Histogram: {self.n_bins} bins, "
                    f"Pm range: {self.load_array[:, 0].min():.1f}-{self.load_array[:, 0].max():.1f} MPa, "
                    f"Pb range: {self.load_array[:, 1].min():.1f}-{self.load_array[:, 1].max():.1f} MPa, "
                    f"total cycles: {self.total_cycles_per_year:.2e}")
        
        # Test static FAD at initial size
        static_safe_init, Kr_lim_init, Lr_lim_init = self._check_static_fad_limit(a, c, p)
        logger.info(f"Initial static FAD: Kr_lim={Kr_lim_init:.4f}, Lr_lim={Lr_lim_init:.4f}, "
                    f"Lr_max={self.Lr_max:.4f}, safe={static_safe_init}")
        
        # Store initial state
        if self.store_history:
            self.history.add_state(CrackState(
                a_mm=a, c_mm=c, cycles=0, years=0,
                Kr=Kr_lim_init, Lr=Lr_lim_init,
                K0_mpa_sqrt_m=0, K90_mpa_sqrt_m=0,
                delta_K_mpa_sqrt_mm=0, da_dN=0, dc_dN=0
            ))
        
        is_stable = True  # MATLAB: in = 1
        logger.debug(f"FAD: Lr_max={self.Lr_max:.6f}, sigma_y={self.sigma_y:.1f}, sigma_u={self.sigma_u:.1f}")
        while is_stable:
            
            # Progress callback
            if progress_callback and n_hist_loops % 5 == 0:
                years_so_far = Nc / self.total_cycles_per_year
                progress = min(years_so_far / self.max_years, 0.99)
                progress_callback(progress, f"Year {years_so_far:.1f}/{self.max_years}")
            
            # ===================================================================
            # MAX YEARS CHECK
            # MATLAB fCrackGrow6.m line 85: if accumLife < 60
            # ===================================================================
            accum_life = Nc / self.total_cycles_per_year
            if accum_life >= self.max_years:
                is_stable = False
                failure_mode = FailureMode.MAX_YEARS
                logger.info(f"Max years reached: {accum_life:.2f} >= {self.max_years}")
                break
            
            # ===================================================================
            # OUTER LOOP: INCREMENTS
            # MATLAB fCrackGrow6.m line 87: for icrem = 1:Increments
            # ===================================================================
            for i_inc in range(self.n_increments):
                if not is_stable:
                    break
                
                # ===============================================================
                # INNER LOOP: HISTOGRAM BINS
                # MATLAB fCrackGrow6.m line 89: for iN = 1:nRows
                # ===============================================================
                for i_bin in range(self.n_bins):
                    if not is_stable:
                        break
                    
                    Pm = self.load_array[i_bin, 0]   # Membrane stress range (MPa)
                    Pb = self.load_array[i_bin, 1]   # Bending stress range (MPa)
                    N = self.load_array[i_bin, 2]    # Cycles in this bin
                    
                    
                    if n_hist_loops == 0 and i_bin >= 90:  # Last few bins have highest stress
                        logger.debug(f"DEBUG HIGH BIN: loop={n_hist_loops}, bin={i_bin}")
                        logger.debug(f"  Crack: a={a:.6f}, 2c={2*c:.6f}")
                        logger.debug(f"  Stresses: Pm={Pm:.2f}, Pb={Pb:.2f}, N={N:.0f}")

                    static_safe, Kr_lim, Lr_lim = self._check_static_fad_limit(a, c, p)
                    
                    if n_hist_loops >= 19 and not static_safe:
                        logger.debug(f"FAD FAIL: loop={n_hist_loops}, bin={i_bin}, a={a:.6f}, Kr={Kr_lim:.6f}, Lr={Lr_lim:.6f}")
                    if n_hist_loops >= 19 and i_bin == 0:
                        logger.debug(f"LOOP {n_hist_loops+1} START: a={a:.6f}, Kr={Kr_lim:.6f}, Lr={Lr_lim:.6f}, safe={static_safe}")
                    if n_hist_loops == 19 and i_bin >= 80 and i_bin <= 85:
                        Kr_curve = self.fad_calculator.evaluate_kr_limit(Lr_lim)
                        logger.debug(f"FAD CHECK bin={i_bin}: Lr={Lr_lim:.6f}, Kr={Kr_lim:.6f}, Kr_curve={Kr_curve:.6f}, safe={static_safe}")    

                    if not static_safe:
                        is_stable = False
                        failure_mode = FailureMode.FAD_EXCEEDED
                        final_Kr = Kr_lim
                        final_Lr = Lr_lim
                        years_so_far = Nc / self.total_cycles_per_year
                        logger.info(
                            f"Static FAD limit exceeded: Kr_lim={Kr_lim:.4f}, Lr_lim={Lr_lim:.4f} "
                            f"at a={a:.4f}mm (a/B={a/self.B:.4f}), 2c={2*c:.4f}mm, year={years_so_far:.2f}"
                        )
                        break
                    
                    # ===========================================================
                    # 2. CHECK GEOMETRY LIMITS
                    # MATLAB fCrackGrow6.m line 101:
                    #   [limitFlag, errMsg] = checkCrackDimLimits(a, twoC, Inp.W, Inp.B, Inp.ri, Inp.p, crackType)
                    # ===========================================================
                    geom_ok, geom_msg = check_geometry_limits(
                        self.crack_location, a, c, self.B, self.W, self.ri, p
                    )
                    if not geom_ok:
                        is_stable = False
                        failure_mode = FailureMode.GEOMETRY_LIMIT
                        final_Kr = Kr_lim
                        final_Lr = Lr_lim
                        logger.info(f"Geometry limit: {geom_msg}")
                        break
                    
                    K90, K0 = self._calculate_K(a, c, p, Pm, Pb)
                    Kr_dyn, Lr_dyn = self._calculate_fad_coordinates(a, c, p, Pm, Pb)
                    if n_hist_loops == 0 and i_bin == 0:
                        logger.debug(f"FIRST BIN: Pm={Pm:.4f}, Pb={Pb:.4f}, N={N:.0f}")
                        logger.debug(f"  K90={K90:.6f}, K0={K0:.6f}")

                    if n_hist_loops == 0 and i_bin >= 90:
                        logger.debug(f"  K90={K90:.4f}, K0={K0:.4f}, ratio={K90/K0:.4f}")

                    # Track max delta K
                    max_delta_K_seen = max(max_delta_K_seen, K90, K0)
                    
                    if K90 < self.paris.delta_K_th:
                        da_dN = 0.0
                    elif self.paris.is_two_stage and K90 > self.paris.delta_K_transition:
                        da_dN = self.paris.C2 * (K90 ** self.paris.m2)
                    else:
                        da_dN = self.paris.C1 * (K90 ** self.paris.m1)

                    # dcdN - uses K0 for threshold AND stage selection (INDEPENDENT!)
                    if K0 < self.paris.delta_K_th:
                        dc_dN = 0.0
                    elif self.paris.is_two_stage and K0 > self.paris.delta_K_transition:
                        dc_dN = self.paris.C2 * (K0 ** self.paris.m2)
                    else:
                        dc_dN = self.paris.C1 * (K0 ** self.paris.m1)
                    
                    # =======================================================================
                    # DEBUG: First few iterations
                    # =======================================================================
                    if not hasattr(self, '_grow_debug_count'):
                        self._grow_debug_count = 0
                    self._grow_debug_count += 1

                    if self._grow_debug_count <= 10:
                        logger.debug(f"DEBUG run() iter {self._grow_debug_count}: loop={n_hist_loops}, bin={i_bin}, "
                            f"a={a:.6f}, K90={K90:.4f}, K0={K0:.4f}, da_dN={da_dN:.6e}, dc_dN={dc_dN:.6e}")
                        
                    # ===========================================================
                    # 6. GROW CRACK
                    # MATLAB fCrackGrow6.m lines 129-143:
                    #
                    # Depth growth:
                    #   if strcmp(crackType,'EMBEDDED')
                    #       a = a + 2*dadN*(loadHisto(iN,3)/Increments*Blocks);
                    #   else
                    #       a = a + dadN*(loadHisto(iN,3)/Increments*Blocks);
                    #   end
                    #
                    # Length growth (ALL types):
                    #   twoC = twoC + 2*dcdN*(loadHisto(iN,3)/Increments*Blocks);
                    #
                    # Embedment update (EMBEDDED only):
                    #   if strcmp(crackType,'EMBEDDED')
                    #       Inp.p = Inp.p - dadN*(loadHisto(iN,3)/Increments*Blocks);
                    #   end
                    #
                    # CRITICAL: Only 'EMBEDDED' gets 2× growth and p update.
                    # 'EMBEDDEDPLATE' does NOT - it uses single growth like surface cracks!
                    # ===========================================================
                    
                    a_prev = a
                    c_prev = c

                    dN = N / self.n_increments * self.n_blocks
                    
                    if n_hist_loops == 0 and i_bin >= 90:
                        logger.debug(f"  da_dN={da_dN:.6e}, dc_dN={dc_dN:.6e}, ratio={da_dN/dc_dN if dc_dN > 0 else 0:.2f}")

                    # Depth growth and p update
                    if self.crack_location == CrackLocation.EMBEDDED:
                        # EMBEDDED only: grows at both tips (2×)
                        a += 2 * da_dN * dN
                        # EMBEDDED only: embedment depth decreases
                        p = max(0, p - da_dN * dN)
                    else:
                        # All other types (EXTERNAL, INTERNAL, PLATE, EMBEDDED_PLATE):
                        # single-tip growth, no p update
                        a += da_dN * dN
                    
                    # Length growth: ALL types grow at both ends
                    # MATLAB line 133: twoC = twoC + 2*dcdN*(...)
                    c += dc_dN * dN
                    
                    # Update cycle count
                    # MATLAB line 135: Nc = Nc + (loadHisto(iN,3)/Increments*Blocks)
                    Nc += dN
                    
                    
                    # ===========================================================
                    # 7. STORE HISTORY
                    # MATLAB fCrackGrow6.m line 138:
                    #   Mstore(ncount,:) = [dK90 dK0 dadN dcdN a twoC iN Nc Lr Kr ...]
                    # NOTE: Lr, Kr stored are the static/limit values
                    # ===========================================================
                    self._step_count += 1
                    if self.store_history and (self._step_count % self.history_interval == 0):
                        self.history.add_state(CrackState(
                            a_mm=a,
                            c_mm=c,
                            cycles=Nc,
                            years=Nc / self.total_cycles_per_year,
                            Kr=Kr_lim,   # STATIC - matches MATLAB
                            Lr=Lr_lim,   # STATIC - matches MATLAB
                            Kr_dyn=Kr_dyn,  # Dynamic
                            Lr_dyn=Lr_dyn,  # Dynamic
                            K0_mpa_sqrt_m=K0 / math.sqrt(1000),
                            K90_mpa_sqrt_m=K90 / math.sqrt(1000),
                            delta_K_mpa_sqrt_mm=max(K90, K0),
                            da_dN=da_dN,
                            dc_dN=dc_dN,
                        ))
                
                # End of histogram bin loop (inner)
            
            # End of increment loop (outer)
            
            # ===================================================================
            # INCREMENT HISTOGRAM LOOP COUNTER
            # MATLAB fCrackGrow6.m line 162: nHistLoops = (nHistLoops + 1)
            # ===================================================================
            n_hist_loops += 1
            logger.debug(f"LOOP {n_hist_loops}: a={a:.6f}, c={c:.6f}, K0_max={max_delta_K_seen:.4f}")
            # DEBUG: Log progress periodically
            if n_hist_loops % 10 == 0:
                static_safe_now, Kr_lim_now, Lr_lim_now = self._check_static_fad_limit(a, c, p)
                logger.debug(f"Loop {n_hist_loops}: a={a:.4f}mm (grew {a - initial_a:.4f}mm), "
                            f"max_ΔK={max_delta_K_seen:.1f} MPa*sqrt(m)m, "
                            f"Lr_lim={Lr_lim_now:.4f} (margin={self.Lr_max - Lr_lim_now:.4f})")
            
            # ===================================================================
            # SAFETY LIMIT
            # MATLAB fCrackGrow6.m line 151: if nHistLoops * Blocks > 5000
            # ===================================================================
            if n_hist_loops * self.n_blocks > MAX_HISTOGRAM_LOOPS:
                is_stable = False
                failure_mode = FailureMode.MAX_YEARS
                logger.warning(f"Max histogram loops reached: {n_hist_loops} * {self.n_blocks} > {MAX_HISTOGRAM_LOOPS}")
                break
        
        # =======================================================================
        # END OF MAIN LOOP
        # =======================================================================
        
        years_final = Nc / self.total_cycles_per_year
        
        # Get final FAD coordinates if not set during failure
        if final_Kr == 0.0 or final_Lr == 0.0:
            _, final_Kr, final_Lr = self._check_static_fad_limit(a, c, p)
        
        # Store final state
        if self.store_history:
            self.history.add_state(CrackState(
                a_mm=a, c_mm=c, cycles=Nc, years=years_final,
                Kr=final_Kr, Lr=final_Lr,
                K0_mpa_sqrt_m=0, K90_mpa_sqrt_m=0,
                delta_K_mpa_sqrt_mm=0, da_dN=0, dc_dN=0,
            ))
        
        completed_at = datetime.now()
        calc_time = (completed_at - started_at).total_seconds()
        
        logger.info(f"Analysis complete: life={years_final:.2f} years, "
                    f"mode={failure_mode.value}, time={calc_time:.2f}s, "
                    f"final_a={a:.3f}mm (grew {a - initial_a:.3f}mm), "
                    f"max_ΔK={max_delta_K_seen:.1f} MPa*sqrt(m)m")
        
        # Add this just before return CrackGrowthResult(...)
        logger.debug(f"DEBUG RETURN: a_prev={a_prev:.4f}, c_prev={c_prev:.4f}")
        logger.debug(f"DEBUG RETURN: stable_a_mm={a_prev:.4f}, stable_2c_mm={2*c_prev:.4f}")

        if self.store_history and self.history:
            self.history.fad_curve_Lr = self.fad_curve.Lr_values.tolist()
            self.history.fad_curve_Kr = self.fad_curve.Kr_values.tolist()

        return CrackGrowthResult(
            joint_id=self.joint_id,
            final_a_mm=a,
            final_2c_mm=2 * c,
            stable_a_mm=a_prev,
            stable_2c_mm=2 * c_prev,
            cycles_to_failure=Nc,
            remaining_life_years=years_final,
            histogram_loops=n_hist_loops,
            failure_mode=failure_mode,
            final_Kr=final_Kr,
            final_Lr=final_Lr,
            a_over_B=a / self.B,
            a_over_2c=a / (2 * c) if c > 0 else 0,
            kmat_mpa_sqrt_m=self.Kmat_mpa_sqrt_m,
            paris_law=self.paris,
            history=self.history,
            started_at=started_at.isoformat(),
            completed_at=completed_at.isoformat(),
            calculation_time_seconds=calc_time
        )
    
    def _check_static_fad_limit(
        self, 
        a: float, 
        c: float, 
        p: float
    ) -> Tuple[bool, float, float]:
        """
        Check if crack can survive static design load (Pm0, Pb0).
        
        MATLAB equivalent (from evalFlawSize3.m):
            % Reference stress with design loads:
            [sreflim, conditionRSLim] = p104(Pm0, (km-1)*Pm0+Pb0, a, B, c, W)
            
            % K with design loads:
            Yimaxlim = max(Yp90lim, Yp0lim)
            Kilim = Yimaxlim * sqrt(pi*a)
            
            % FAD coordinates:
            Krilim = Kilim / Kc
            Lrilim = sreflim / Y
        
        Returns:
            (is_safe, Kr_lim, Lr_lim)
        """
        Kr_lim, Lr_lim = self._calculate_fad_coordinates(
            a, c, p,
            Pm=self.Pm0,   # Static design membrane stress (444 MPa)
            Pb=self.Pb0    # Static design bending stress (0)
        )
        is_safe = self.fad_calculator.is_point_safe(Lr_lim, Kr_lim)
        
        return is_safe, Kr_lim, Lr_lim
    
    def _calculate_K(
        self,
        a: float,
        c: float,
        p: float,
        Pm: float,
        Pb: float
    ) -> Tuple[float, float]:
        """
        Calculate K at 90° (deepest) and 0° (surface) using given stresses.
        
        MATLAB equivalent: evalFlawSize3.m lines 116-148
        
        =======================================================================
        MATLAB formulas:
        
        % Deep 90deg (line 116-120):
        Ym90 = M * fw * ktm * Mkm90 * Mm90 * Pm;
        Yb90 = M * fw * ktb * Mkb90 * Mb90 * (Pb + (km-1)*Pm);
        Yp90 = Ym90 + Yb90;
        
        % Surface 0deg (line 123-127):
        Ym0 = M * fw * ktm * Mkm0 * Mm0 * Pm;
        Yb0 = M * fw * ktb * Mkb0 * Mb0 * (Pb + (km-1)*Pm);
        Yp0 = Ym0 + Yb0;
        
        % K values (line 144-146):
        K90 = Yp90 * sqrt(pi*a);
        K0 = Yp0 * sqrt(pi*a);
        =======================================================================
        
        Args:
            a: Crack depth (mm)
            c: Crack half-length (mm)
            p: Embedment depth (mm, 0 for surface cracks)
            Pm: Membrane stress (MPa)
            Pb: Bending stress (MPa)
            
        Returns:
            (K90_mpa_sqrt_mm, K0_mpa_sqrt_mm)
        """
        sif_result = calculate_stress_intensity(
            crack_location=self.crack_location,
            a=a, c=c, B=self.B, W=self.W,
            ri=self.ri, ro=self.ro, p=p
        )
        
        M = sif_result.M
        fw = sif_result.fw
        Mm90 = sif_result.Mm90
        Mb90 = sif_result.Mb90
        Mm0 = sif_result.Mm0
        Mb0 = sif_result.Mb0
        
        # =======================================================================
        # Get Mk factors
        # MATLAB: [Mkm0, Mkb0, Mkm90, Mkb90, conditionW] = m1112(L, B)
        #
        # Per evalFlawSize3.m, these are overridden for certain crack types:
        # - EXTERNAL (line 43): calculated by m1112
        # - INTERNAL (line 57): calculated by m1112
        # - EMBEDDED (lines 72-73): m1112b called, then ALL set to 1.0
        # - PLATE (lines 88-91): m1112 called, then ALL set to 1.0
        # - EMBEDDEDPLATE (line 96): ALL set to 1.0
        #
        # Our weld_factors.py handles this: returns all 1.0 for EMBEDDED/PLATE/EMBEDDED_PLATE
        # =======================================================================
        Mkm0, Mkb0, Mkm90, Mkb90 = calculate_weld_Mk_factors(
            L=self.L, B=self.B, z=0.15,
            crack_location=self.crack_location
        )
        if self._step_count < 10:  # Log first few iterations
            logger.debug(f"DEBUG Mk: Mk_a0={Mkm0:.4f}, Mk_a90={Mkb0:.4f}, "
                        f"Mk_c0={Mkm90:.4f}, Mk_c90={Mkb90:.4f}")
        # =======================================================================
        # Effective bending includes misalignment
        # MATLAB evalFlawSize3.m: Pb_eff = Pb + (km-1)*Pm where km = 1.1
        # =======================================================================
        Pb_eff = Pb + (self.km - 1) * Pm
        
        Ym90 = M * fw * self.ktm * Mkm90 * Mm90
        Yb90 = M * fw * self.ktb * Mkb90 * Mb90
        Yp90 = Ym90 * Pm + Yb90 * Pb_eff
        
        Ym0 = M * fw * self.ktm * Mkm0 * Mm0
        Yb0 = M * fw * self.ktb * Mkb0 * Mb0
        Yp0 = Ym0 * Pm + Yb0 * Pb_eff
        
        a_for_K = a
        if self.crack_location == CrackLocation.EMBEDDED:
            a_for_K = a / 2  # MATLAB line 80: a = a/2
        
        sqrt_pi_a = math.sqrt(math.pi * a_for_K)
        K90 = Yp90 * sqrt_pi_a
        K0 = Yp0 * sqrt_pi_a
        
        if not hasattr(self, '_k_debug_count'):
            self._k_debug_count = 0
        self._k_debug_count += 1
        
        if self._k_debug_count <= 5:
            logger.debug(f"\n========== DEBUG _calculate_K call {self._k_debug_count} ==========")
            logger.debug(f"INPUTS:")
            logger.debug(f"  a = {a:.6f}, c = {c:.6f}, p = {p:.6f}")
            logger.debug(f"  Pm = {Pm:.6f}, Pb = {Pb:.6f}")
            logger.debug(f"SIF FACTORS:")
            logger.debug(f"  M = {M:.6f}, fw = {fw:.6f}")
            logger.debug(f"  Mm90 = {Mm90:.6f}, Mb90 = {Mb90:.6f}")
            logger.debug(f"  Mm0 = {Mm0:.6f}, Mb0 = {Mb0:.6f}")
            logger.debug(f"  Mkm90 = {Mkm90:.6f}, Mkb90 = {Mkb90:.6f}")
            logger.debug(f"  Mkm0 = {Mkm0:.6f}, Mkb0 = {Mkb0:.6f}")
            logger.debug(f"CALCULATED:")
            logger.debug(f"  Pb_eff = {Pb_eff:.6f}")
            logger.debug(f"  Ym90 = {Ym90:.6f}, Yb90 = {Yb90:.6f}")
            logger.debug(f"  Ym0 = {Ym0:.6f}, Yb0 = {Yb0:.6f}")
            logger.debug(f"  Yp90 = {Yp90:.6f}, Yp0 = {Yp0:.6f}")
            logger.debug(f"  sqrt(pi*a) = {sqrt_pi_a:.6f}")
            logger.debug(f"K VALUES:")
            logger.debug(f"  K90 = {K90:.6f}, K0 = {K0:.6f}")
            logger.debug(f"================================================")
            
        return K90, K0
    
    def _calculate_fad_coordinates(
        self,
        a: float,
        c: float,
        p: float,
        Pm: float,
        Pb: float
    ) -> Tuple[float, float]:
        """
        Calculate FAD coordinates (Kr, Lr) using given stresses.
        
        MATLAB equivalent: evalFlawSize3.m
        
        =======================================================================
        MATLAB structure per crack type:
        
        EXTERNAL (lines 36-45):
            [Mcf, fwcf, Mm90cf, Mb90cf, Mm0cf, Mb0cf, ...] = m734(a, twoC, B, W)
            [Mkm0, Mkb0, Mkm90, Mkb90, ...] = m1112(L, B)
            [srefcf, ...] = p104(Pm, (km-1)*Pm+Pb, a, B, twoC/2, Ro)
            
        INTERNAL (lines 48-56):
            [...] = m732(a, twoC, B, Ri)
            [...] = m1112(L, B)
            [srefcf, ...] = p102(Pm, (km-1)*Pm+Pb, a, B, twoC/2, Ri)
            
        EMBEDDED (lines 59-80):
            [...] = m736(a, twoC, B, W, p)
            [...] = m1112b(L, B-p/2, p); Mkm0=1; Mkb0=1; Mkm90=1; Mkb90=1;
            a = a/2;  <- CRITICAL: halve BEFORE ref stress
            [srefcf, ...] = p106(Pm, (km-1)*Pm+Pb, a, B, twoC/2, p, W)
            
        PLATE (lines 82-92):
            [...] = m734(a, twoC, B, W)
            Mkm0=1; Mkb0=1; Mkm90=1; Mkb90=1;
            [srefcf, ...] = p61(Pm, (km-1)*Pm+Pb, a, B, twoC/2, W)
            
        EMBEDDEDPLATE (lines 94-100):
            [...] = m43(a, twoC, B, W, p)
            Mkm0=1; Mkb0=1; Mkm90=1; Mkb90=1;
            [srefcf, ...] = p63(Pm, (km-1)*Pm+Pb, a, B, twoC/2, W, p)
            NOTE: NO a/2 for EMBEDDEDPLATE!
            
        Then (lines 103-104):
            srefcf = srefcf * SCF(1);   % Apply ksr
            
        And (lines 147-148):
            Kri = Ki / Kc;
            Lri = srefcf / Y;
        =======================================================================
        
        Returns:
            (Kr, Lr)
        """
        # Calculate K using given stresses
        K90, K0 = self._calculate_K(a, c, p, Pm, Pb)
        Ki = max(K90, K0)  # MATLAB line 142: Yimax = max(Yp90, Yp0)
        
        # Effective bending with misalignment
        Pb_eff = Pb + (self.km - 1) * Pm
        
        # =======================================================================
        # Reference stress 'a' handling per crack type
        # 
        # CRITICAL DIFFERENCE (from evalFlawSize3.m):
        # - EMBEDDED (line 80): a = a/2 BEFORE calling p106
        # - EMBEDDEDPLATE (line 99): NO halving before calling p63
        # - All others: use full 'a'
        # =======================================================================
        a_for_ref_stress = a
        if self.crack_location == CrackLocation.EMBEDDED:
            # MATLAB line 80: a = a/2 (only for EMBEDDED, not EMBEDDEDPLATE!)
            a_for_ref_stress = a / 2
        
        # Reference stress
        # MATLAB: p102/p104/p106/p61/p63 depending on crack type
        sigma_ref, _ = calculate_reference_stress(
            crack_location=self.crack_location,
            a=a_for_ref_stress,
            c=c, B=self.B, W=self.W,
            ri=self.ri, ro=self.ro,
            Pm=Pm, Pb=Pb_eff, p=p
        )
        
        # Apply SCF to reference stress
        # MATLAB line 103-104: srefcf = srefcf * SCF(1)
        sigma_ref_scf = sigma_ref * self.ksr
        
        Kr = Ki / self.Kmat_mpa_sqrt_mm
        Lr = sigma_ref_scf / self.sigma_y
        
        return Kr, Lr


# ===============================================================================
# FACTORY FUNCTIONS
# ===============================================================================

def create_crack_growth_input(
    config,  # FatigueSessionConfig
    joint,   # JointDefinition
    histogram: FatigueHistogram,
) -> CrackGrowthInput:
    """
    Factory function to create CrackGrowthInput with correct properties for weld type.
    
    Args:
        config: Session configuration
        joint: Joint definition (determines weld type -> material/SCF selection)
        histogram: Fatigue histogram
        
    Returns:
        Configured CrackGrowthInput
    """
    weld_type = joint.weld_type
    
    return CrackGrowthInput(
        joint_id=joint.joint_id,
        geometry=config.geometry,
        weld_geometry=config.weld_geometry,
        material=config.get_material(weld_type),
        scf=config.get_scf(weld_type),
        initial_crack=joint.initial_crack,
        crack_location=joint.crack_location,
        weld_type=weld_type,
        loading=config.default_loading,
        histogram=histogram,
        paris_law=config.get_paris_law(),
        control=config.analysis_control,
    )


def run_crack_growth_analysis(
    inputs: CrackGrowthInput,
    progress_callback: Optional[Callable[[float, str], None]] = None
) -> CrackGrowthResult:
    """
    Convenience function to run crack growth analysis.
    
    Args:
        inputs: Complete input configuration
        progress_callback: Optional callback for progress updates
        
    Returns:
        CrackGrowthResult with final state and history
    """
    calculator = CrackGrowthCalculator(inputs)
    return calculator.run(progress_callback)
