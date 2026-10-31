# # app/services/fatigue/crack_growth_calculator.py
# """
# Crack growth calculation engine.

# Implements the core fCrackGrow6 algorithm from MATLAB:
# - Cycle-by-cycle crack growth using Paris law
# - FAD assessment at each step using ACTUAL histogram stresses (not fixed Pm0/Pb0)
# - STATIC FAD limit check using design stresses (Pm0, Pb0) - CRITICAL FOR MATLAB PARITY
# - Geometry limit checking
# - History recording

# CRITICAL FIXES from MATLAB analysis:
# 1. FAD uses ACTUAL histogram Pm/Pb (like MATLAB), not fixed Pm0/Pb0
# 2. STATIC FAD LIMIT CHECK using Pm0=0.8*σy (matches MATLAB Krilim/Lrilim)
# 3. km = 1.1 hardcoded (not calculated)
# 4. Mk = 1 at deepest point (90°) for 2D solution
# 5. Units: K in MPa*sqrt(m)m internally, Paris law uses MPa*sqrt(m)m
# 6. Embedded flaws: a grows by 2×da/dN (both tips)
# 7. Histogram column 2 = bending stress (passed through to FAD)
# """

# import numpy as np
# import math
# from dataclasses import dataclass, field
# from typing import Optional, List, Tuple, Callable
# from datetime import datetime
# import logging

# from app.services.fatigue.types import (
#     PipeGeometry, MaterialProperties, SCFValues, WeldGeometry,
#     ParisLawParams, InitialCrack, LoadingCondition, FatigueHistogram,
#     AnalysisControl, CrackLocation, WeldType, FailureMode,
#     CrackState, CrackGrowthHistory, CrackGrowthResult, FADCurve,
#     BS7910Version,
# )
# from .bs7910 import (
#     calculate_fad_curve,
#     FADCalculator,
# )
# from .bs7910.stress_intensity import calculate_stress_intensity, SIFResult
# from .bs7910.reference_stress import calculate_reference_stress
# from .bs7910.weld_factors import calculate_weld_Mk_factors
# from .bs7910.geometry_limits import check_geometry_limits

# logger = logging.getLogger(__name__)


# # ===========================================================================
# # CONSTANTS (from MATLAB UnstableFractureInputData.m)
# # ===========================================================================

# KM_MISALIGNMENT = 1.1  # Hardcoded in MATLAB (from 2H report)
# MAX_HISTOGRAM_LOOPS = 5000  # Safety limit


# @dataclass
# class CrackGrowthInput:
#     """Complete input for crack growth calculation."""
#     joint_id: str
    
#     # Geometry
#     geometry: PipeGeometry
#     weld_geometry: WeldGeometry
    
#     # Material (selected based on weld type)
#     material: MaterialProperties
    
#     # SCF (selected based on weld type)
#     scf: SCFValues
    
#     # Crack definition
#     initial_crack: InitialCrack
#     crack_location: CrackLocation
#     weld_type: WeldType
    
#     # Loading - now only used for reference ratios if needed elsewhere
#     loading: LoadingCondition
#     histogram: FatigueHistogram
    
#     # Paris law
#     paris_law: ParisLawParams
    
#     # Control
#     control: AnalysisControl


# class CrackGrowthCalculator:
#     """
#     Core crack growth calculator matching MATLAB fCrackGrow6.m.
    
#     Algorithm (MATLAB parity):
#     1. Load histogram (Pm, Pb, cycles) - 3 columns
#     2. For each histogram bin:
#        a. Calculate ΔK using histogram Pm/Pb (for crack growth)
#        b. Calculate Kr, Lr using SAME histogram Pm/Pb (for FAD assessment)
#        c. Check FAD failure criterion
#        d. Calculate da/dN using Paris law
#        e. Grow crack
#        f. Check geometry limits
#     3. ALSO check STATIC FAD limit (Pm0=0.8*σy) - matches MATLAB Krilim/Lrilim
#     4. Repeat until failure or max_years
    
#     CRITICAL: MATLAB calculates TWO FAD points in evalFlawSize3.m:
#       - Dynamic (Kri, Lri): using histogram stresses
#       - Static (Krilim, Lrilim): using design stresses (Pm0, Pb0)
#     The crack fails if EITHER check fails.
#     """
    
#     def __init__(self, inputs: CrackGrowthInput):
#         """Initialize calculator with inputs."""
#         self.inputs = inputs
#         self.joint_id = inputs.joint_id
        
#         # ===================================================================
#         # GEOMETRY
#         # ===================================================================
#         self.B = inputs.geometry.wall_thickness_mm
#         self.ri = inputs.geometry.inner_radius_mm
#         self.ro = inputs.geometry.outer_radius_mm
#         self.W = inputs.geometry.width_mm  # Mid-wall circumference
        
#         # ===================================================================
#         # MATERIAL (selected by weld type in service layer)
#         # ===================================================================
#         self.sigma_y = inputs.material.yield_strength_mpa
#         self.sigma_u = inputs.material.ultimate_strength_mpa
#         self.E = inputs.material.elastic_modulus_mpa
#         self.nu = inputs.material.poisson_ratio
        
#         # Kmat in MPa*sqrt(m)m for direct comparison with K calculations
#         self.Kmat_mpa_sqrt_mm = inputs.material.kmat_mpa_sqrt_mm
#         self.Kmat_mpa_sqrt_m = inputs.material.kmat_mpa_sqrt_m
        
#         # ===================================================================
#         # STATIC DESIGN STRESSES FOR FAD LIMIT CHECK
#         # CRITICAL: MATLAB uses 555 MPa (pipe-pipe yield) specifically for Pm0,
#         # NOT the sigma_y used elsewhere (which might be 529 for pipe-flange)
#         # From UnstableFractureInputData.m: Yield=[555 529]; Pm0=0.8*555;
#         # ===================================================================
#         design_yield_for_pm0 = 555.0  # MPa - MUST match MATLAB's value
#         self.Pm0 = 0.8 * design_yield_for_pm0  # = 444 MPa exactly
#         self.Pb0 = 0.0                          # Static design bending stress
        
#         logger.info(f"Static FAD design stresses: Pm0={self.Pm0:.1f} MPa, Pb0={self.Pb0:.1f} MPa")
        
#         # ===================================================================
#         # SCF (selected by weld type)
#         # ===================================================================
#         self.ktm = inputs.scf.ktm
#         self.ktb = inputs.scf.ktb
#         self.ksr = inputs.scf.ksr
        
#         # ===================================================================
#         # WELD GEOMETRY
#         # ===================================================================
#         self.L = inputs.weld_geometry.attachment_length_mm
#         self.e = inputs.weld_geometry.hi_low_mm
        
#         # ===================================================================
#         # CRACK LOCATION
#         # ===================================================================
#         self.crack_location = inputs.crack_location
#         self.weld_type = inputs.weld_type
        
#         # ===================================================================
#         # MISALIGNMENT km = 1.1 (HARDCODED per MATLAB)
#         # ===================================================================
#         self.km = KM_MISALIGNMENT
        
#         # ===================================================================
#         # PARIS LAW
#         # ===================================================================
#         self.paris = inputs.paris_law
        
#         # ===================================================================
#         # FAD CURVE
#         # ===================================================================
#         self.fad_calculator = FADCalculator(
#             inputs.material, 
#             inputs.control.bs7910_version
#         )
#         self.fad_curve = self.fad_calculator.calculate()
#         self.Lr_max = self.fad_curve.Lr_max
        
#         logger.debug(f"FAD: Lr_max={self.Lr_max:.3f}, Kmat={self.Kmat_mpa_sqrt_m:.1f} MPa*sqrt(m)")
        
#         # ===================================================================
#         # HISTOGRAM
#         # CRITICAL: Column 1=Pm, Column 2=Pb, Column 3=cycles
#         # ===================================================================
#         self.load_array = inputs.histogram.to_load_array()
#         self.total_cycles_per_year = inputs.histogram.total_cycles
#         self.n_bins = len(self.load_array)
        
#         # ===================================================================
#         # CONTROL PARAMETERS
#         # ===================================================================
#         self.n_blocks = inputs.control.n_blocks
#         self.n_increments = inputs.control.n_increments
#         self.max_years = inputs.control.max_years
#         self.store_history = inputs.control.store_history
#         self.history_interval = inputs.control.history_interval
        
#         # ===================================================================
#         # STATE
#         # ===================================================================
#         self.history = CrackGrowthHistory() if self.store_history else None
#         self._step_count = 0
    
#     def _check_static_fad_limit(
#         self, 
#         a: float, 
#         c: float, 
#         p: float
#     ) -> Tuple[bool, float, float]:
#         """
#         Check if crack can survive static design load (Pm0, Pb0).
        
#         MATLAB equivalent (from evalFlawSize3.m):
#             [ sreflim, conditionRSLim] = p61( Pm0, (km-1)*Pm0+Pb0, a, B, c, W )
#             Kilim = Yimaxlim * sqrt(pi*a)
#             Krilim = Kilim / Kc
#             Lrilim = sreflim / Y
        
#         This check ensures the crack can survive the design load,
#         not just the current histogram bin stress. MATLAB checks BOTH
#         and fails if EITHER exceeds the FAD.
        
#         Args:
#             a: Current crack depth (mm)
#             c: Current crack half-length (mm)
#             p: Embedment depth for embedded cracks (mm)
            
#         Returns:
#             (is_safe, Kr_lim, Lr_lim)
#         """
#         Kr_lim, Lr_lim = self._calculate_fad_coordinates(
#             a, c, p,
#             Pm=self.Pm0,  # Static design membrane stress (e.g., 444 MPa)
#             Pb=self.Pb0   # Static design bending stress (e.g., 0)
#         )
        
#         is_safe = self.fad_calculator.is_point_safe(Lr_lim, Kr_lim)
        
#         return is_safe, Kr_lim, Lr_lim

#     def run(self, progress_callback: Optional[Callable[[float, str], None]] = None) -> CrackGrowthResult:
#         """
#         Run the crack growth analysis.
        
#         Implements MATLAB fCrackGrow6.m main loop with FULL PARITY:
#         - Loop structure: increments (outer) -> histogram bins (inner)
#         - STATIC FAD limit check using design stresses (Pm0, Pb0)
#         - ΔK calculated using histogram stresses for crack growth
#         """
#         started_at = datetime.now()
        
#         # Initialize crack state
#         a = self.inputs.initial_crack.depth_mm
#         c = self.inputs.initial_crack.half_length_mm
#         p = self.inputs.initial_crack.embedment_mm
        
#         # ===================================================================
#         # DEBUG: Log initial state and test K calculation
#         # ===================================================================
#         logger.info(f"Initial: a={a:.3f}mm, c={c:.3f}mm, B={self.B:.1f}mm, p={p:.1f}mm")
#         logger.info(f"Histogram: {self.n_bins} bins, Pm range: {self.load_array[:, 0].min():.1f} - {self.load_array[:, 0].max():.1f} MPa, "
#                     f"Pb range: {self.load_array[:, 1].min():.1f} - {self.load_array[:, 1].max():.1f} MPa, "
#                     f"total cycles: {self.total_cycles_per_year:.2e}")
        
#         # Test K calculation with max stress from histogram
#         max_Pm = self.load_array[:, 0].max()
#         max_Pb = self.load_array[:, 1].max()
#         test_K90, test_K0 = self._calculate_K(a, c, p, max_Pm, max_Pb)
#         test_da_dN = self.paris.growth_rate_mm_per_cycle(test_K90)
#         logger.info(f"Test K with Pm={max_Pm:.1f}, Pb={max_Pb:.1f}: K90={test_K90:.1f} MPa*sqrt(m)m, threshold={self.paris.delta_K_th:.1f} MPa*sqrt(m)m")
#         logger.info(f"Test da/dN={test_da_dN:.2e} mm/cycle, will_grow={test_K90 > self.paris.delta_K_th}")
        
#         # Test static FAD at initial size
#         static_safe_init, Kr_lim_init, Lr_lim_init = self._check_static_fad_limit(a, c, p)
#         logger.info(f"Initial static FAD check: Kr_lim={Kr_lim_init:.4f}, Lr_lim={Lr_lim_init:.4f}, "
#                     f"Lr_max={self.Lr_max:.4f}, safe={static_safe_init}")
#         # ===================================================================
        
#         Nc = 0.0  # Accumulated cycles
#         n_hist_loops = 0
#         failure_mode = FailureMode.STABLE
#         final_Kr = 0.0
#         final_Lr = 0.0
        
#         # Track max delta K seen across all bins
#         max_delta_K_seen = 0.0
        
#         # Store initial state (use static FAD values for initial state)
#         if self.store_history:
#             self.history.add_state(CrackState(
#                 a_mm=a, c_mm=c, cycles=0, years=0,
#                 Kr=Kr_lim_init, Lr=Lr_lim_init,
#                 K0_mpa_sqrt_m=0, K90_mpa_sqrt_m=0,
#                 delta_K_mpa_sqrt_mm=0, da_dN=0, dc_dN=0
#             ))
        
#         logger.debug(f"Starting crack growth: a0={a:.3f}, c0={c:.3f}, "
#                     f"Ntot={self.total_cycles_per_year:.0f}")
        
#         # ===================================================================
#         # MAIN CRACK GROWTH LOOP (matches MATLAB fCrackGrow6.m)
#         # 
#         # MATLAB structure:
#         #   while in
#         #       for icrem=1:Increments        % OUTER: increments
#         #           for iN=1:nRows            % INNER: histogram bins
#         #               ... process bin ...
#         #           end
#         #       end
#         #       nHistLoops = nHistLoops + 1
#         #   end
#         # ===================================================================
        
#         is_stable = True
#         initial_a = a  # Store for comparison
        
#         while is_stable and (Nc / self.total_cycles_per_year) < self.max_years:
            
#             # Progress callback
#             if progress_callback and n_hist_loops % 5 == 0:
#                 years_so_far = Nc / self.total_cycles_per_year
#                 progress = min(years_so_far / self.max_years, 0.99)
#                 progress_callback(progress, f"Year {years_so_far:.1f}/{self.max_years}")
            
#             # ===============================================================
#             # OUTER LOOP: INCREMENTS (MATLAB: for icrem=1:Increments)
#             # ===============================================================
            
#             for i_inc in range(self.n_increments):
#                 if not is_stable:
#                     break
                
#                 # ===========================================================
#                 # INNER LOOP: HISTOGRAM BINS (MATLAB: for iN=1:nRows)
#                 # ===========================================================
                
#                 for i_bin in range(self.n_bins):
#                     if not is_stable:
#                         break
                    
#                     # MATLAB: Pm=loadHisto(iN,1); Pb0=loadHisto(iN,2);
#                     Pm = self.load_array[i_bin, 0]  # Membrane stress RANGE (MPa)
#                     Pb = self.load_array[i_bin, 1]  # Bending stress RANGE (MPa)
#                     N = self.load_array[i_bin, 2]   # Cycles in this bin
                    
#                     if N <= 0 or Pm <= 0:
#                         continue
                    
#                     # =======================================================
#                     # 1. CHECK STATIC FAD LIMIT (design load)
#                     # MATLAB: in = inpolygon(Lr,Kr,pGon(:,1),pGon(:,2))
#                     # where Lr,Kr are Lrilim,Krilim (using Pm0, Pb0)
#                     # =======================================================
                    
#                     static_safe, Kr_lim, Lr_lim = self._check_static_fad_limit(a, c, p)
                    
#                     if not static_safe:
#                         is_stable = False
#                         failure_mode = FailureMode.FAD_EXCEEDED
#                         final_Kr = Kr_lim
#                         final_Lr = Lr_lim
#                         years_so_far = Nc / self.total_cycles_per_year
#                         logger.info(
#                             f"Static FAD limit exceeded: Kr_lim={Kr_lim:.4f}, Lr_lim={Lr_lim:.4f} "
#                             f"at a={a:.4f}mm (a/B={a/self.B:.4f}), 2c={2*c:.4f}mm, year={years_so_far:.2f}"
#                         )
#                         break
                    
#                     # =======================================================
#                     # 2. CHECK GEOMETRY LIMITS
#                     # MATLAB: [limitFlag, errMsg]=checkCrackDimLimits(...)
#                     # =======================================================
                    
#                     geom_ok, geom_msg = check_geometry_limits(
#                         self.crack_location, a, c, self.B, self.W, self.ri, p
#                     )
#                     if not geom_ok:
#                         is_stable = False
#                         failure_mode = FailureMode.GEOMETRY_LIMIT
#                         logger.debug(f"Geometry limit: {geom_msg}")
#                         break
                    
#                     # =======================================================
#                     # 3. CHECK THROUGH-WALL
#                     # =======================================================
                    
#                     if a >= self.B * 0.95:
#                         is_stable = False
#                         failure_mode = FailureMode.CRACK_THROUGH
#                         logger.debug(f"Through-wall: a={a:.3f}, B={self.B:.3f}")
#                         break
                    
#                     # =======================================================
#                     # 4. CALCULATE ΔK (using histogram Pm, Pb)
#                     # MATLAB: dK0=P.K0; dK90=P.K90;
#                     # =======================================================
                    
#                     K90, K0 = self._calculate_K(a, c, p, Pm, Pb)
                    
#                     # Track max delta K (in MPa*sqrt(m)m)
#                     max_delta_K_seen = max(max_delta_K_seen, K90)
                    
#                     # =======================================================
#                     # 5. CALCULATE GROWTH RATES (Paris law)
#                     # MATLAB: 
#                     #   if dK90 <= dK(2)
#                     #       dadN = C(1)*dK90^m(1);
#                     #   else
#                     #       dadN = C(2)*dK90^m(2);
#                     #   end
#                     # =======================================================
                    
#                     da_dN = self.paris.growth_rate_mm_per_cycle(K90)
#                     dc_dN = self.paris.growth_rate_mm_per_cycle(K0)
                    
#                     # =======================================================
#                     # 6. GROW CRACK
#                     # MATLAB: a = a + dadN*(loadHisto(iN,3)/Increments*Blocks)
#                     #         twoC = twoC + 2*dcdN*(loadHisto(iN,3)/Increments*Blocks)
#                     # =======================================================
                    
#                     dN = N / self.n_increments * self.n_blocks
                    
#                     # CRITICAL: Embedded flaws grow at both tips (2×)
#                     # MATLAB: if strcmp(crackType,'EMBEDDED')
#                     #             a = a + 2*dadN*(...)
#                     if self.crack_location in (CrackLocation.EMBEDDED, 
#                                                 CrackLocation.EMBEDDED_PLATE):
#                         a += 2 * da_dN * dN
#                         # MATLAB: Inp.p = Inp.p - dadN*(loadHisto(iN,3)/Increments*Blocks)
#                         p = max(0, p - da_dN * dN)
#                     else:
#                         a += da_dN * dN
                    
#                     # Length always grows at both ends
#                     # MATLAB: twoC = twoC + 2*dcdN*(loadHisto(iN,3)/Increments*Blocks)
#                     c += dc_dN * dN
                    
#                     # Update cycle count
#                     # MATLAB: Nc=Nc+(loadHisto(iN,3)/Increments*Blocks)
#                     Nc += dN
                    
#                     # =======================================================
#                     # 7. STORE HISTORY
#                     # MATLAB: Mstore(ncount,:)=[dK90 dK0 dadN dcdN a twoC iN Nc Lr Kr ...]
#                     # Note: Lr, Kr in MATLAB are the static/limit values
#                     # =======================================================
                    
#                     self._step_count += 1
#                     if self.store_history and (self._step_count % self.history_interval == 0):
#                         self.history.add_state(CrackState(
#                             a_mm=a,
#                             c_mm=c,
#                             cycles=Nc,
#                             years=Nc / self.total_cycles_per_year,
#                             Kr=Kr_lim,  # Static FAD value (matches MATLAB)
#                             Lr=Lr_lim,  # Static FAD value (matches MATLAB)
#                             K0_mpa_sqrt_m=K0 / math.sqrt(1000),
#                             K90_mpa_sqrt_m=K90 / math.sqrt(1000),
#                             delta_K_mpa_sqrt_mm=max(K90, K0),
#                             da_dN=da_dN,
#                             dc_dN=dc_dN,
#                         ))
                
#                 # End of histogram bin loop (inner)
            
#             # End of increment loop (outer)
#             # MATLAB: nHistLoops=(nHistLoops+1)
#             n_hist_loops += 1
            
#             # DEBUG: Log progress every 10 loops
#             if n_hist_loops % 10 == 0:
#                 static_safe_now, Kr_lim_now, Lr_lim_now = self._check_static_fad_limit(a, c, p)
#                 logger.debug(f"Loop {n_hist_loops}: a={a:.4f}mm (grew {a - initial_a:.4f}mm), "
#                         f"max_ΔK={max_delta_K_seen:.1f} MPa*sqrt(m)m, "
#                         f"Lr_lim={Lr_lim_now:.4f} (margin={self.Lr_max - Lr_lim_now:.4f})")
            
#             # Safety limit (MATLAB: if nHistLoops * Blocks > 5000)
#             if n_hist_loops * self.n_blocks > MAX_HISTOGRAM_LOOPS:
#                 is_stable = False
#                 failure_mode = FailureMode.MAX_YEARS
#                 logger.warning(f"Max histogram loops reached: {n_hist_loops}")
#                 break
        
#         # ===================================================================
#         # END OF MAIN LOOP
#         # ===================================================================
        
#         # Check if we hit max years
#         years_final = Nc / self.total_cycles_per_year
#         if is_stable and years_final >= self.max_years:
#             failure_mode = FailureMode.MAX_YEARS
        
#         # Store final state
#         if self.store_history:
#             # Get final FAD coordinates
#             _, final_Kr_hist, final_Lr_hist = self._check_static_fad_limit(a, c, p)
#             if final_Kr == 0.0:
#                 final_Kr = final_Kr_hist
#             if final_Lr == 0.0:
#                 final_Lr = final_Lr_hist
                
#             self.history.add_state(CrackState(
#                 a_mm=a, c_mm=c, cycles=Nc, years=years_final,
#                 Kr=final_Kr, Lr=final_Lr,
#                 K0_mpa_sqrt_m=0, K90_mpa_sqrt_m=0,
#                 delta_K_mpa_sqrt_mm=0, da_dN=0, dc_dN=0,
#             ))
        
#         completed_at = datetime.now()
#         calc_time = (completed_at - started_at).total_seconds()
        
#         logger.info(f"Analysis complete: life={years_final:.2f} years, "
#                 f"mode={failure_mode.value}, time={calc_time:.2f}s, "
#                 f"final_a={a:.3f}mm (grew {a - initial_a:.3f}mm), max_ΔK={max_delta_K_seen:.1f} MPa*sqrt(m)m")
        
#         return CrackGrowthResult(
#             joint_id=self.joint_id,
#             final_a_mm=a,
#             final_2c_mm=2 * c,
#             cycles_to_failure=Nc,
#             remaining_life_years=years_final,
#             histogram_loops=n_hist_loops,
#             failure_mode=failure_mode,
#             final_Kr=final_Kr,
#             final_Lr=final_Lr,
#             a_over_B=a / self.B,
#             a_over_2c=a / (2 * c) if c > 0 else 0,
#             kmat_mpa_sqrt_m=self.Kmat_mpa_sqrt_m,
#             paris_law=self.paris,
#             history=self.history,
#             started_at=started_at.isoformat(),
#             completed_at=completed_at.isoformat(),
#             calculation_time_seconds=calc_time
#         )

#     # def run(self, progress_callback: Optional[Callable[[float, str], None]] = None) -> CrackGrowthResult:
#     #     """
#     #     Run the crack growth analysis.
        
#     #     Implements MATLAB fCrackGrow6.m main loop with FULL PARITY:
#     #     - FAD evaluated at each histogram bin's actual stress (Pm, Pb)
#     #     - STATIC FAD limit check using design stresses (Pm0, Pb0)
#     #     - NOT at fixed reference stresses
#     #     """
#     #     started_at = datetime.now()
        
#     #     # Initialize crack state
#     #     a = self.inputs.initial_crack.depth_mm
#     #     c = self.inputs.initial_crack.half_length_mm
#     #     p = self.inputs.initial_crack.embedment_mm
        
#     #     # ===================================================================
#     #     # DEBUG: Log initial state and test K calculation
#     #     # ===================================================================
#     #     logger.info(f"Initial: a={a:.3f}mm, c={c:.3f}mm, B={self.B:.1f}mm, p={p:.1f}mm")
#     #     logger.info(f"Histogram: {self.n_bins} bins, Pm range: {self.load_array[:, 0].min():.1f} - {self.load_array[:, 0].max():.1f} MPa, "
#     #                 f"Pb range: {self.load_array[:, 1].min():.1f} - {self.load_array[:, 1].max():.1f} MPa, "
#     #                 f"total cycles: {self.total_cycles_per_year:.2e}")
        
#     #     # Test K calculation with max stress from histogram
#     #     max_Pm = self.load_array[:, 0].max()
#     #     max_Pb = self.load_array[:, 1].max()
#     #     test_K90, test_K0 = self._calculate_K(a, c, p, max_Pm, max_Pb)
#     #     test_da_dN = self.paris.growth_rate_mm_per_cycle(test_K90)
#     #     logger.info(f"Test K with Pm={max_Pm:.1f}, Pb={max_Pb:.1f}: K90={test_K90:.1f} MPa*sqrt(m)m, threshold={self.paris.delta_K_th:.1f} MPa*sqrt(m)m")
#     #     logger.info(f"Test da/dN={test_da_dN:.2e} mm/cycle, will_grow={test_K90 > self.paris.delta_K_th}")
        
#     #     # Test static FAD at initial size
#     #     static_safe_init, Kr_lim_init, Lr_lim_init = self._check_static_fad_limit(a, c, p)
#     #     logger.info(f"Initial static FAD check: Kr_lim={Kr_lim_init:.4f}, Lr_lim={Lr_lim_init:.4f}, "
#     #                 f"Lr_max={self.Lr_max:.4f}, safe={static_safe_init}")
#     #     # ===================================================================
        
#     #     Nc = 0.0  # Accumulated cycles
#     #     n_hist_loops = 0
#     #     failure_mode = FailureMode.STABLE
#     #     final_Kr = 0.0
#     #     final_Lr = 0.0
        
#     #     # Track max delta K seen across all bins
#     #     max_delta_K_seen = 0.0
        
#     #     # Store initial state (use max histogram stress for initial FAD point)
#     #     if self.store_history:
#     #         initial_Kr, initial_Lr = self._calculate_fad_coordinates(a, c, p, max_Pm, max_Pb)
#     #         self.history.add_state(CrackState(
#     #             a_mm=a, c_mm=c, cycles=0, years=0,
#     #             Kr=initial_Kr, Lr=initial_Lr,
#     #             K0_mpa_sqrt_m=0, K90_mpa_sqrt_m=0,
#     #             delta_K_mpa_sqrt_mm=0, da_dN=0, dc_dN=0
#     #         ))
        
#     #     logger.debug(f"Starting crack growth: a0={a:.3f}, c0={c:.3f}, "
#     #                 f"Ntot={self.total_cycles_per_year:.0f}")
        
#     #     # ===================================================================
#     #     # MAIN CRACK GROWTH LOOP (matches MATLAB fCrackGrow6.m)
#     #     # ===================================================================
        
#     #     is_stable = True
#     #     initial_a = a  # Store for comparison
        
#     #     while is_stable and (Nc / self.total_cycles_per_year) < self.max_years:
            
#     #         # Progress callback
#     #         if progress_callback and n_hist_loops % 5 == 0:
#     #             years_so_far = Nc / self.total_cycles_per_year
#     #             progress = min(years_so_far / self.max_years, 0.99)
#     #             progress_callback(progress, f"Year {years_so_far:.1f}/{self.max_years}")
            
#     #         # ===============================================================
#     #         # STATIC FAD LIMIT CHECK (once per histogram pass)
#     #         # Matches MATLAB's Krilim/Lrilim check using Pm0, Pb0
#     #         # This ensures crack can survive DESIGN LOAD, not just histogram
#     #         # ===============================================================
#     #         static_safe, Kr_lim, Lr_lim = self._check_static_fad_limit(a, c, p)
            
#     #         if not static_safe:
#     #             is_stable = False
#     #             failure_mode = FailureMode.FAD_EXCEEDED
#     #             final_Kr = Kr_lim
#     #             final_Lr = Lr_lim
#     #             years_so_far = Nc / self.total_cycles_per_year
#     #             logger.info(
#     #                 f"Static FAD limit exceeded: Kr_lim={Kr_lim:.4f}, Lr_lim={Lr_lim:.4f} "
#     #                 f"at a={a:.4f}mm (a/B={a/self.B:.4f}), 2c={2*c:.4f}mm, year={years_so_far:.2f}"
#     #             )
#     #             break
            
#     #         # ===============================================================
#     #         # LOOP THROUGH HISTOGRAM BINS (like MATLAB: for iN=1:nRows)
#     #         # ===============================================================
            
#     #         for i_bin in range(self.n_bins):
#     #             if not is_stable:
#     #                 break
                
#     #             # MATLAB: Pm=loadHisto(iN,1); Pb0=loadHisto(iN,2);
#     #             Pm = self.load_array[i_bin, 0]  # Membrane stress RANGE (MPa)
#     #             Pb = self.load_array[i_bin, 1]  # Bending stress RANGE (MPa)
#     #             N = self.load_array[i_bin, 2]   # Cycles in this bin
                
#     #             if N <= 0 or Pm <= 0:
#     #                 continue
                
#     #             # ===========================================================
#     #             # SUB-INCREMENTS (MATLAB: for icrem=1:Increments)
#     #             # ===========================================================
                
#     #             for i_inc in range(self.n_increments):
#     #                 if not is_stable:
#     #                     break
                    
#     #                 # =======================================================
#     #                 # 1. CHECK FAD using ACTUAL HISTOGRAM STRESS
#     #                 # CRITICAL: MATLAB uses Pm, Pb from histogram, NOT fixed Pm0
#     #                 # =======================================================
                    
#     #                 # Kr, Lr = self._calculate_fad_coordinates(a, c, p, Pm, Pb)
#     #                 # final_Kr = Kr
#     #                 # final_Lr = Lr
                    
#     #                 # if not self.fad_calculator.is_point_safe(Lr, Kr):
#     #                 #     is_stable = False
#     #                 #     failure_mode = FailureMode.FAD_EXCEEDED
#     #                 #     logger.debug(f"FAD exceeded: Kr={Kr:.3f}, Lr={Lr:.3f} at Pm={Pm:.1f}")
#     #                 #     break
                    
#     #                 # =======================================================
#     #                 # 1b. CHECK STATIC FAD LIMIT (design load) - AT EVERY BIN
#     #                 # MATLAB checks Krilim/Lrilim at EVERY histogram bin,
#     #                 # not just once per year!
#     #                 # =======================================================
                    
#     #                 static_safe, Kr_lim, Lr_lim = self._check_static_fad_limit(a, c, p)
                    
#     #                 if not static_safe:
#     #                     is_stable = False
#     #                     failure_mode = FailureMode.FAD_EXCEEDED
#     #                     final_Kr = Kr_lim
#     #                     final_Lr = Lr_lim
#     #                     years_so_far = Nc / self.total_cycles_per_year
#     #                     logger.info(
#     #                         f"Static FAD limit exceeded: Kr_lim={Kr_lim:.4f}, Lr_lim={Lr_lim:.4f} "
#     #                         f"at a={a:.4f}mm (a/B={a/self.B:.4f}), 2c={2*c:.4f}mm, year={years_so_far:.2f}"
#     #                     )
#     #                     break
                    
#     #                 # =======================================================
#     #                 # 2. CHECK GEOMETRY LIMITS
#     #                 # =======================================================
                    
#     #                 geom_ok, geom_msg = check_geometry_limits(
#     #                     self.crack_location, a, c, self.B, self.W, self.ri, p
#     #                 )
#     #                 if not geom_ok:
#     #                     is_stable = False
#     #                     failure_mode = FailureMode.GEOMETRY_LIMIT
#     #                     logger.debug(f"Geometry limit: {geom_msg}")
#     #                     break
                    
#     #                 # =======================================================
#     #                 # 3. CHECK THROUGH-WALL
#     #                 # =======================================================
                    
#     #                 if a >= self.B * 0.95:
#     #                     is_stable = False
#     #                     failure_mode = FailureMode.CRACK_THROUGH
#     #                     logger.debug(f"Through-wall: a={a:.3f}, B={self.B:.3f}")
#     #                     break
                    
#     #                 # =======================================================
#     #                 # 4. CALCULATE ΔK (using histogram Pm, Pb)
#     #                 # =======================================================
                    
#     #                 K90, K0 = self._calculate_K(a, c, p, Pm, Pb)
                    
#     #                 # Track max delta K (in MPa*sqrt(m)m)
#     #                 max_delta_K_seen = max(max_delta_K_seen, K90)
                    
#     #                 # =======================================================
#     #                 # 5. CALCULATE GROWTH RATES (Paris law)
#     #                 # MATLAB: dadN = C(1)*dK90^m(1)
#     #                 # =======================================================
                    
#     #                 da_dN = self.paris.growth_rate_mm_per_cycle(K90)
#     #                 dc_dN = self.paris.growth_rate_mm_per_cycle(K0)
                    
#     #                 # =======================================================
#     #                 # 6. GROW CRACK
#     #                 # MATLAB: a = a + dadN*(loadHisto(iN,3)/Increments*Blocks)
#     #                 # =======================================================
                    
#     #                 dN = N / self.n_increments * self.n_blocks
                    
#     #                 # CRITICAL: Embedded flaws grow at both tips (2×)
#     #                 if self.crack_location in (CrackLocation.EMBEDDED, 
#     #                                             CrackLocation.EMBEDDED_PLATE):
#     #                     a += 2 * da_dN * dN
#     #                     # MATLAB also reduces embedment for embedded cracks:
#     #                     # Inp.p = Inp.p - dadN*(loadHisto(iN,3)/Increments*Blocks)
#     #                     p = max(0, p - da_dN * dN)
#     #                 else:
#     #                     a += da_dN * dN
                    
#     #                 # Length always grows at both ends
#     #                 # MATLAB: twoC = twoC + 2*dcdN*(loadHisto(iN,3)/Increments*Blocks)
#     #                 c += dc_dN * dN
                    
#     #                 # Update cycle count
#     #                 Nc += dN
                    
#     #                 # =======================================================
#     #                 # 7. STORE HISTORY
#     #                 # =======================================================
                    
#     #                 self._step_count += 1
#     #                 if self.store_history and (self._step_count % self.history_interval == 0):
#     #                     self.history.add_state(CrackState(
#     #                         a_mm=a,
#     #                         c_mm=c,
#     #                         cycles=Nc,
#     #                         years=Nc / self.total_cycles_per_year,
#     #                         Kr=Kr_lim,
#     #                         Lr=Lr_lim,
#     #                         K0_mpa_sqrt_m=K0 / math.sqrt(1000),  # Convert for display only
#     #                         K90_mpa_sqrt_m=K90 / math.sqrt(1000),  # Convert for display only
#     #                         delta_K_mpa_sqrt_mm=max(K90, K0),
#     #                         da_dN=da_dN,
#     #                         dc_dN=dc_dN,
#     #                     ))
            
#     #         # End of histogram pass
#     #         n_hist_loops += 1
            
#     #         # DEBUG: Log progress every 10 loops and static FAD margin
#     #         if n_hist_loops % 10 == 0:
#     #             static_safe_now, Kr_lim_now, Lr_lim_now = self._check_static_fad_limit(a, c, p)
#     #             logger.debug(f"Loop {n_hist_loops}: a={a:.4f}mm (grew {a - initial_a:.4f}mm), "
#     #                     f"max_ΔK={max_delta_K_seen:.1f} MPa*sqrt(m)m, "
#     #                     f"Lr_lim={Lr_lim_now:.4f} (margin={self.Lr_max - Lr_lim_now:.4f})")
            
#     #         # Safety limit (MATLAB: if nHistLoops * Blocks > 5000)
#     #         if n_hist_loops * self.n_blocks > MAX_HISTOGRAM_LOOPS:
#     #             is_stable = False
#     #             failure_mode = FailureMode.MAX_YEARS
#     #             logger.warning(f"Max histogram loops reached: {n_hist_loops}")
#     #             break
        
#     #     # Check if we hit max years
#     #     years_final = Nc / self.total_cycles_per_year
#     #     if is_stable and years_final >= self.max_years:
#     #         failure_mode = FailureMode.MAX_YEARS
        
#     #     # Store final state
#     #     if self.store_history:
#     #         self.history.add_state(CrackState(
#     #             a_mm=a, c_mm=c, cycles=Nc, years=years_final,
#     #             Kr=final_Kr, Lr=final_Lr,
#     #             K0_mpa_sqrt_m=0, K90_mpa_sqrt_m=0,
#     #             delta_K_mpa_sqrt_mm=0, da_dN=0, dc_dN=0,
#     #         ))
        
#     #     completed_at = datetime.now()
#     #     calc_time = (completed_at - started_at).total_seconds()
        
#     #     logger.info(f"Analysis complete: life={years_final:.2f} years, "
#     #             f"mode={failure_mode.value}, time={calc_time:.2f}s, "
#     #             f"final_a={a:.3f}mm (grew {a - initial_a:.3f}mm), max_ΔK={max_delta_K_seen:.1f} MPa*sqrt(m)m")
        
#     #     return CrackGrowthResult(
#     #         joint_id=self.joint_id,
#     #         final_a_mm=a,
#     #         final_2c_mm=2 * c,
#     #         cycles_to_failure=Nc,
#     #         remaining_life_years=years_final,
#     #         histogram_loops=n_hist_loops,
#     #         failure_mode=failure_mode,
#     #         final_Kr=final_Kr,
#     #         final_Lr=final_Lr,
#     #         a_over_B=a / self.B,
#     #         a_over_2c=a / (2 * c) if c > 0 else 0,
#     #         kmat_mpa_sqrt_m=self.Kmat_mpa_sqrt_m,
#     #         paris_law=self.paris,
#     #         history=self.history,
#     #         started_at=started_at.isoformat(),
#     #         completed_at=completed_at.isoformat(),
#     #         calculation_time_seconds=calc_time
#     #     )
    
#     def _calculate_K(
#         self,
#         a: float,
#         c: float,
#         p: float,
#         Pm: float,
#         Pb: float
#     ) -> Tuple[float, float]:
#         """
#         Calculate K at 90° and 0° using given stresses.
        
#         This is used for BOTH:
#         - ΔK calculation (for da/dN)
#         - Ki calculation (for FAD Kr)
        
#         MATLAB equivalent: The K calculation in evalFlawSize3.m
        
#         Args:
#             a: Crack depth (mm)
#             c: Crack half-length (mm)
#             p: Embedment depth (mm, 0 for surface cracks)
#             Pm: Membrane stress (MPa) - from histogram
#             Pb: Bending stress (MPa) - from histogram
            
#         Returns:
#             (K90_mpa_sqrt_mm, K0_mpa_sqrt_mm)
#         """
#         # Get SIF geometry factors
#         sif_result = calculate_stress_intensity(
#             crack_location=self.crack_location,
#             a=a, c=c, B=self.B, W=self.W,
#             ri=self.ri, ro=self.ro, p=p
#         )
        
#         M = sif_result.M
#         fw = sif_result.fw
#         Mm90 = sif_result.Mm90
#         Mb90 = sif_result.Mb90
#         Mm0 = sif_result.Mm0
#         Mb0 = sif_result.Mb0
        
#         # Get Mk factors
#         # CRITICAL: For 2D solution, Mk=1 at deepest point (90°)
#         Mkm90 = 1.0
#         Mkb90 = 1.0
#         Mkm0, Mkb0 = calculate_weld_Mk_factors(
#             L=self.L, B=self.B, z=0.15,
#             crack_location=self.crack_location
#         )
        
#         # Effective bending includes misalignment: Pb_eff = Pb + (km - 1) × Pm
#         Pb_eff = Pb + (self.km - 1) * Pm
        
#         # Y factors at 90° (deepest point)
#         Ym90 = M * fw * self.ktm * Mkm90 * Mm90
#         Yb90 = M * fw * self.ktb * Mkb90 * Mb90
#         Yp90 = Ym90 * Pm + Yb90 * Pb_eff
        
#         # Y factors at 0° (surface point)
#         Ym0 = M * fw * self.ktm * Mkm0 * Mm0
#         Yb0 = M * fw * self.ktb * Mkb0 * Mb0
#         Yp0 = Ym0 * Pm + Yb0 * Pb_eff
        
#         # K values (MPa*sqrt(m)m)
#         sqrt_pi_a = math.sqrt(math.pi * a)
#         K90 = Yp90 * sqrt_pi_a
#         K0 = Yp0 * sqrt_pi_a
        
#         return K90, K0
    
#     # def _calculate_fad_coordinates(
#     #     self,
#     #     a: float,
#     #     c: float,
#     #     p: float,
#     #     Pm: float,
#     #     Pb: float
#     # ) -> Tuple[float, float]:
#     #     """
#     #     Calculate FAD coordinates (Kr, Lr) using ACTUAL stresses.
        
#     #     CRITICAL FIX: This now matches MATLAB behavior where FAD is
#     #     evaluated at each histogram bin's actual stress, NOT at fixed
#     #     reference stresses (Pm0, Pb0).
        
#     #     MATLAB equivalent: evalFlawSize3.m -> Kr, Lr calculation
        
#     #     Args:
#     #         a: Crack depth (mm)
#     #         c: Crack half-length (mm)  
#     #         p: Embedment depth (mm)
#     #         Pm: Membrane stress (MPa) - ACTUAL from histogram
#     #         Pb: Bending stress (MPa) - ACTUAL from histogram
            
#     #     Returns:
#     #         (Kr, Lr) - FAD coordinates
#     #     """
#     #     # Calculate K using actual stresses
#     #     K90, K0 = self._calculate_K(a, c, p, Pm, Pb)
#     #     Ki = max(K90, K0)
        
#     #     # Effective bending with misalignment
#     #     Pb_eff = Pb + (self.km - 1) * Pm
        
#     #     # Reference stress using actual stresses
#     #     sigma_ref = calculate_reference_stress(
#     #         crack_location=self.crack_location,
#     #         a=a, c=c, B=self.B, W=self.W,
#     #         ri=self.ri, ro=self.ro,
#     #         Pm=Pm, Pb=Pb_eff, p=p
#     #     )
        
#     #     # Apply SCF to reference stress
#     #     sigma_ref_scf = sigma_ref * self.ksr
        
#     #     # FAD coordinates
#     #     Kr = Ki / self.Kmat_mpa_sqrt_mm
#     #     Lr = sigma_ref_scf / self.sigma_y
        
#     #     # DEBUG: Log FAD calculation details (only once per analysis)
#     #     if not hasattr(self, '_fad_debug_logged'):
#     #         logger.info(f"FAD DEBUG: Using actual Pm={Pm:.1f}, Pb={Pb:.1f}, km={self.km:.2f}")
#     #         logger.info(f"FAD DEBUG: Ki={Ki:.1f} MPa*sqrt(m)m, Kmat={self.Kmat_mpa_sqrt_mm:.1f} MPa*sqrt(m)m")
#     #         logger.info(f"FAD DEBUG: sigma_ref={sigma_ref:.1f}, sigma_ref_scf={sigma_ref_scf:.1f}, sigma_y={self.sigma_y:.1f}")
#     #         logger.info(f"FAD DEBUG: Kr={Kr:.3f}, Lr={Lr:.3f}, Lr_max={self.Lr_max:.3f}")
#     #         logger.info(f"FAD DEBUG: is_safe={self.fad_calculator.is_point_safe(Lr, Kr)}")
#     #         self._fad_debug_logged = True
        
#     #     return Kr, Lr

#     def _calculate_fad_coordinates(
#         self,
#         a: float,
#         c: float,
#         p: float,
#         Pm: float,
#         Pb: float
#     ) -> Tuple[float, float]:
#         """
#         Calculate FAD coordinates (Kr, Lr) using ACTUAL stresses.
#         """
#         # Calculate K using actual stresses
#         K90, K0 = self._calculate_K(a, c, p, Pm, Pb)
#         Ki = max(K90, K0)
        
#         # Effective bending with misalignment
#         Pb_eff = Pb + (self.km - 1) * Pm
        
#         # =======================================================================
#         # CRITICAL FOR EMBEDDED: MATLAB halves 'a' before reference stress
#         # evalFlawSize3.m line 80: a=a/2; then calls p106
#         # =======================================================================
#         a_for_ref_stress = a
#         if self.crack_location in (CrackLocation.EMBEDDED, CrackLocation.EMBEDDED_PLATE):
#             a_for_ref_stress = a / 2
        
#         # Reference stress using actual stresses
#         sigma_ref = calculate_reference_stress(
#             crack_location=self.crack_location,
#             a=a_for_ref_stress,  # Use halved 'a' for embedded
#             c=c, B=self.B, W=self.W,
#             ri=self.ri, ro=self.ro,
#             Pm=Pm, Pb=Pb_eff, p=p
#         )
        
#         # Apply SCF to reference stress
#         sigma_ref_scf = sigma_ref * self.ksr
        
#         # FAD coordinates
#         Kr = Ki / self.Kmat_mpa_sqrt_mm
#         Lr = sigma_ref_scf / self.sigma_y
        
#         return Kr, Lr


# def create_crack_growth_input(
#     config,  # FatigueSessionConfig
#     joint,   # JointDefinition
#     histogram: FatigueHistogram,
# ) -> CrackGrowthInput:
#     """
#     Factory function to create CrackGrowthInput with correct properties for weld type.
    
#     Args:
#         config: Session configuration
#         joint: Joint definition (determines weld type -> material/SCF selection)
#         histogram: Fatigue histogram
        
#     Returns:
#         Configured CrackGrowthInput
#     """
#     weld_type = joint.weld_type
    
#     return CrackGrowthInput(
#         joint_id=joint.joint_id,
#         geometry=config.geometry,
#         weld_geometry=config.weld_geometry,
#         material=config.get_material(weld_type),
#         scf=config.get_scf(weld_type),
#         initial_crack=joint.initial_crack,
#         crack_location=joint.crack_location,
#         weld_type=weld_type,
#         loading=config.default_loading,
#         histogram=histogram,
#         paris_law=config.get_paris_law(),
#         control=config.analysis_control,
#     )


# def run_crack_growth_analysis(
#     inputs: CrackGrowthInput,
#     progress_callback: Optional[Callable[[float, str], None]] = None
# ) -> CrackGrowthResult:
#     """
#     Convenience function to run crack growth analysis.
#     """
#     calculator = CrackGrowthCalculator(inputs)
#     return calculator.run(progress_callback)












# # # app/services/fatigue/crack_growth_calculator.py
# # """
# # Crack growth calculation engine.

# # Implements the core fCrackGrow6 algorithm from MATLAB:
# # - Cycle-by-cycle crack growth using Paris law
# # - FAD assessment at each step (using Pm0/Pb0)
# # - Geometry limit checking
# # - History recording

# # CRITICAL FIXES from MATLAB analysis:
# # 1. TWO separate K calculations: histogram stress for ΔK, Pm0/Pb0 for FAD
# # 2. km = 1.1 hardcoded (not calculated)
# # 3. Mk = 1 at deepest point (90°) for 2D solution
# # 4. Units: K in MPa*sqrt(m)m internally, Paris law uses MPa*sqrt(m)
# # 5. Embedded flaws: a grows by 2×da/dN (both tips)
# # 6. refPm differs by weld type (0.80 PP, 0.67 PF)
# # """

# # import numpy as np
# # import math
# # from dataclasses import dataclass, field
# # from typing import Optional, List, Tuple, Callable
# # from datetime import datetime
# # import logging

# # from app.services.fatigue.types import (
# #     PipeGeometry, MaterialProperties, SCFValues, WeldGeometry,
# #     ParisLawParams, InitialCrack, LoadingCondition, FatigueHistogram,
# #     AnalysisControl, CrackLocation, WeldType, FailureMode,
# #     CrackState, CrackGrowthHistory, CrackGrowthResult, FADCurve,
# #     BS7910Version,
# # )
# # from .bs7910 import (
# #     calculate_fad_curve,
# #     FADCalculator,
# # )
# # from .bs7910.stress_intensity import calculate_stress_intensity, SIFResult
# # from .bs7910.reference_stress import calculate_reference_stress
# # from .bs7910.weld_factors import calculate_weld_Mk_factors
# # from .bs7910.geometry_limits import check_geometry_limits

# # logger = logging.getLogger(__name__)


# # # ===========================================================================
# # # CONSTANTS (from MATLAB UnstableFractureInputData.m)
# # # ===========================================================================

# # KM_MISALIGNMENT = 1.1  # Hardcoded in MATLAB (from 2H report)
# # MAX_HISTOGRAM_LOOPS = 5000  # Safety limit


# # @dataclass
# # class CrackGrowthInput:
# #     """Complete input for crack growth calculation."""
# #     joint_id: str
    
# #     # Geometry
# #     geometry: PipeGeometry
# #     weld_geometry: WeldGeometry
    
# #     # Material (selected based on weld type)
# #     material: MaterialProperties
    
# #     # SCF (selected based on weld type)
# #     scf: SCFValues
    
# #     # Crack definition
# #     initial_crack: InitialCrack
# #     crack_location: CrackLocation
# #     weld_type: WeldType
    
# #     # Loading (contains separate refPm for PP and PF)
# #     loading: LoadingCondition
# #     histogram: FatigueHistogram
    
# #     # Paris law
# #     paris_law: ParisLawParams
    
# #     # Control
# #     control: AnalysisControl


# # class CrackGrowthCalculator:
# #     """
# #     Core crack growth calculator matching MATLAB fCrackGrow6.m.
    
# #     Algorithm:
# #     1. Load histogram (stress range, cycles)
# #     2. For each histogram bin:
# #        a. Calculate ΔK using histogram stress (for crack growth)
# #        b. Calculate Kr, Lr using Pm0/Pb0 (for FAD assessment)
# #        c. Check FAD failure criterion
# #        d. Calculate da/dN using Paris law
# #        e. Grow crack
# #        f. Check geometry limits
# #     3. Repeat until failure or max_years
# #     """
    
# #     def __init__(self, inputs: CrackGrowthInput):
# #         """Initialize calculator with inputs."""
# #         self.inputs = inputs
# #         self.joint_id = inputs.joint_id
        
# #         # ===================================================================
# #         # GEOMETRY
# #         # ===================================================================
# #         self.B = inputs.geometry.wall_thickness_mm
# #         self.ri = inputs.geometry.inner_radius_mm
# #         self.ro = inputs.geometry.outer_radius_mm
# #         self.W = inputs.geometry.width_mm  # Mid-wall circumference
        
# #         # ===================================================================
# #         # MATERIAL (selected by weld type in service layer)
# #         # ===================================================================
# #         self.sigma_y = inputs.material.yield_strength_mpa
# #         self.sigma_u = inputs.material.ultimate_strength_mpa
# #         self.E = inputs.material.elastic_modulus_mpa
# #         self.nu = inputs.material.poisson_ratio
        
# #         # Kmat in MPa*sqrt(m)m for direct comparison with K calculations
# #         self.Kmat_mpa_sqrt_mm = inputs.material.kmat_mpa_sqrt_mm
# #         self.Kmat_mpa_sqrt_m = inputs.material.kmat_mpa_sqrt_m
        
# #         # ===================================================================
# #         # SCF (selected by weld type)
# #         # ===================================================================
# #         self.ktm = inputs.scf.ktm
# #         self.ktb = inputs.scf.ktb
# #         self.ksr = inputs.scf.ksr
        
# #         # ===================================================================
# #         # WELD GEOMETRY
# #         # ===================================================================
# #         self.L = inputs.weld_geometry.attachment_length_mm
# #         self.e = inputs.weld_geometry.hi_low_mm
        
# #         # ===================================================================
# #         # CRACK LOCATION
# #         # ===================================================================
# #         self.crack_location = inputs.crack_location
# #         self.weld_type = inputs.weld_type
        
# #         # ===================================================================
# #         # REFERENCE STRESSES FOR FAD (Pm0, Pb0)
# #         # CRITICAL: Uses weld-type-specific refPm ratio
# #         # ===================================================================
# #         self.Pm0 = inputs.loading.get_Pm0(inputs.weld_type, self.sigma_y)
# #         self.Pb0 = inputs.loading.get_Pb0(inputs.weld_type, self.sigma_y)
        
# #         logger.debug(f"Reference stresses: Pm0={self.Pm0:.1f} MPa, Pb0={self.Pb0:.1f} MPa")
        
# #         # ===================================================================
# #         # MISALIGNMENT km = 1.1 (HARDCODED per MATLAB)
# #         # ===================================================================
# #         self.km = KM_MISALIGNMENT
        
# #         # ===================================================================
# #         # PARIS LAW
# #         # ===================================================================
# #         self.paris = inputs.paris_law
        
# #         # ===================================================================
# #         # FAD CURVE
# #         # ===================================================================
# #         self.fad_calculator = FADCalculator(
# #             inputs.material, 
# #             inputs.control.bs7910_version
# #         )
# #         self.fad_curve = self.fad_calculator.calculate()
# #         self.Lr_max = self.fad_curve.Lr_max
        
# #         logger.debug(f"FAD: Lr_max={self.Lr_max:.3f}, Kmat={self.Kmat_mpa_sqrt_m:.1f} MPa*sqrt(m)")
        
# #         # ===================================================================
# #         # HISTOGRAM
# #         # ===================================================================
# #         self.load_array = inputs.histogram.to_load_array()
# #         self.total_cycles_per_year = inputs.histogram.total_cycles
# #         self.n_bins = len(self.load_array)
        
# #         # ===================================================================
# #         # CONTROL PARAMETERS
# #         # ===================================================================
# #         self.n_blocks = inputs.control.n_blocks
# #         self.n_increments = inputs.control.n_increments
# #         self.max_years = inputs.control.max_years
# #         self.store_history = inputs.control.store_history
# #         self.history_interval = inputs.control.history_interval
        
# #         # ===================================================================
# #         # STATE
# #         # ===================================================================
# #         self.history = CrackGrowthHistory() if self.store_history else None
# #         self._step_count = 0
    
# #     # def run(self, progress_callback: Optional[Callable[[float, str], None]] = None) -> CrackGrowthResult:
# #     #     """
# #     #     Run the crack growth analysis.
        
# #     #     Implements MATLAB fCrackGrow6.m main loop.
# #     #     """
# #     #     started_at = datetime.now()
        
        
# #     #     max_Pm = self.load_array[:, 0].max()
# #     #     min_Pm = self.load_array[:, 0].min()
# #     #     logger.info(f"Histogram: {self.n_bins} bins, Pm range: {min_Pm:.1f} - {max_Pm:.1f} MPa, "
# #     #                 f"total cycles: {self.total_cycles_per_year:.2e}")
    
# #     #     # Initialize crack state
# #     #     a = self.inputs.initial_crack.depth_mm
# #     #     c = self.inputs.initial_crack.half_length_mm
# #     #     p = self.inputs.initial_crack.embedment_mm
        
# #     #     Nc = 0.0  # Accumulated cycles
# #     #     n_hist_loops = 0
# #     #     failure_mode = FailureMode.STABLE
# #     #     final_Kr = 0.0
# #     #     final_Lr = 0.0
        
# #     #     # Store initial state
# #     #     if self.store_history:
# #     #         initial_Kr, initial_Lr = self._calculate_fad_coordinates(a, c, p)
# #     #         self.history.add_state(CrackState(
# #     #             a_mm=a, c_mm=c, cycles=0, years=0,
# #     #             Kr=initial_Kr, Lr=initial_Lr,
# #     #             K0_mpa_sqrt_m=0, K90_mpa_sqrt_m=0,
# #     #             delta_K_mpa_sqrt_mm=0, da_dN=0, dc_dN=0
# #     #         ))
        
# #     #     logger.debug(f"Starting crack growth: a0={a:.3f}, c0={c:.3f}, "
# #     #                 f"Ntot={self.total_cycles_per_year:.0f}")
        
# #     #     # ===================================================================
# #     #     # MAIN CRACK GROWTH LOOP
# #     #     # ===================================================================
        
# #     #     is_stable = True
        
# #     #     while is_stable and (Nc / self.total_cycles_per_year) < self.max_years:
            
# #     #         # Progress callback
# #     #         if progress_callback and n_hist_loops % 5 == 0:
# #     #             years_so_far = Nc / self.total_cycles_per_year
# #     #             progress = min(years_so_far / self.max_years, 0.99)
# #     #             progress_callback(progress, f"Year {years_so_far:.1f}/{self.max_years}")
            
# #     #         # ===============================================================
# #     #         # LOOP THROUGH HISTOGRAM BINS
# #     #         # ===============================================================
            
# #     #         for i_bin in range(self.n_bins):
# #     #             if not is_stable:
# #     #                 break
                
# #     #             Pm = self.load_array[i_bin, 0]  # Membrane stress RANGE (MPa)
# #     #             Pb = self.load_array[i_bin, 1]  # Bending stress RANGE (MPa)
# #     #             N = self.load_array[i_bin, 2]   # Cycles in this bin
                
# #     #             if N <= 0 or Pm <= 0:
# #     #                 continue
                
# #     #             # ===========================================================
# #     #             # SUB-INCREMENTS FOR NUMERICAL STABILITY
# #     #             # ===========================================================
                
# #     #             for i_inc in range(self.n_increments):
# #     #                 if not is_stable:
# #     #                     break
                    
# #     #                 # =======================================================
# #     #                 # 1. CHECK FAD (using Pm0, Pb0)
# #     #                 # =======================================================
                    
# #     #                 Kr, Lr = self._calculate_fad_coordinates(a, c, p)
# #     #                 final_Kr = Kr
# #     #                 final_Lr = Lr
                    
# #     #                 if not self.fad_calculator.is_point_safe(Lr, Kr):
# #     #                     is_stable = False
# #     #                     failure_mode = FailureMode.FAD_EXCEEDED
# #     #                     logger.debug(f"FAD exceeded: Kr={Kr:.3f}, Lr={Lr:.3f}")
# #     #                     break
                    
# #     #                 # =======================================================
# #     #                 # 2. CHECK GEOMETRY LIMITS
# #     #                 # =======================================================
                    
# #     #                 geom_ok, geom_msg = check_geometry_limits(
# #     #                     self.crack_location, a, c, self.B, self.W, self.ri, p
# #     #                 )
# #     #                 if not geom_ok:
# #     #                     is_stable = False
# #     #                     failure_mode = FailureMode.GEOMETRY_LIMIT
# #     #                     logger.debug(f"Geometry limit: {geom_msg}")
# #     #                     break
                    
# #     #                 # =======================================================
# #     #                 # 3. CHECK THROUGH-WALL
# #     #                 # =======================================================
                    
# #     #                 if a >= self.B * 0.95:
# #     #                     is_stable = False
# #     #                     failure_mode = FailureMode.CRACK_THROUGH
# #     #                     logger.debug(f"Through-wall: a={a:.3f}, B={self.B:.3f}")
# #     #                     break
                    
# #     #                 # =======================================================
# #     #                 # 4. CALCULATE ΔK (using histogram Pm, Pb)
# #     #                 # =======================================================
                    
# #     #                 K90, K0 = self._calculate_K_for_growth(a, c, p, Pm, Pb)
                    
# #     #                 # =======================================================
# #     #                 # 5. CALCULATE GROWTH RATES
# #     #                 # =======================================================
                    
# #     #                 # Convert K from MPa*sqrt(m)m to MPa*sqrt(m) for Paris law
# #     #                 delta_K_90_sqrt_m = K90 / math.sqrt(1000)
# #     #                 delta_K_0_sqrt_m = K0 / math.sqrt(1000)
                    
# #     #                 # Paris law returns m/cycle, convert to mm/cycle
# #     #                 da_dN = self.paris.growth_rate_mm_per_cycle(delta_K_90_sqrt_m)
# #     #                 dc_dN = self.paris.growth_rate_mm_per_cycle(delta_K_0_sqrt_m)
                    
# #     #                 max_delta_K_seen = 0.0

# #     #                 # Inside the loop, after calculating delta_K_90_sqrt_m:
# #     #                 max_delta_K_seen = max(max_delta_K_seen, delta_K_90_sqrt_m)

# #     #                 if i_bin == 0 and n_hist_loops % 10 == 0:
# #     #                     logger.info(
# #     #                         f"Loop {n_hist_loops}: a={a:.3f}mm, "
# #     #                         f"ΔK90={delta_K_90_sqrt_m:.1f} MPa*sqrt(m) (threshold={self.paris.delta_K_th}), "
# #     #                         f"da/dN={da_dN:.2e} mm/cycle, Pm={Pm:.1f} MPa"
# #     #                         f"max_ΔK={max_delta_K_seen:.1f} MPa*sqrt(m) (threshold={self.paris.delta_K_th}), "
# #     #                         f"crack_grew={a > self.inputs.initial_crack.depth_mm}"
# #     #                     )

# #     #                 # =======================================================
# #     #                 # 6. GROW CRACK
# #     #                 # =======================================================
                    
# #     #                 dN = N / (self.n_increments * self.n_blocks)
                    
# #     #                 # CRITICAL: Embedded flaws grow at both tips
# #     #                 if self.crack_location in (CrackLocation.EMBEDDED, 
# #     #                                             CrackLocation.EMBEDDED_PLATE):
# #     #                     a += 2 * da_dN * dN
# #     #                 else:
# #     #                     a += da_dN * dN
                    
# #     #                 # Length always grows at both ends
# #     #                 c += dc_dN * dN
                    
# #     #                 # Update cycle count
# #     #                 Nc += dN
                    
# #     #                 # =======================================================
# #     #                 # 7. STORE HISTORY
# #     #                 # =======================================================
                    
# #     #                 self._step_count += 1
# #     #                 if self.store_history and (self._step_count % self.history_interval == 0):
# #     #                     self.history.add_state(CrackState(
# #     #                         a_mm=a,
# #     #                         c_mm=c,
# #     #                         cycles=Nc,
# #     #                         years=Nc / self.total_cycles_per_year,
# #     #                         Kr=Kr,
# #     #                         Lr=Lr,
# #     #                         K0_mpa_sqrt_m=K0 / math.sqrt(1000),
# #     #                         K90_mpa_sqrt_m=K90 / math.sqrt(1000),
# #     #                         delta_K_mpa_sqrt_mm=max(K90, K0),
# #     #                         da_dN=da_dN,
# #     #                         dc_dN=dc_dN,
# #     #                     ))
            
# #     #         # End of histogram pass
# #     #         n_hist_loops += 1
            
# #     #         # Safety limit
# #     #         if n_hist_loops * self.n_blocks > MAX_HISTOGRAM_LOOPS:
# #     #             is_stable = False
# #     #             failure_mode = FailureMode.MAX_YEARS
# #     #             logger.warning(f"Max histogram loops reached: {n_hist_loops}")
# #     #             break
        
# #     #     # Check if we hit max years
# #     #     years_final = Nc / self.total_cycles_per_year
# #     #     if is_stable and years_final >= self.max_years:
# #     #         failure_mode = FailureMode.MAX_YEARS
        
# #     #     # Store final state
# #     #     if self.store_history:
# #     #         self.history.add_state(CrackState(
# #     #             a_mm=a, c_mm=c, cycles=Nc, years=years_final,
# #     #             Kr=final_Kr, Lr=final_Lr,
# #     #             K0_mpa_sqrt_m=0, K90_mpa_sqrt_m=0,
# #     #             delta_K_mpa_sqrt_mm=0, da_dN=0, dc_dN=0,
# #     #         ))
        
# #     #     completed_at = datetime.now()
# #     #     calc_time = (completed_at - started_at).total_seconds()
        
# #     #     logger.info(f"Analysis complete: life={years_final:.2f} years, "
# #     #                f"mode={failure_mode.value}, time={calc_time:.2f}s")
        
# #     #     return CrackGrowthResult(
# #     #         joint_id=self.joint_id,
# #     #         final_a_mm=a,
# #     #         final_2c_mm=2 * c,
# #     #         cycles_to_failure=Nc,
# #     #         remaining_life_years=years_final,
# #     #         histogram_loops=n_hist_loops,
# #     #         failure_mode=failure_mode,
# #     #         final_Kr=final_Kr,
# #     #         final_Lr=final_Lr,
# #     #         a_over_B=a / self.B,
# #     #         a_over_2c=a / (2 * c) if c > 0 else 0,
# #     #         kmat_mpa_sqrt_m=self.Kmat_mpa_sqrt_m,
# #     #         paris_law=self.paris,
# #     #         history=self.history,
# #     #         started_at=started_at.isoformat(),
# #     #         completed_at=completed_at.isoformat(),
# #     #         calculation_time_seconds=calc_time
# #     #     )

# #     # def run(self, progress_callback: Optional[Callable[[float, str], None]] = None) -> CrackGrowthResult:
# #     #     """
# #     #     Run the crack growth analysis.
        
# #     #     Implements MATLAB fCrackGrow6.m main loop.
# #     #     """
# #     #     started_at = datetime.now()
        
# #     #     # Initialize crack state
# #     #     a = self.inputs.initial_crack.depth_mm
# #     #     c = self.inputs.initial_crack.half_length_mm
# #     #     p = self.inputs.initial_crack.embedment_mm
        
# #     #     # ===================================================================
# #     #     # DEBUG: Log initial state and test K calculation
# #     #     # ===================================================================
# #     #     logger.info(f"Initial: a={a:.3f}mm, c={c:.3f}mm, B={self.B:.1f}mm, p={p:.1f}mm")
# #     #     logger.info(f"Histogram: {self.n_bins} bins, Pm range: {self.load_array[:, 0].min():.1f} - {self.load_array[:, 0].max():.1f} MPa, "
# #     #                 f"total cycles: {self.total_cycles_per_year:.2e}")
        
# #     #     # Test K calculation with max stress from histogram
# #     #     max_Pm = self.load_array[:, 0].max()
# #     #     test_K90, test_K0 = self._calculate_K_for_growth(a, c, p, max_Pm, 0)
# #     #     test_K90_sqrt_m = test_K90 / math.sqrt(1000)
# #     #     logger.info(f"Test K with Pm={max_Pm:.1f}: K90={test_K90:.1f} MPa*sqrt(m)m = {test_K90_sqrt_m:.2f} MPa*sqrt(m)")
# #     #     logger.info(f"Paris threshold={self.paris.delta_K_th:.2f} MPa*sqrt(m), will_grow={test_K90_sqrt_m > self.paris.delta_K_th}")
# #     #     # ===================================================================
        
# #     #     Nc = 0.0  # Accumulated cycles
# #     #     n_hist_loops = 0
# #     #     failure_mode = FailureMode.STABLE
# #     #     final_Kr = 0.0
# #     #     final_Lr = 0.0
        
# #     #     # Track max delta K seen across all bins
# #     #     max_delta_K_seen = 0.0
        
# #     #     # Store initial state
# #     #     if self.store_history:
# #     #         initial_Kr, initial_Lr = self._calculate_fad_coordinates(a, c, p)
# #     #         self.history.add_state(CrackState(
# #     #             a_mm=a, c_mm=c, cycles=0, years=0,
# #     #             Kr=initial_Kr, Lr=initial_Lr,
# #     #             K0_mpa_sqrt_m=0, K90_mpa_sqrt_m=0,
# #     #             delta_K_mpa_sqrt_mm=0, da_dN=0, dc_dN=0
# #     #         ))
        
# #     #     logger.debug(f"Starting crack growth: a0={a:.3f}, c0={c:.3f}, "
# #     #                 f"Ntot={self.total_cycles_per_year:.0f}")
        
# #     #     # ===================================================================
# #     #     # MAIN CRACK GROWTH LOOP
# #     #     # ===================================================================
        
# #     #     is_stable = True
# #     #     initial_a = a  # Store for comparison
        
# #     #     while is_stable and (Nc / self.total_cycles_per_year) < self.max_years:
            
# #     #         # Progress callback
# #     #         if progress_callback and n_hist_loops % 5 == 0:
# #     #             years_so_far = Nc / self.total_cycles_per_year
# #     #             progress = min(years_so_far / self.max_years, 0.99)
# #     #             progress_callback(progress, f"Year {years_so_far:.1f}/{self.max_years}")
            
# #     #         # ===============================================================
# #     #         # LOOP THROUGH HISTOGRAM BINS
# #     #         # ===============================================================
            
# #     #         for i_bin in range(self.n_bins):
# #     #             if not is_stable:
# #     #                 break
                
# #     #             Pm = self.load_array[i_bin, 0]  # Membrane stress RANGE (MPa)
# #     #             Pb = self.load_array[i_bin, 1]  # Bending stress RANGE (MPa)
# #     #             N = self.load_array[i_bin, 2]   # Cycles in this bin
                
# #     #             if N <= 0 or Pm <= 0:
# #     #                 continue
                
# #     #             # ===========================================================
# #     #             # SUB-INCREMENTS FOR NUMERICAL STABILITY
# #     #             # ===========================================================
                
# #     #             for i_inc in range(self.n_increments):
# #     #                 if not is_stable:
# #     #                     break
                    
# #     #                 # =======================================================
# #     #                 # 1. CHECK FAD (using Pm0, Pb0)
# #     #                 # =======================================================
                    
# #     #                 Kr, Lr = self._calculate_fad_coordinates(a, c, p)
# #     #                 final_Kr = Kr
# #     #                 final_Lr = Lr
                    
# #     #                 if not self.fad_calculator.is_point_safe(Lr, Kr):
# #     #                     is_stable = False
# #     #                     failure_mode = FailureMode.FAD_EXCEEDED
# #     #                     logger.debug(f"FAD exceeded: Kr={Kr:.3f}, Lr={Lr:.3f}")
# #     #                     break
                    
# #     #                 # =======================================================
# #     #                 # 2. CHECK GEOMETRY LIMITS
# #     #                 # =======================================================
                    
# #     #                 geom_ok, geom_msg = check_geometry_limits(
# #     #                     self.crack_location, a, c, self.B, self.W, self.ri, p
# #     #                 )
# #     #                 if not geom_ok:
# #     #                     is_stable = False
# #     #                     failure_mode = FailureMode.GEOMETRY_LIMIT
# #     #                     logger.debug(f"Geometry limit: {geom_msg}")
# #     #                     break
                    
# #     #                 # =======================================================
# #     #                 # 3. CHECK THROUGH-WALL
# #     #                 # =======================================================
                    
# #     #                 if a >= self.B * 0.95:
# #     #                     is_stable = False
# #     #                     failure_mode = FailureMode.CRACK_THROUGH
# #     #                     logger.debug(f"Through-wall: a={a:.3f}, B={self.B:.3f}")
# #     #                     break
                    
# #     #                 # =======================================================
# #     #                 # 4. CALCULATE ΔK (using histogram Pm, Pb)
# #     #                 # =======================================================
                    
# #     #                 K90, K0 = self._calculate_K_for_growth(a, c, p, Pm, Pb)
                    
# #     #                 # =======================================================
# #     #                 # 5. CALCULATE GROWTH RATES
# #     #                 # =======================================================
                    
# #     #                 # Convert K from MPa*sqrt(m)m to MPa*sqrt(m) for Paris law
# #     #                 delta_K_90_sqrt_m = K90 / math.sqrt(1000)
# #     #                 delta_K_0_sqrt_m = K0 / math.sqrt(1000)
                    
# #     #                 # Track max delta K
# #     #                 max_delta_K_seen = max(max_delta_K_seen, delta_K_90_sqrt_m)
                    
# #     #                 # Paris law returns m/cycle, convert to mm/cycle
# #     #                 da_dN = self.paris.growth_rate_mm_per_cycle(delta_K_90_sqrt_m)
# #     #                 dc_dN = self.paris.growth_rate_mm_per_cycle(delta_K_0_sqrt_m)
                    
# #     #                 # =======================================================
# #     #                 # 6. GROW CRACK
# #     #                 # =======================================================
                    
# #     #                 dN = N / (self.n_increments * self.n_blocks)
                    
# #     #                 # CRITICAL: Embedded flaws grow at both tips
# #     #                 if self.crack_location in (CrackLocation.EMBEDDED, 
# #     #                                             CrackLocation.EMBEDDED_PLATE):
# #     #                     a += 2 * da_dN * dN
# #     #                 else:
# #     #                     a += da_dN * dN
                    
# #     #                 # Length always grows at both ends
# #     #                 c += dc_dN * dN
                    
# #     #                 # Update cycle count
# #     #                 Nc += dN
                    
# #     #                 # =======================================================
# #     #                 # 7. STORE HISTORY
# #     #                 # =======================================================
                    
# #     #                 self._step_count += 1
# #     #                 if self.store_history and (self._step_count % self.history_interval == 0):
# #     #                     self.history.add_state(CrackState(
# #     #                         a_mm=a,
# #     #                         c_mm=c,
# #     #                         cycles=Nc,
# #     #                         years=Nc / self.total_cycles_per_year,
# #     #                         Kr=Kr,
# #     #                         Lr=Lr,
# #     #                         K0_mpa_sqrt_m=K0 / math.sqrt(1000),
# #     #                         K90_mpa_sqrt_m=K90 / math.sqrt(1000),
# #     #                         delta_K_mpa_sqrt_mm=max(K90, K0),
# #     #                         da_dN=da_dN,
# #     #                         dc_dN=dc_dN,
# #     #                     ))
            
# #     #         # End of histogram pass
# #     #         n_hist_loops += 1
            
# #     #         # DEBUG: Log progress every 10 loops
# #     #         if n_hist_loops % 10 == 0:
# #     #             logger.info(f"Loop {n_hist_loops}: a={a:.4f}mm (grew {a - initial_a:.6f}mm), "
# #     #                     f"max_ΔK={max_delta_K_seen:.2f} MPa*sqrt(m), threshold={self.paris.delta_K_th:.2f}")
            
# #     #         # Safety limit
# #     #         if n_hist_loops * self.n_blocks > MAX_HISTOGRAM_LOOPS:
# #     #             is_stable = False
# #     #             failure_mode = FailureMode.MAX_YEARS
# #     #             logger.warning(f"Max histogram loops reached: {n_hist_loops}")
# #     #             break
        
# #     #     # Check if we hit max years
# #     #     years_final = Nc / self.total_cycles_per_year
# #     #     if is_stable and years_final >= self.max_years:
# #     #         failure_mode = FailureMode.MAX_YEARS
        
# #     #     # Store final state
# #     #     if self.store_history:
# #     #         self.history.add_state(CrackState(
# #     #             a_mm=a, c_mm=c, cycles=Nc, years=years_final,
# #     #             Kr=final_Kr, Lr=final_Lr,
# #     #             K0_mpa_sqrt_m=0, K90_mpa_sqrt_m=0,
# #     #             delta_K_mpa_sqrt_mm=0, da_dN=0, dc_dN=0,
# #     #         ))
        
# #     #     completed_at = datetime.now()
# #     #     calc_time = (completed_at - started_at).total_seconds()
        
# #     #     logger.info(f"Analysis complete: life={years_final:.2f} years, "
# #     #             f"mode={failure_mode.value}, time={calc_time:.2f}s, "
# #     #             f"final_a={a:.3f}mm, max_ΔK={max_delta_K_seen:.2f} MPa*sqrt(m)")
        
# #     #     return CrackGrowthResult(
# #     #         joint_id=self.joint_id,
# #     #         final_a_mm=a,
# #     #         final_2c_mm=2 * c,
# #     #         cycles_to_failure=Nc,
# #     #         remaining_life_years=years_final,
# #     #         histogram_loops=n_hist_loops,
# #     #         failure_mode=failure_mode,
# #     #         final_Kr=final_Kr,
# #     #         final_Lr=final_Lr,
# #     #         a_over_B=a / self.B,
# #     #         a_over_2c=a / (2 * c) if c > 0 else 0,
# #     #         kmat_mpa_sqrt_m=self.Kmat_mpa_sqrt_m,
# #     #         paris_law=self.paris,
# #     #         history=self.history,
# #     #         started_at=started_at.isoformat(),
# #     #         completed_at=completed_at.isoformat(),
# #     #         calculation_time_seconds=calc_time
# #     #     )


# #     def run(self, progress_callback: Optional[Callable[[float, str], None]] = None) -> CrackGrowthResult:
# #         """
# #         Run the crack growth analysis.
        
# #         Implements MATLAB fCrackGrow6.m main loop.
# #         """
# #         started_at = datetime.now()
        
# #         # Initialize crack state
# #         a = self.inputs.initial_crack.depth_mm
# #         c = self.inputs.initial_crack.half_length_mm
# #         p = self.inputs.initial_crack.embedment_mm
        
# #         # ===================================================================
# #         # DEBUG: Log initial state and test K calculation
# #         # ===================================================================
# #         logger.info(f"Initial: a={a:.3f}mm, c={c:.3f}mm, B={self.B:.1f}mm, p={p:.1f}mm")
# #         logger.info(f"Histogram: {self.n_bins} bins, Pm range: {self.load_array[:, 0].min():.1f} - {self.load_array[:, 0].max():.1f} MPa, "
# #                     f"total cycles: {self.total_cycles_per_year:.2e}")
        
# #         # Test K calculation with max stress from histogram
# #         max_Pm = self.load_array[:, 0].max()
# #         test_K90, test_K0 = self._calculate_K_for_growth(a, c, p, max_Pm, 0)
# #         test_da_dN = self.paris.growth_rate_mm_per_cycle(test_K90)
# #         logger.info(f"Test K with Pm={max_Pm:.1f}: K90={test_K90:.1f} MPa*sqrt(m)m, threshold={self.paris.delta_K_th:.1f} MPa*sqrt(m)m")
# #         logger.info(f"Test da/dN={test_da_dN:.2e} mm/cycle, will_grow={test_K90 > self.paris.delta_K_th}")
# #         # ===================================================================
        
# #         Nc = 0.0  # Accumulated cycles
# #         n_hist_loops = 0
# #         failure_mode = FailureMode.STABLE
# #         final_Kr = 0.0
# #         final_Lr = 0.0
        
# #         # Track max delta K seen across all bins
# #         max_delta_K_seen = 0.0
        
# #         # Store initial state
# #         if self.store_history:
# #             initial_Kr, initial_Lr = self._calculate_fad_coordinates(a, c, p)
# #             self.history.add_state(CrackState(
# #                 a_mm=a, c_mm=c, cycles=0, years=0,
# #                 Kr=initial_Kr, Lr=initial_Lr,
# #                 K0_mpa_sqrt_m=0, K90_mpa_sqrt_m=0,
# #                 delta_K_mpa_sqrt_mm=0, da_dN=0, dc_dN=0
# #             ))
        
# #         logger.debug(f"Starting crack growth: a0={a:.3f}, c0={c:.3f}, "
# #                     f"Ntot={self.total_cycles_per_year:.0f}")
        
# #         # ===================================================================
# #         # MAIN CRACK GROWTH LOOP
# #         # ===================================================================
        
# #         is_stable = True
# #         initial_a = a  # Store for comparison
        
# #         while is_stable and (Nc / self.total_cycles_per_year) < self.max_years:
            
# #             # Progress callback
# #             if progress_callback and n_hist_loops % 5 == 0:
# #                 years_so_far = Nc / self.total_cycles_per_year
# #                 progress = min(years_so_far / self.max_years, 0.99)
# #                 progress_callback(progress, f"Year {years_so_far:.1f}/{self.max_years}")
            
# #             # ===============================================================
# #             # LOOP THROUGH HISTOGRAM BINS
# #             # ===============================================================
            
# #             for i_bin in range(self.n_bins):
# #                 if not is_stable:
# #                     break
                
# #                 Pm = self.load_array[i_bin, 0]  # Membrane stress RANGE (MPa)
# #                 Pb = self.load_array[i_bin, 1]  # Bending stress RANGE (MPa)
# #                 N = self.load_array[i_bin, 2]   # Cycles in this bin
                
# #                 if N <= 0 or Pm <= 0:
# #                     continue
                
# #                 # ===========================================================
# #                 # SUB-INCREMENTS FOR NUMERICAL STABILITY
# #                 # ===========================================================
                
# #                 for i_inc in range(self.n_increments):
# #                     if not is_stable:
# #                         break
                    
# #                     # =======================================================
# #                     # 1. CHECK FAD (using Pm0, Pb0)
# #                     # =======================================================
                    
# #                     Kr, Lr = self._calculate_fad_coordinates(a, c, p)
# #                     final_Kr = Kr
# #                     final_Lr = Lr
                    
# #                     if not self.fad_calculator.is_point_safe(Lr, Kr):
# #                         is_stable = False
# #                         failure_mode = FailureMode.FAD_EXCEEDED
# #                         logger.debug(f"FAD exceeded: Kr={Kr:.3f}, Lr={Lr:.3f}")
# #                         break
                    
# #                     # =======================================================
# #                     # 2. CHECK GEOMETRY LIMITS
# #                     # =======================================================
                    
# #                     geom_ok, geom_msg = check_geometry_limits(
# #                         self.crack_location, a, c, self.B, self.W, self.ri, p
# #                     )
# #                     if not geom_ok:
# #                         is_stable = False
# #                         failure_mode = FailureMode.GEOMETRY_LIMIT
# #                         logger.debug(f"Geometry limit: {geom_msg}")
# #                         break
                    
# #                     # =======================================================
# #                     # 3. CHECK THROUGH-WALL
# #                     # =======================================================
                    
# #                     if a >= self.B * 0.95:
# #                         is_stable = False
# #                         failure_mode = FailureMode.CRACK_THROUGH
# #                         logger.debug(f"Through-wall: a={a:.3f}, B={self.B:.3f}")
# #                         break
                    
# #                     # =======================================================
# #                     # 4. CALCULATE ΔK (using histogram Pm, Pb)
# #                     # =======================================================
                    
# #                     K90, K0 = self._calculate_K_for_growth(a, c, p, Pm, Pb)
                    
# #                     # Track max delta K (in MPa*sqrt(m)m)
# #                     max_delta_K_seen = max(max_delta_K_seen, K90)
                    
# #                     # =======================================================
# #                     # 5. CALCULATE GROWTH RATES
# #                     # =======================================================
                    
# #                     # CRITICAL: K is in MPa*sqrt(m)m, Paris law expects MPa*sqrt(m)m
# #                     # Do NOT convert to MPa*sqrt(m) - MATLAB uses MPa*sqrt(m)m directly
# #                     da_dN = self.paris.growth_rate_mm_per_cycle(K90)
# #                     dc_dN = self.paris.growth_rate_mm_per_cycle(K0)
                    
# #                     # =======================================================
# #                     # 6. GROW CRACK
# #                     # =======================================================
                    
# #                     dN = N / (self.n_increments * self.n_blocks)
                    
# #                     # CRITICAL: Embedded flaws grow at both tips
# #                     if self.crack_location in (CrackLocation.EMBEDDED, 
# #                                                 CrackLocation.EMBEDDED_PLATE):
# #                         a += 2 * da_dN * dN
# #                     else:
# #                         a += da_dN * dN
                    
# #                     # Length always grows at both ends
# #                     c += dc_dN * dN
                    
# #                     # Update cycle count
# #                     Nc += dN
                    
# #                     # =======================================================
# #                     # 7. STORE HISTORY
# #                     # =======================================================
                    
# #                     self._step_count += 1
# #                     if self.store_history and (self._step_count % self.history_interval == 0):
# #                         self.history.add_state(CrackState(
# #                             a_mm=a,
# #                             c_mm=c,
# #                             cycles=Nc,
# #                             years=Nc / self.total_cycles_per_year,
# #                             Kr=Kr,
# #                             Lr=Lr,
# #                             K0_mpa_sqrt_m=K0 / math.sqrt(1000),  # Convert for display only
# #                             K90_mpa_sqrt_m=K90 / math.sqrt(1000),  # Convert for display only
# #                             delta_K_mpa_sqrt_mm=max(K90, K0),
# #                             da_dN=da_dN,
# #                             dc_dN=dc_dN,
# #                         ))
            
# #             # End of histogram pass
# #             n_hist_loops += 1
            
# #             # DEBUG: Log progress every 10 loops
# #             if n_hist_loops % 10 == 0:
# #                 logger.info(f"Loop {n_hist_loops}: a={a:.4f}mm (grew {a - initial_a:.4f}mm), "
# #                         f"max_ΔK={max_delta_K_seen:.1f} MPa*sqrt(m)m, threshold={self.paris.delta_K_th:.1f}")
            
# #             # Safety limit
# #             if n_hist_loops * self.n_blocks > MAX_HISTOGRAM_LOOPS:
# #                 is_stable = False
# #                 failure_mode = FailureMode.MAX_YEARS
# #                 logger.warning(f"Max histogram loops reached: {n_hist_loops}")
# #                 break
        
# #         # Check if we hit max years
# #         years_final = Nc / self.total_cycles_per_year
# #         if is_stable and years_final >= self.max_years:
# #             failure_mode = FailureMode.MAX_YEARS
        
# #         # Store final state
# #         if self.store_history:
# #             self.history.add_state(CrackState(
# #                 a_mm=a, c_mm=c, cycles=Nc, years=years_final,
# #                 Kr=final_Kr, Lr=final_Lr,
# #                 K0_mpa_sqrt_m=0, K90_mpa_sqrt_m=0,
# #                 delta_K_mpa_sqrt_mm=0, da_dN=0, dc_dN=0,
# #             ))
        
# #         completed_at = datetime.now()
# #         calc_time = (completed_at - started_at).total_seconds()
        
# #         logger.info(f"Analysis complete: life={years_final:.2f} years, "
# #                 f"mode={failure_mode.value}, time={calc_time:.2f}s, "
# #                 f"final_a={a:.3f}mm (grew {a - initial_a:.3f}mm), max_ΔK={max_delta_K_seen:.1f} MPa*sqrt(m)m")
        
# #         return CrackGrowthResult(
# #             joint_id=self.joint_id,
# #             final_a_mm=a,
# #             final_2c_mm=2 * c,
# #             cycles_to_failure=Nc,
# #             remaining_life_years=years_final,
# #             histogram_loops=n_hist_loops,
# #             failure_mode=failure_mode,
# #             final_Kr=final_Kr,
# #             final_Lr=final_Lr,
# #             a_over_B=a / self.B,
# #             a_over_2c=a / (2 * c) if c > 0 else 0,
# #             kmat_mpa_sqrt_m=self.Kmat_mpa_sqrt_m,
# #             paris_law=self.paris,
# #             history=self.history,
# #             started_at=started_at.isoformat(),
# #             completed_at=completed_at.isoformat(),
# #             calculation_time_seconds=calc_time
# #         )
    
# #     def _calculate_K_for_growth(
# #         self,
# #         a: float,
# #         c: float,
# #         p: float,
# #         Pm: float,
# #         Pb: float
# #     ) -> Tuple[float, float]:
# #         """
# #         Calculate K at 90° and 0° for crack growth using HISTOGRAM stresses.
        
# #         This is the ΔK used for da/dN calculation.
        
# #         Returns:
# #             (K90_mpa_sqrt_mm, K0_mpa_sqrt_mm)
# #         """
# #         # Get SIF geometry factors
# #         sif_result = calculate_stress_intensity(
# #             crack_location=self.crack_location,
# #             a=a, c=c, B=self.B, W=self.W,
# #             ri=self.ri, ro=self.ro, p=p
# #         )
        
# #         M = sif_result.M
# #         fw = sif_result.fw
# #         Mm90 = sif_result.Mm90
# #         Mb90 = sif_result.Mb90
# #         Mm0 = sif_result.Mm0
# #         Mb0 = sif_result.Mb0
        
# #         # Get Mk factors
# #         # CRITICAL: For 2D solution, Mk=1 at deepest point (90°)
# #         Mkm90 = 1.0
# #         Mkb90 = 1.0
# #         Mkm0, Mkb0 = calculate_weld_Mk_factors(
# #             L=self.L, B=self.B, z=0.15,
# #             crack_location=self.crack_location
# #         )
        
# #         # Effective bending includes misalignment
# #         # Pb_eff = Pb + (km - 1) × Pm
# #         Pb_eff = Pb + (self.km - 1) * Pm
        
# #         # Y factors at 90° (deepest point)
# #         Ym90 = M * fw * self.ktm * Mkm90 * Mm90
# #         Yb90 = M * fw * self.ktb * Mkb90 * Mb90
# #         Yp90 = Ym90 * Pm + Yb90 * Pb_eff
        
# #         # Y factors at 0° (surface point)
# #         Ym0 = M * fw * self.ktm * Mkm0 * Mm0
# #         Yb0 = M * fw * self.ktb * Mkb0 * Mb0
# #         Yp0 = Ym0 * Pm + Yb0 * Pb_eff
        
# #         # K values (MPa*sqrt(m)m)
# #         sqrt_pi_a = math.sqrt(math.pi * a)
# #         K90 = Yp90 * sqrt_pi_a
# #         K0 = Yp0 * sqrt_pi_a
        
# #         return K90, K0
    
# #     # def _calculate_fad_coordinates(
# #     #     self,
# #     #     a: float,
# #     #     c: float,
# #     #     p: float
# #     # ) -> Tuple[float, float]:
# #     #     """
# #     #     Calculate FAD coordinates (Kr, Lr) using REFERENCE stresses (Pm0, Pb0).
        
# #     #     This is used for failure assessment, NOT crack growth.
        
# #     #     Returns:
# #     #         (Kr, Lr)
# #     #     """
# #     #     # Get SIF geometry factors
# #     #     sif_result = calculate_stress_intensity(
# #     #         crack_location=self.crack_location,
# #     #         a=a, c=c, B=self.B, W=self.W,
# #     #         ri=self.ri, ro=self.ro, p=p
# #     #     )
        
# #     #     M = sif_result.M
# #     #     fw = sif_result.fw
# #     #     Mm90 = sif_result.Mm90
# #     #     Mb90 = sif_result.Mb90
# #     #     Mm0 = sif_result.Mm0
# #     #     Mb0 = sif_result.Mb0
        
# #     #     # Mk factors (same as growth calculation)
# #     #     Mkm90 = 1.0
# #     #     Mkb90 = 1.0
# #     #     Mkm0, Mkb0 = calculate_weld_Mk_factors(
# #     #         L=self.L, B=self.B, z=0.15,
# #     #         crack_location=self.crack_location
# #     #     )
        
# #     #     # Effective bending with misalignment
# #     #     Pb0_eff = self.Pb0 + (self.km - 1) * self.Pm0
        
# #     #     # Y factors at 90°
# #     #     Ym90 = M * fw * self.ktm * Mkm90 * Mm90
# #     #     Yb90 = M * fw * self.ktb * Mkb90 * Mb90
# #     #     Yp90 = Ym90 * self.Pm0 + Yb90 * Pb0_eff
        
# #     #     # Y factors at 0°
# #     #     Ym0 = M * fw * self.ktm * Mkm0 * Mm0
# #     #     Yb0 = M * fw * self.ktb * Mkb0 * Mb0
# #     #     Yp0 = Ym0 * self.Pm0 + Yb0 * Pb0_eff
        
# #     #     # K values (MPa*sqrt(m)m)
# #     #     sqrt_pi_a = math.sqrt(math.pi * a)
# #     #     K90 = Yp90 * sqrt_pi_a
# #     #     K0 = Yp0 * sqrt_pi_a
# #     #     Ki = max(K90, K0)
        
# #     #     # Reference stress
# #     #     sigma_ref = calculate_reference_stress(
# #     #         crack_location=self.crack_location,
# #     #         a=a, c=c, B=self.B, W=self.W,
# #     #         ri=self.ri, ro=self.ro,
# #     #         Pm=self.Pm0, Pb=Pb0_eff, p=p
# #     #     )
        
# #     #     # Apply SCF to reference stress
# #     #     sigma_ref_scf = sigma_ref * self.ksr
        
# #     #     # FAD coordinates
# #     #     Kr = Ki / self.Kmat_mpa_sqrt_mm
# #     #     Lr = sigma_ref_scf / self.sigma_y
        
# #     #     return Kr, Lr

# #     def _calculate_fad_coordinates(
# #         self,
# #         a: float,
# #         c: float,
# #         p: float
# #     ) -> Tuple[float, float]:
# #         """
# #         Calculate FAD coordinates (Kr, Lr) using REFERENCE stresses (Pm0, Pb0).
# #         """
# #         # Get SIF geometry factors
# #         sif_result = calculate_stress_intensity(
# #             crack_location=self.crack_location,
# #             a=a, c=c, B=self.B, W=self.W,
# #             ri=self.ri, ro=self.ro, p=p
# #         )
        
# #         M = sif_result.M
# #         fw = sif_result.fw
# #         Mm90 = sif_result.Mm90
# #         Mb90 = sif_result.Mb90
# #         Mm0 = sif_result.Mm0
# #         Mb0 = sif_result.Mb0
        
# #         # Mk factors
# #         Mkm90 = 1.0
# #         Mkb90 = 1.0
# #         Mkm0, Mkb0 = calculate_weld_Mk_factors(
# #             L=self.L, B=self.B, z=0.15,
# #             crack_location=self.crack_location
# #         )
        
# #         # Effective bending with misalignment
# #         Pb0_eff = self.Pb0 + (self.km - 1) * self.Pm0
        
# #         # Y factors at 90°
# #         Ym90 = M * fw * self.ktm * Mkm90 * Mm90
# #         Yb90 = M * fw * self.ktb * Mkb90 * Mb90
# #         Yp90 = Ym90 * self.Pm0 + Yb90 * Pb0_eff
        
# #         # Y factors at 0°
# #         Ym0 = M * fw * self.ktm * Mkm0 * Mm0
# #         Yb0 = M * fw * self.ktb * Mkb0 * Mb0
# #         Yp0 = Ym0 * self.Pm0 + Yb0 * Pb0_eff
        
# #         # K values (MPa*sqrt(m)m)
# #         sqrt_pi_a = math.sqrt(math.pi * a)
# #         K90 = Yp90 * sqrt_pi_a
# #         K0 = Yp0 * sqrt_pi_a
# #         Ki = max(K90, K0)
        
# #         # Reference stress
# #         sigma_ref = calculate_reference_stress(
# #             crack_location=self.crack_location,
# #             a=a, c=c, B=self.B, W=self.W,
# #             ri=self.ri, ro=self.ro,
# #             Pm=self.Pm0, Pb=Pb0_eff, p=p
# #         )
        
# #         # Apply SCF to reference stress
# #         sigma_ref_scf = sigma_ref * self.ksr
        
# #         # FAD coordinates
# #         Kr = Ki / self.Kmat_mpa_sqrt_mm
# #         Lr = sigma_ref_scf / self.sigma_y
        
# #         # DEBUG: Log FAD calculation details
# #         if not hasattr(self, '_fad_debug_logged'):
# #             logger.info(f"FAD DEBUG: Pm0={self.Pm0:.1f}, Pb0={self.Pb0:.1f}, km={self.km:.2f}")
# #             logger.info(f"FAD DEBUG: Ki={Ki:.1f} MPa*sqrt(m)m, Kmat={self.Kmat_mpa_sqrt_mm:.1f} MPa*sqrt(m)m")
# #             logger.info(f"FAD DEBUG: sigma_ref={sigma_ref:.1f}, sigma_ref_scf={sigma_ref_scf:.1f}, sigma_y={self.sigma_y:.1f}")
# #             logger.info(f"FAD DEBUG: Kr={Kr:.3f}, Lr={Lr:.3f}, Lr_max={self.Lr_max:.3f}")
# #             logger.info(f"FAD DEBUG: is_safe={self.fad_calculator.is_point_safe(Lr, Kr)}")
# #             self._fad_debug_logged = True
        
# #         return Kr, Lr


# # def create_crack_growth_input(
# #     config,  # FatigueSessionConfig
# #     joint,   # JointDefinition
# #     histogram: FatigueHistogram,
# # ) -> CrackGrowthInput:
# #     """
# #     Factory function to create CrackGrowthInput with correct properties for weld type.
    
# #     Args:
# #         config: Session configuration
# #         joint: Joint definition (determines weld type -> material/SCF selection)
# #         histogram: Fatigue histogram
        
# #     Returns:
# #         Configured CrackGrowthInput
# #     """
# #     weld_type = joint.weld_type
    
# #     return CrackGrowthInput(
# #         joint_id=joint.joint_id,
# #         geometry=config.geometry,
# #         weld_geometry=config.weld_geometry,
# #         material=config.get_material(weld_type),
# #         scf=config.get_scf(weld_type),
# #         initial_crack=joint.initial_crack,
# #         crack_location=joint.crack_location,
# #         weld_type=weld_type,
# #         loading=config.default_loading,
# #         histogram=histogram,
# #         paris_law=config.get_paris_law(),
# #         control=config.analysis_control,
# #     )


# # def run_crack_growth_analysis(
# #     inputs: CrackGrowthInput,
# #     progress_callback: Optional[Callable[[float, str], None]] = None
# # ) -> CrackGrowthResult:
# #     """
# #     Convenience function to run crack growth analysis.
# #     """
# #     calculator = CrackGrowthCalculator(inputs)
# #     return calculator.run(progress_callback)














# # # # app/services/fatigue/crack_growth_calculator.py
# # # """
# # # Crack growth calculation engine.

# # # Implements the core fCrackGrow6 algorithm from MATLAB:
# # # - Cycle-by-cycle crack growth using Paris law
# # # - FAD assessment at each step
# # # - Geometry limit checking
# # # - History recording

# # # This is the computational heart of the fatigue module.
# # # """

# # # import numpy as np
# # # from dataclasses import dataclass, field
# # # from typing import Optional, List, Tuple, Callable
# # # from datetime import datetime
# # # import logging

# # # from app.services.fatigue.types import (
# # #     PipeGeometry, MaterialProperties, SCFValues, WeldGeometry,
# # #     ParisLawParams, InitialCrack, LoadingCondition, FatigueHistogram,
# # #     AnalysisControl, CrackLocation, WeldType, FailureMode,
# # #     CrackState, CrackGrowthHistory, CrackGrowthResult, FADCurve,
# # #     BS7910Version,
# # # )
# # # from .bs7910 import (
# # #     calculate_fad_curve,
# # #     calculate_stress_intensity,
# # #     calculate_reference_stress,
# # #     calculate_weld_Mk_factor,
# # #     FADCalculator,
# # # )
# # # from .bs7910.misalignment import calculate_misalignment_stress

# # # logger = logging.getLogger(__name__)


# # # @dataclass
# # # class CrackGrowthInput:
# # #     """Complete input for crack growth calculation."""
# # #     joint_id: str
    
# # #     # Geometry
# # #     geometry: PipeGeometry
# # #     weld_geometry: WeldGeometry
    
# # #     # Material
# # #     material: MaterialProperties
    
# # #     # SCF
# # #     scf: SCFValues
    
# # #     # Crack definition
# # #     initial_crack: InitialCrack
# # #     crack_location: CrackLocation
    
# # #     # Loading
# # #     loading: LoadingCondition
# # #     histogram: FatigueHistogram
    
# # #     # Paris law
# # #     paris_law: ParisLawParams
    
# # #     # Control
# # #     control: AnalysisControl


# # # class CrackGrowthCalculator:
# # #     """
# # #     Core crack growth calculator.
    
# # #     Implements the fCrackGrow6 algorithm:
# # #     1. Load histogram (stress range, cycles)
# # #     2. For each histogram bin:
# # #        - Calculate ΔK at crack tip
# # #        - Calculate da/dN using Paris law
# # #        - Grow crack by da = (da/dN) * N
# # #        - Check FAD failure criterion
# # #        - Check geometry limits
# # #     3. Repeat for multiple years until failure or max_years
    
# # #     Based on MATLAB fCrackGrow6.m
# # #     """
    
# # #     def __init__(self, inputs: CrackGrowthInput):
# # #         """Initialize calculator with inputs."""
# # #         self.inputs = inputs
# # #         self.joint_id = inputs.joint_id
        
# # #         # Extract commonly used values
# # #         self.B = inputs.geometry.wall_thickness_mm
# # #         self.Ri = inputs.geometry.inner_radius_mm
# # #         self.Ro = inputs.geometry.outer_radius_mm
# # #         self.W = inputs.geometry.width_mm  # Circumference
        
# # #         self.sigma_y = inputs.material.yield_strength_mpa
# # #         self.sigma_u = inputs.material.ultimate_strength_mpa
# # #         self.kmat = inputs.material.kmat_mpa_sqrt_m
        
# # #         self.ktm = inputs.scf.ktm
# # #         self.ktb = inputs.scf.ktb
# # #         self.ksr = inputs.scf.ksr
        
# # #         self.L = inputs.weld_geometry.attachment_length_mm
# # #         self.e = inputs.weld_geometry.hi_low_mm
        
# # #         self.location = inputs.crack_location.matlab_name
        
# # #         # Reference stresses
# # #         self.Pm0 = inputs.loading.get_ref_membrane(self.sigma_y)
# # #         self.Pb0 = inputs.loading.get_ref_bending(self.sigma_y)
        
# # #         # Paris law
# # #         self.paris = inputs.paris_law
        
# # #         # FAD curve
# # #         self.fad_calculator = FADCalculator(
# # #             inputs.material, 
# # #             inputs.control.bs7910_version
# # #         )
# # #         self.fad_curve = self.fad_calculator.calculate()
        
# # #         # Load array from histogram
# # #         self.load_array = inputs.histogram.to_load_array()
# # #         self.total_cycles_per_year = inputs.histogram.total_cycles
        
# # #         # Control parameters
# # #         self.n_blocks = inputs.control.n_blocks
# # #         self.n_increments = inputs.control.n_increments
# # #         self.max_years = inputs.control.max_years
# # #         self.store_history = inputs.control.store_history
# # #         self.history_interval = inputs.control.history_interval
        
# # #         # State
# # #         self.history = CrackGrowthHistory() if self.store_history else None
# # #         self._step_count = 0
    
# # #     def run(self, progress_callback: Optional[Callable[[float, str], None]] = None) -> CrackGrowthResult:
# # #         """
# # #         Run the crack growth analysis.
        
# # #         Args:
# # #             progress_callback: Optional callback(progress: 0-1, message: str)
            
# # #         Returns:
# # #             CrackGrowthResult with final state and history
# # #         """
# # #         started_at = datetime.now()
        
# # #         # Initialize crack state
# # #         a = self.inputs.initial_crack.depth_mm
# # #         c = self.inputs.initial_crack.half_length_mm
# # #         p = self.inputs.initial_crack.embedment_mm
        
# # #         total_cycles = 0.0
# # #         years = 0.0
# # #         histogram_loops = 0
# # #         failure_mode = FailureMode.STABLE
        
# # #         # Store initial state
# # #         initial_state = self._evaluate_state(a, c, p, 0, 0, 0, 0)
# # #         if self.store_history:
# # #             self.history.add_state(initial_state)
        
# # #         # Main loop - iterate through years
# # #         try:
# # #             while years < self.max_years:
# # #                 histogram_loops += 1
                
# # #                 if progress_callback:
# # #                     progress = years / self.max_years
# # #                     progress_callback(progress, f"Year {years:.1f}/{self.max_years}")
                
# # #                 # Process one complete histogram (one year of loading)
# # #                 a, c, cycles_this_year, failure_mode = self._process_histogram(
# # #                     a, c, p, total_cycles, years
# # #                 )
                
# # #                 total_cycles += cycles_this_year
# # #                 years = total_cycles / self.total_cycles_per_year
                
# # #                 # Check for failure
# # #                 if failure_mode != FailureMode.STABLE:
# # #                     break
                
# # #                 # Check geometry limits
# # #                 failure_mode = self._check_geometry_limits(a, c)
# # #                 if failure_mode != FailureMode.STABLE:
# # #                     break
        
# # #         except Exception as e:
# # #             logger.error(f"Crack growth calculation failed: {e}")
# # #             return CrackGrowthResult(
# # #                 joint_id=self.joint_id,
# # #                 final_a_mm=a,
# # #                 final_2c_mm=2*c,
# # #                 cycles_to_failure=total_cycles,
# # #                 remaining_life_years=years,
# # #                 histogram_loops=histogram_loops,
# # #                 failure_mode=FailureMode.STABLE,
# # #                 final_Kr=0,
# # #                 final_Lr=0,
# # #                 a_over_B=a/self.B,
# # #                 a_over_2c=a/(2*c) if c > 0 else 0,
# # #                 kmat_mpa_sqrt_m=self.kmat,
# # #                 paris_law=self.paris,
# # #                 history=self.history,
# # #                 started_at=started_at.isoformat(),
# # #                 completed_at=datetime.now().isoformat(),
# # #                 error_message=str(e)
# # #             )
        
# # #         completed_at = datetime.now()
# # #         calc_time = (completed_at - started_at).total_seconds()
        
# # #         # Get final FAD state
# # #         final_state = self._evaluate_state(a, c, p, total_cycles, years, 0, 0)
        
# # #         return CrackGrowthResult(
# # #             joint_id=self.joint_id,
# # #             final_a_mm=a,
# # #             final_2c_mm=2*c,
# # #             cycles_to_failure=total_cycles,
# # #             remaining_life_years=years,
# # #             histogram_loops=histogram_loops,
# # #             failure_mode=failure_mode,
# # #             final_Kr=final_state.Kr,
# # #             final_Lr=final_state.Lr,
# # #             a_over_B=a/self.B,
# # #             a_over_2c=a/(2*c) if c > 0 else 0,
# # #             kmat_mpa_sqrt_m=self.kmat,
# # #             paris_law=self.paris,
# # #             history=self.history,
# # #             started_at=started_at.isoformat(),
# # #             completed_at=completed_at.isoformat(),
# # #             calculation_time_seconds=calc_time
# # #         )
    
# # #     def _process_histogram(
# # #         self, 
# # #         a: float, 
# # #         c: float, 
# # #         p: float,
# # #         total_cycles: float,
# # #         years: float
# # #     ) -> Tuple[float, float, float, FailureMode]:
# # #         """
# # #         Process one complete histogram cycle (one year).
        
# # #         Args:
# # #             a: Current crack depth
# # #             c: Current crack half-length
# # #             p: Embedment depth
# # #             total_cycles: Accumulated cycles so far
# # #             years: Accumulated years so far
            
# # #         Returns:
# # #             (new_a, new_c, cycles_this_year, failure_mode)
# # #         """
# # #         cycles_this_year = 0.0
        
# # #         # Iterate through each histogram bin
# # #         for i in range(len(self.load_array)):
# # #             Pm_range = self.load_array[i, 0]  # Stress range (already 2× amplitude)
# # #             Pb_range = self.load_array[i, 1]  # Bending range (usually 0)
# # #             N_cycles = self.load_array[i, 2]  # Number of cycles
            
# # #             if N_cycles <= 0 or Pm_range <= 0:
# # #                 continue
            
# # #             # Divide bin into increments for accuracy
# # #             n_inc = max(1, min(self.n_increments, int(N_cycles / 1000)))
# # #             cycles_per_inc = N_cycles / n_inc
            
# # #             for j in range(n_inc):
# # #                 # Calculate stress intensity factor range
# # #                 delta_K_0, delta_K_90 = self._calculate_delta_K(
# # #                     a, c, p, Pm_range, Pb_range
# # #                 )
                
# # #                 # Use maximum ΔK for growth
# # #                 delta_K = max(delta_K_0, delta_K_90)
                
# # #                 # Calculate growth rates
# # #                 da_dN = self.paris.growth_rate(delta_K_90)  # Depth grows with K_90
# # #                 dc_dN = self.paris.growth_rate(delta_K_0)   # Length grows with K_0
                
# # #                 # Grow crack
# # #                 da = da_dN * cycles_per_inc
# # #                 dc = dc_dN * cycles_per_inc
                
# # #                 a += da
# # #                 c += dc
                
# # #                 cycles_this_year += cycles_per_inc
# # #                 current_cycles = total_cycles + cycles_this_year
# # #                 current_years = current_cycles / self.total_cycles_per_year
                
# # #                 # Store history periodically
# # #                 self._step_count += 1
# # #                 if self.store_history and (self._step_count % self.history_interval == 0):
# # #                     state = self._evaluate_state(
# # #                         a, c, p, current_cycles, current_years,
# # #                         da_dN, dc_dN
# # #                     )
# # #                     self.history.add_state(state)
                
# # #                 # Check FAD failure (using reference stresses)
# # #                 failure_mode = self._check_fad_failure(a, c, p)
# # #                 if failure_mode != FailureMode.STABLE:
# # #                     return a, c, cycles_this_year, failure_mode
                
# # #                 # Check geometry limits
# # #                 failure_mode = self._check_geometry_limits(a, c)
# # #                 if failure_mode != FailureMode.STABLE:
# # #                     return a, c, cycles_this_year, failure_mode
        
# # #         return a, c, cycles_this_year, FailureMode.STABLE
    
# # #     def _calculate_delta_K(
# # #         self,
# # #         a: float,
# # #         c: float,
# # #         p: float,
# # #         Pm_range: float,
# # #         Pb_range: float
# # #     ) -> Tuple[float, float]:
# # #         """
# # #         Calculate stress intensity factor range ΔK.
        
# # #         Args:
# # #             a: Crack depth
# # #             c: Crack half-length
# # #             p: Embedment depth
# # #             Pm_range: Membrane stress range
# # #             Pb_range: Bending stress range
            
# # #         Returns:
# # #             (delta_K_0, delta_K_90) in MPa*sqrt(m)m
# # #         """
# # #         # Apply SCF to stresses
# # #         Pm_eff = self.ktm * Pm_range
# # #         Pb_eff = self.ktb * Pb_range
        
# # #         # Add misalignment bending if applicable
# # #         if self.e > 0 and self.location in ('INTERNAL', 'EXTERNAL'):
# # #             Pb_mis = calculate_misalignment_stress(
# # #                 self.B, self.Ri, self.e, Pm_range, self.location
# # #             )
# # #             Pb_eff += abs(Pb_mis)
        
# # #         # Calculate Mk factor for weld toe
# # #         if self.location in ('INTERNAL', 'EXTERNAL'):
# # #             Mk_0 = calculate_weld_Mk_factor(
# # #                 a, c, self.B, self.Ri, self.L, self.location, 0
# # #             )
# # #             Mk_90 = calculate_weld_Mk_factor(
# # #                 a, c, self.B, self.Ri, self.L, self.location, 90
# # #             )
# # #         else:
# # #             Mk_0 = Mk_90 = 1.0
        
# # #         # Calculate K using BS7910 solutions
# # #         result = calculate_stress_intensity(
# # #             a=a,
# # #             c=c,
# # #             B=self.B,
# # #             Ri=self.Ri,
# # #             Pm=Pm_eff,
# # #             Pb=Pb_eff,
# # #             location=self.location,
# # #             p=p,
# # #             Mk=1.0  # We apply Mk separately
# # #         )
        
# # #         # Apply Mk factors
# # #         K_0 = result.K_0 * Mk_0
# # #         K_90 = result.K_90 * Mk_90
        
# # #         return K_0, K_90
    
# # #     def _calculate_K_and_sigma_ref(
# # #         self,
# # #         a: float,
# # #         c: float,
# # #         p: float,
# # #         Pm: float,
# # #         Pb: float
# # #     ) -> Tuple[float, float]:
# # #         """
# # #         Calculate K and reference stress for FAD assessment.
        
# # #         Uses reference stresses (Pm0, Pb0) for limit load.
        
# # #         Returns:
# # #             (K_max, sigma_ref)
# # #         """
# # #         # Apply SCF
# # #         Pm_eff = self.ktm * Pm
# # #         Pb_eff = self.ktb * Pb
        
# # #         # Mk factor
# # #         if self.location in ('INTERNAL', 'EXTERNAL'):
# # #             Mk = calculate_weld_Mk_factor(
# # #                 a, c, self.B, self.Ri, self.L, self.location, 90
# # #             )
# # #         else:
# # #             Mk = 1.0
        
# # #         # K calculation
# # #         result = calculate_stress_intensity(
# # #             a=a, c=c, B=self.B, Ri=self.Ri,
# # #             Pm=Pm_eff, Pb=Pb_eff,
# # #             location=self.location, p=p, Mk=Mk
# # #         )
# # #         K_max = result.K_max
        
# # #         # Reference stress using limit stresses
# # #         sigma_ref = calculate_reference_stress(
# # #             a=a, c=c, B=self.B, Ri=self.Ri,
# # #             Pm=self.Pm0, Pb=self.Pb0,
# # #             sigma_y=self.sigma_y,
# # #             location=self.location, p=p,
# # #             ktsr=self.ksr
# # #         )
        
# # #         return K_max, sigma_ref
    
# # #     def _check_fad_failure(self, a: float, c: float, p: float) -> FailureMode:
# # #         """
# # #         Check if current crack state exceeds FAD.
        
# # #         Returns:
# # #             FailureMode.FAD_EXCEEDED if outside FAD, else STABLE
# # #         """
# # #         # Calculate Kr and Lr using reference stresses
# # #         K_max, sigma_ref = self._calculate_K_and_sigma_ref(
# # #             a, c, p, self.Pm0, self.Pb0
# # #         )
        
# # #         # Kr = K / Kmat
# # #         Kr = K_max / (self.kmat * np.sqrt(1000))  # Convert Kmat to MPa*sqrt(m)m
        
# # #         # Lr = σref / σy
# # #         Lr = sigma_ref / self.sigma_y
        
# # #         # Check if inside FAD
# # #         if not self.fad_calculator.is_point_safe(Lr, Kr):
# # #             return FailureMode.FAD_EXCEEDED
        
# # #         return FailureMode.STABLE
    
# # #     def _check_geometry_limits(self, a: float, c: float) -> FailureMode:
# # #         """
# # #         Check BS7910 geometry limits.
        
# # #         Returns:
# # #             FailureMode indicating limit exceeded, or STABLE
# # #         """
# # #         # Through-wall check
# # #         if a >= self.B:
# # #             return FailureMode.CRACK_THROUGH
        
# # #         # a/B limit (typically 0.8 for surface flaws)
# # #         if a / self.B > 0.8:
# # #             return FailureMode.GEOMETRY_LIMIT
        
# # #         # 2c/W limit
# # #         two_c = 2 * c
# # #         if two_c / self.W > 0.8:
# # #             return FailureMode.GEOMETRY_LIMIT
        
# # #         # Aspect ratio check
# # #         a_over_c = a / c if c > 0 else 1.0
# # #         if a_over_c > 2.0:  # Very deep narrow crack - unusual
# # #             return FailureMode.GEOMETRY_LIMIT
        
# # #         return FailureMode.STABLE
    
# # #     def _evaluate_state(
# # #         self,
# # #         a: float,
# # #         c: float,
# # #         p: float,
# # #         cycles: float,
# # #         years: float,
# # #         da_dN: float,
# # #         dc_dN: float
# # #     ) -> CrackState:
# # #         """
# # #         Evaluate complete crack state for history recording.
# # #         """
# # #         # Calculate K and sigma_ref
# # #         K_max, sigma_ref = self._calculate_K_and_sigma_ref(
# # #             a, c, p, self.Pm0, self.Pb0
# # #         )
        
# # #         # Get K at 0° and 90°
# # #         result = calculate_stress_intensity(
# # #             a=a, c=c, B=self.B, Ri=self.Ri,
# # #             Pm=self.ktm * self.Pm0, Pb=self.ktb * self.Pb0,
# # #             location=self.location, p=p, Mk=1.0
# # #         )
        
# # #         # FAD coordinates
# # #         Kr = K_max / (self.kmat * np.sqrt(1000))
# # #         Lr = sigma_ref / self.sigma_y
        
# # #         # ΔK for current stress (approximate using reference)
# # #         delta_K = max(result.K_0, result.K_90)
        
# # #         return CrackState(
# # #             a_mm=a,
# # #             c_mm=c,
# # #             cycles=cycles,
# # #             years=years,
# # #             Kr=Kr,
# # #             Lr=Lr,
# # #             K0_mpa_sqrt_m=result.K_0 / np.sqrt(1000),
# # #             K90_mpa_sqrt_m=result.K_90 / np.sqrt(1000),
# # #             delta_K_mpa_sqrt_mm=delta_K,
# # #             da_dN=da_dN,
# # #             dc_dN=dc_dN
# # #         )


# # # def run_crack_growth_analysis(
# # #     inputs: CrackGrowthInput,
# # #     progress_callback: Optional[Callable[[float, str], None]] = None
# # # ) -> CrackGrowthResult:
# # #     """
# # #     Convenience function to run crack growth analysis.
    
# # #     Args:
# # #         inputs: Complete analysis inputs
# # #         progress_callback: Optional progress callback
        
# # #     Returns:
# # #         CrackGrowthResult
# # #     """
# # #     calculator = CrackGrowthCalculator(inputs)
# # #     return calculator.run(progress_callback)










# app/services/fatigue/crack_growth_calculator.py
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

from app.services.fatigue.types import (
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
        
        logger.warning(f"DEBUG INIT: crack_location={inputs.crack_location}")
        logger.warning(f"DEBUG INIT: crack_location.value={inputs.crack_location.value}")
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
        
        # =======================================================================
        # STATIC DESIGN STRESSES FOR FAD LIMIT CHECK
        # 
        # MATLAB UnstableFractureInputData.m:
        #   Yield = [555 529];  % [pipe-pipe, pipe-flange]
        #   Pm0 = 0.8 * 555;    % = 444 MPa (always uses pipe-pipe yield)
        #   Pb0 = 0;
        #
        # MATLAB evalFlawSize3.m lines 24-25:
        #   Pm0 = Inp.Pm0;
        #   Pb0 = Inp.Pb0;
        #
        # INCONSISTENCY NOTE: MATLAB hardcodes 555 for Pm0 calculation regardless
        # of weld type. We match this behavior exactly.
        # =======================================================================
        design_yield_for_pm0 = 555.0  # MPa - MUST match MATLAB's value
        self.Pm0 = inputs.loading.get_Pm0()      
        self.Pb0 = inputs.loading.get_Pb0()      
        self.km = inputs.loading.km_misalignment
        
        logger.info(f"Static FAD design stresses: Pm0={self.Pm0:.1f} MPa, Pb0={self.Pb0:.1f} MPa")
        
        # =======================================================================
        # SCF (from MATLAB Inp.SCF_SR, Inp.SCF_ktm, Inp.SCF_ktb)
        # evalFlawSize3.m line 16-17: ktm = SCF(2); ktb = SCF(3);
        # evalFlawSize3.m line 103: srefcf = srefcf * SCF(1);
        # =======================================================================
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
        
        logger.warning(f"Paris: C1={self.paris.C1}, m1={self.paris.m1}, "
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
        
        logger.warning(f"HIGH STRESS BINS (Lr > 1.0 region):")
        for i in range(max(0, self.n_bins - 15), self.n_bins):
            Pm = self.load_array[i, 0]
            N = self.load_array[i, 2]
            est_Lr = (Pm * self.ksr) / self.sigma_y  # Rough approximation
            logger.warning(f"  Bin {i}: Pm={Pm:.4f} MPa, N={N:.0f}, est_Lr~{est_Lr:.3f}")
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
        
        print("\n========== PYTHON INPUT VALUES ==========")
        print("GEOMETRY:")
        print(f"  B (wall thickness) = {self.B:.6f} mm")
        print(f"  ri (inner radius) = {self.ri:.6f} mm")
        print(f"  ro (outer radius) = {self.ro:.6f} mm")
        print(f"  W (width) = {self.W:.6f} mm")
        print(f"  L (weld length) = {self.L:.6f} mm")
        print(f"  e (hi-low) = {self.e:.6f} mm")
        
        print("\nMATERIAL:")
        print(f"  sigma_y (yield) = {self.sigma_y:.6f} MPa")
        print(f"  sigma_u (ultimate) = {self.sigma_u:.6f} MPa")
        print(f"  E (modulus) = {self.E:.6f} MPa")
        print(f"  nu (poisson) = {self.nu:.6f}")
        print(f"  Kmat = {self.Kmat_mpa_sqrt_mm:.6f} MPa*sqrt(mm)")
        
        print("\nSCF:")
        print(f"  ktm = {self.ktm:.6f}")
        print(f"  ktb = {self.ktb:.6f}")
        print(f"  ksr = {self.ksr:.6f}")
        
        print("\nSTATIC DESIGN:")
        print(f"  Pm0 = {self.Pm0:.6f} MPa")
        print(f"  Pb0 = {self.Pb0:.6f} MPa")
        
        print("\nPARIS LAW:")
        print(f"  C1 = {self.paris.C1:.6e}")
        print(f"  C2 = {self.paris.C2:.6e}")
        print(f"  m1 = {self.paris.m1:.6f}")
        print(f"  m2 = {self.paris.m2:.6f}")
        print(f"  delta_K_th = {self.paris.delta_K_th:.6f}")
        print(f"  delta_K_transition = {self.paris.delta_K_transition:.6f}")
        
        print("\nCONTROL:")
        print(f"  n_blocks = {self.n_blocks}")
        print(f"  n_increments = {self.n_increments}")
        print(f"  max_years = {self.max_years}")
        
        print("\nCRACK:")
        print(f"  a0 = {self.inputs.initial_crack.depth_mm:.6f} mm")
        print(f"  c0 (half-length) = {self.inputs.initial_crack.half_length_mm:.6f} mm")
        print(f"  2c0 = {self.inputs.initial_crack.length_mm:.6f} mm")
        print(f"  p (embedment) = {self.inputs.initial_crack.embedment_mm:.6f} mm")
        print(f"  crack_location = {self.crack_location.value}")
        
        print("\nHISTOGRAM:")
        print(f"  Bins = {self.n_bins}")
        print(f"  Pm range = [{self.load_array[:, 0].min():.6f}, {self.load_array[:, 0].max():.6f}] MPa")
        print(f"  Pb range = [{self.load_array[:, 1].min():.6f}, {self.load_array[:, 1].max():.6f}] MPa")
        print(f"  Ntot = {self.total_cycles_per_year:.6e} cycles/year")
        print(f"  First bin: Pm={self.load_array[0, 0]:.6f}, Pb={self.load_array[0, 1]:.6f}, N={self.load_array[0, 2]:.0f}")
        print(f"  Last bin: Pm={self.load_array[-1, 0]:.6f}, Pb={self.load_array[-1, 1]:.6f}, N={self.load_array[-1, 2]:.0f}")
        print("==========================================\n")

        # =======================================================================
        # INITIALIZE CRACK STATE
        # MATLAB fCrackGrow6.m lines 70-73:
        #   a = a0;
        #   twoC = twoC0;
        #   Nc = 0;
        #   nHistLoops = 0;
        # =======================================================================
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
        
        # =======================================================================
        # MAIN CRACK GROWTH LOOP
        # 
        # MATLAB fCrackGrow6.m structure:
        #   while in
        #       if accumLife < 60
        #           for icrem = 1:Increments
        #               for iN = 1:nRows
        #                   ... process bin ...
        #               end
        #           end
        #       else
        #           in = 0
        #       end
        #       nHistLoops = nHistLoops + 1
        #       if nHistLoops * Blocks > 5000: in = 0
        #   end
        # =======================================================================
        # logger.warning(f"HISTOGRAM BINS 80-95:")
        # for i in range(80, min(96, self.n_bins)):
        #     logger.warning(f"  Bin {i}: Pm={self.load_array[i,0]:.6f}, N={self.load_array[i,2]:.0f}")
        is_stable = True  # MATLAB: in = 1
        logger.warning(f"FAD: Lr_max={self.Lr_max:.6f}, sigma_y={self.sigma_y:.1f}, sigma_u={self.sigma_u:.1f}")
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
                    
                    # ===========================================================
                    # GET HISTOGRAM STRESSES
                    # MATLAB fCrackGrow6.m lines 92-93:
                    #   Pm = loadHisto(iN,1);
                    #   Pb0 = loadHisto(iN,2);
                    # ===========================================================
                    Pm = self.load_array[i_bin, 0]   # Membrane stress range (MPa)
                    Pb = self.load_array[i_bin, 1]   # Bending stress range (MPa)
                    N = self.load_array[i_bin, 2]    # Cycles in this bin
                    
                    # if N <= 0 or Pm <= 0:
                    #     continue
                    
                    if n_hist_loops == 0 and i_bin >= 90:  # Last few bins have highest stress
                        logger.warning(f"DEBUG HIGH BIN: loop={n_hist_loops}, bin={i_bin}")
                        logger.warning(f"  Crack: a={a:.6f}, 2c={2*c:.6f}")
                        logger.warning(f"  Stresses: Pm={Pm:.2f}, Pb={Pb:.2f}, N={N:.0f}")

                    # ===========================================================
                    # 1. CHECK STATIC FAD LIMIT (design load)
                    # 
                    # MATLAB fCrackGrow6.m lines 96-99:
                    #   [Kri, Lri, Kr, Lr, P] = evalFlawSize3(...)
                    #   id = find(FAD(:,1) <= Lrmax)
                    #   pGon = [FAD(id,:); 0 0]
                    #   in = inpolygon(Lr, Kr, pGon(:,1), pGon(:,2))
                    #
                    # CRITICAL: evalFlawSize3 returns:
                    #   Kri, Lri = from histogram Pm, Pb (dynamic)
                    #   Kr, Lr = from Pm0, Pb0 (static limit = Krilim, Lrilim)
                    # 
                    # The FAD check uses Kr, Lr (the static/limit values)!
                    # ===========================================================
                    static_safe, Kr_lim, Lr_lim = self._check_static_fad_limit(a, c, p)
                    
                    if n_hist_loops >= 19 and not static_safe:
                        logger.warning(f"FAD FAIL: loop={n_hist_loops}, bin={i_bin}, a={a:.6f}, Kr={Kr_lim:.6f}, Lr={Lr_lim:.6f}")
                    if n_hist_loops >= 19 and i_bin == 0:
                        logger.warning(f"LOOP {n_hist_loops+1} START: a={a:.6f}, Kr={Kr_lim:.6f}, Lr={Lr_lim:.6f}, safe={static_safe}")
                    if n_hist_loops == 19 and i_bin >= 80 and i_bin <= 85:
                        Kr_curve = self.fad_calculator.evaluate_kr_limit(Lr_lim)
                        logger.warning(f"FAD CHECK bin={i_bin}: Lr={Lr_lim:.6f}, Kr={Kr_lim:.6f}, Kr_curve={Kr_curve:.6f}, safe={static_safe}")    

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
                    
                    # ===========================================================
                    # 3. CHECK THROUGH-WALL
                    # MATLAB has commented out: if a > Inp.B
                    # We add explicit check at 95% wall thickness
                    # ===========================================================
                    # if a >= self.B * 0.95:
                    #     is_stable = False
                    #     failure_mode = FailureMode.CRACK_THROUGH
                    #     final_Kr = Kr_lim
                    #     final_Lr = Lr_lim
                    #     logger.info(f"Through-wall: a={a:.3f} >= 0.95*B={0.95*self.B:.3f}")
                    #     break
                    
                    # ===========================================================
                    # 4. CALCULATE ΔK (using histogram Pm, Pb)
                    # MATLAB fCrackGrow6.m line 109-110:
                    #   dK0 = P.K0;
                    #   dK90 = P.K90;
                    # ===========================================================
                    K90, K0 = self._calculate_K(a, c, p, Pm, Pb)
                    Kr_dyn, Lr_dyn = self._calculate_fad_coordinates(a, c, p, Pm, Pb)
                    if n_hist_loops == 0 and i_bin == 0:
                        logger.warning(f"FIRST BIN: Pm={Pm:.4f}, Pb={Pb:.4f}, N={N:.0f}")
                        logger.warning(f"  K90={K90:.6f}, K0={K0:.6f}")

                    if n_hist_loops == 0 and i_bin >= 90:
                        logger.warning(f"  K90={K90:.4f}, K0={K0:.4f}, ratio={K90/K0:.4f}")

                    # Track max delta K
                    max_delta_K_seen = max(max_delta_K_seen, K90, K0)
                    
                    # ===========================================================
                    # 5. CALCULATE GROWTH RATES (Paris law)
                    # MATLAB fCrackGrow6.m lines 111-127:
                    #   if dK90 < dK_0        % NOTE: strict 
                    #       dadN = 0;
                    #   else
                    #       if dK90 <= dK(2)
                    #           dadN = C(1)*dK90^m(1);
                    #       else
                    #           dadN = C(2)*dK90^m(2);
                    #       end
                    #   end
                    #
                    # NOTE: ParisLawParams.growth_rate_mm_per_cycle must use
                    # strict < for threshold comparison to match MATLAB!
                    # ===========================================================
                    # da_dN = self.paris.growth_rate_mm_per_cycle(K90)
                    # dc_dN = self.paris.growth_rate_mm_per_cycle(K0)

                    # 5. CALCULATE GROWTH RATES (Paris law)
                    # 
                    # CRITICAL MATLAB BEHAVIOR (fCrackGrow6.m lines 109-127):
                    # - Threshold check is ONLY on K90!
                    # - If K90 < threshold: BOTH dadN = 0 AND dcdN = 0
                    # - Stage selection is based on K90, applied to both
                    # =======================================================================
                    # if K90 < self.paris.delta_K_th:
                    #     # MATLAB: if dK90 < dK_0, both are 0
                    #     da_dN = 0.0
                    #     dc_dN = 0.0
                    # else:
                    #     # Both use same stage (determined by K90)
                    #     if self.paris.is_two_stage and K90 > self.paris.delta_K_transition:
                    #         # Stage 2
                    #         da_dN = self.paris.C2 * (K90 ** self.paris.m2)
                    #         dc_dN = self.paris.C2 * (K0 ** self.paris.m2)
                    #     else:
                    #         # Stage 1
                    #         da_dN = self.paris.C1 * (K90 ** self.paris.m1)
                    #         dc_dN = self.paris.C1 * (K0 ** self.paris.m1)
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
                        print(f"DEBUG run() iter {self._grow_debug_count}: loop={n_hist_loops}, bin={i_bin}, "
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
                        logger.warning(f"  da_dN={da_dN:.6e}, dc_dN={dc_dN:.6e}, ratio={da_dN/dc_dN if dc_dN > 0 else 0:.2f}")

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
            logger.warning(f"LOOP {n_hist_loops}: a={a:.6f}, c={c:.6f}, K0_max={max_delta_K_seen:.4f}")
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
        logger.warning(f"DEBUG RETURN: a_prev={a_prev:.4f}, c_prev={c_prev:.4f}")
        logger.warning(f"DEBUG RETURN: stable_a_mm={a_prev:.4f}, stable_2c_mm={2*c_prev:.4f}")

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
        # =======================================================================
        # Get SIF geometry factors
        # MATLAB: [Mcf, fwcf, Mm90cf, Mb90cf, Mm0cf, Mb0cf, ...] = m734/m732/m736/m43(...)
        # =======================================================================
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
            logger.warning(f"DEBUG Mk: Mk_a0={Mkm0:.4f}, Mk_a90={Mkb0:.4f}, "
                        f"Mk_c0={Mkm90:.4f}, Mk_c90={Mkb90:.4f}")
        # =======================================================================
        # Effective bending includes misalignment
        # MATLAB evalFlawSize3.m: Pb_eff = Pb + (km-1)*Pm where km = 1.1
        # =======================================================================
        Pb_eff = Pb + (self.km - 1) * Pm
        
        # =======================================================================
        # Y factors at 90° (deepest point)
        # MATLAB lines 116-120:
        #   Ym90 = M * fw * ktm * Mkm90 * Mm90 * Pm
        #   Yb90 = M * fw * ktb * Mkb90 * Mb90 * (Pb + (km-1)*Pm)
        #   Yp90 = Ym90 + Yb90
        # =======================================================================
        Ym90 = M * fw * self.ktm * Mkm90 * Mm90
        Yb90 = M * fw * self.ktb * Mkb90 * Mb90
        Yp90 = Ym90 * Pm + Yb90 * Pb_eff
        
        # =======================================================================
        # Y factors at 0° (surface point)
        # MATLAB lines 123-127:
        #   Ym0 = M * fw * ktm * Mkm0 * Mm0 * Pm
        #   Yb0 = M * fw * ktb * Mkb0 * Mb0 * (Pb + (km-1)*Pm)
        #   Yp0 = Ym0 + Yb0
        # =======================================================================
        Ym0 = M * fw * self.ktm * Mkm0 * Mm0
        Yb0 = M * fw * self.ktb * Mkb0 * Mb0
        Yp0 = Ym0 * Pm + Yb0 * Pb_eff
        
        # =======================================================================
        # K values (MPa*sqrt(m)m)
        # MATLAB lines 144-146:
        #   K90 = Yp90 * sqrt(pi*a)  (depth direction)
        #   K0 = Yp0 * sqrt(pi*a)    (length direction)
        # =======================================================================
        # sqrt_pi_a = math.sqrt(math.pi * a)
        # K90 = Yp90 * sqrt_pi_a
        # K0 = Yp0 * sqrt_pi_a
        a_for_K = a
        if self.crack_location == CrackLocation.EMBEDDED:
            a_for_K = a / 2  # MATLAB line 80: a = a/2
        
        sqrt_pi_a = math.sqrt(math.pi * a_for_K)
        K90 = Yp90 * sqrt_pi_a
        K0 = Yp0 * sqrt_pi_a
        
        # if a > 3.1 and a < 3.3:  # Near a/B=0.125 threshold
        #     logger.warning(f"DEBUG K components: a={a:.4f}")
        #     logger.warning(f"  M={M:.4f}, fw={fw:.4f}, Mm90={Mm90:.4f}, Mb90={Mb90:.4f}")
        #     logger.warning(f"  Mm0={Mm0:.4f}, Mb0={Mb0:.4f}")
        #     logger.warning(f"  Pb_eff={Pb_eff:.4f}, km={self.km:.4f}")
        #     logger.warning(f"  Ym90*Pm={Ym90*Pm:.4f}, Yb90*Pb_eff={Yb90*Pb_eff:.4f}")
        #     logger.warning(f"  K90={K90:.4f}, K0={K0:.4f}")
        
        # =======================================================================
        # DEBUG OUTPUT
        # =======================================================================
        if not hasattr(self, '_k_debug_count'):
            self._k_debug_count = 0
        self._k_debug_count += 1
        
        if self._k_debug_count <= 5:
            print(f"\n========== DEBUG _calculate_K call {self._k_debug_count} ==========")
            print(f"INPUTS:")
            print(f"  a = {a:.6f}, c = {c:.6f}, p = {p:.6f}")
            print(f"  Pm = {Pm:.6f}, Pb = {Pb:.6f}")
            print(f"SIF FACTORS:")
            print(f"  M = {M:.6f}, fw = {fw:.6f}")
            print(f"  Mm90 = {Mm90:.6f}, Mb90 = {Mb90:.6f}")
            print(f"  Mm0 = {Mm0:.6f}, Mb0 = {Mb0:.6f}")
            print(f"  Mkm90 = {Mkm90:.6f}, Mkb90 = {Mkb90:.6f}")
            print(f"  Mkm0 = {Mkm0:.6f}, Mkb0 = {Mkb0:.6f}")
            print(f"CALCULATED:")
            print(f"  Pb_eff = {Pb_eff:.6f}")
            print(f"  Ym90 = {Ym90:.6f}, Yb90 = {Yb90:.6f}")
            print(f"  Ym0 = {Ym0:.6f}, Yb0 = {Yb0:.6f}")
            print(f"  Yp90 = {Yp90:.6f}, Yp0 = {Yp0:.6f}")
            print(f"  sqrt(pi*a) = {sqrt_pi_a:.6f}")
            print(f"K VALUES:")
            print(f"  K90 = {K90:.6f}, K0 = {K0:.6f}")
            print(f"================================================")
            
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
        
        # FAD coordinates
        # MATLAB lines 147-148:
        #   Kri = Ki / Kc
        #   Lri = srefcf / Y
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
































