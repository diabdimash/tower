# app/services/calc_engine.py
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Dict, Union, Optional, Callable, Any, List, Tuple
from math import isfinite
# from .vba_port import run_all, PSI_PER_FT_WATER, PSI_PER_FT_MUD_PER_PPG, MM_PER_IN
# OLD:
# from .vba_port import run_all, PSI_PER_FT_WATER, PSI_PER_FT_MUD_PER_PPG, MM_PER_IN

# NEW:
from .pipeline_analysis import run_all
from .pipeline_analysis.constants import PSI_PER_FT_WATER, PSI_PER_FT_MUD_PER_PPG, MM_PER_IN

GridMatrix = List[List[Optional[float]]]


def _finite(x) -> bool:
    try:
        v = float(x)
        return x is not None and isfinite(v) and v == v  # screens NaN and ±inf
    except Exception:
        return False


def _grid_min_wall_mm(grid_mm: Optional[GridMatrix], t_nom_mm: float) -> float:
    """WT Data -> 'Minimum Wall Thickness (mm)' used by Input!GrooveDepth formula.
    Excel ignores <=0 and >2*Nominal. Excel's cell is rounded to 2 dp before used."""
    if not grid_mm or not len(grid_mm) or not len(grid_mm[0]):
        return t_nom_mm
    hi = 2.0 * max(0.0, t_nom_mm)
    m = None
    for row in grid_mm:
        for v in row:
            try:
                vf = float(v)
            except (TypeError, ValueError):
                continue
            if 0.0 < vf <= hi:
                m = vf if m is None or vf < m else m
                # print(f"Found wall thickness {vf} mm in grid, min so far: {m} mm")
    # Match Excel: use the 2-dp rounded minimum for downstream formulas
    return round(m if m is not None else t_nom_mm, 2)


@dataclass
class CalcInputs:
    # --- Pipe & material ---
    pipe_type: str = "Main Tube"
    external_diameter_in: float = 21.25
    internal_diameter_in: float = 19.25
    nominal_wall_in: float = 1.0
    loss_mm: float = 3.26  # NOT an ACTUAL INPUT DERIVED PER WINDOW legacy field  longitudinal & circumferential (user input)

    # corrosion
    corrosion_rate_lml_mm_per_yr: float = 0.201
    corrosion_rate_gml_mm_per_yr: float = 0.201  # <- computed = LML (UI will lock)

    # design / capacities
    internal_design_pressure_psi: float = 500 # NOT an ACTUAL INPUT DERIVED PER WINDOW legacy field 
    allowable_stress_psi: float = 64000
    yield_capacity_psi: float = 80000
    rsfa: float = 0.9
    weld_efficiency_ec: float = 1.0
    years_service: float = 9.0
    collapse_pressure_psi: float = 1996
    # spacings (as-entered; vba_port normalizes if grid is transposed)
    s_mm: float = 9.5
    c_factor: float = 2.2

    # collapse/CF loads outside the VM table
    axial_tension_kips: float = 1465.0  # “Axial tension at collapse location”
    bending_mx_ft_kips: float = 0.0
    bending_my_ft_kips: float = 570.0

    # CF specifics
    groove_angle_deg: float = 11.25 # NOT an ACTUAL INPUT DERIVED PER WINDOW legacy field 
    groove_depth_mm: float = 0.240  # # NOT an ACTUAL INPUT DERIVED PER WINDOW legacy field  <- computed; UI locked

    # --- von Mises table (Top/Bottom) used ONLY by circumferential flaw ---
    von_mises_top_tension_kips: Optional[float] = 2362.0
    von_mises_top_bending_ft_kips: Optional[float] = 0.0
    von_mises_top_pressure_psi: Optional[float] = 500.0

    von_mises_bottom_tension_kips: Optional[float] = 683.0
    von_mises_bottom_bending_ft_kips: Optional[float] = 570.0
    von_mises_bottom_pressure_psi: Optional[float] = 3800.0  # for Main Pipe we will override with ΔP

    # hydrostatics inputs
    top_internal_pressure_psi: float = 500.0
    internal_mud_ppg: float = 13.67
    water_depth_ft: float = 12000.0

    # analysis mode
    analysis_mode: str = "global"

    # --- Windowing (WT Data box) ---
    # Local/LML series window sizes (Excel shows four; we keep one effective for engine)
    axial_lml_col_size: int = 30
    collapse_lml_col_size: int = 30
    von_mises_lml_col_size: int = 30
    burst_lml_col_size: int = 30

    # Global
    global_window_points: int = 30          # 0 = full block
    global_window_step_points: int = 15     # Excel: “No overlapping cells (for GLOBAL)”
    global_no_overlap: int = 0              # 1=yes (Excel’s toggle)
    global_start_col_points: int = 10 

    # Shown but not used by engine (Excel macro helpers)
    lml_row_size: int = 64
    start_column: int = 10
    start_row: int = 1

    run_cf_sensitivity: bool = False
    minimum_real_value_mm: Optional[float] = None

    @classmethod
    def from_dict(cls, d: Dict) -> "CalcInputs":
        base = asdict(cls())
        base.update({k: d[k] for k in base.keys() if k in d})
        return cls(**base)


class CalcEngine:
    def __init__(self, broadcaster: Optional[Callable[[str, Any], None]] = None):
        self.psi_per_ft_water = PSI_PER_FT_WATER
        self.psi_per_ft_mud_per_ppg = PSI_PER_FT_MUD_PER_PPG
        self._broadcast = broadcaster or (lambda topic, payload=None: None)

    def _publish(self, topic: str, payload: Any = None) -> None:
        try:
            self._broadcast(topic, payload)
        except Exception:
            pass

    def default_inputs(self) -> Dict:
        return asdict(CalcInputs())

    def compute(
        self,
        payload: Union[Dict, CalcInputs],
        grid_mm: Optional[GridMatrix] = None,
        s_mm: Optional[float] = None,
        c_mm: Optional[float] = None,
        progress: Optional[Callable[..., None]] = None,
        run_analyses: Optional[Dict[str, bool]] = None,
    ) -> Dict[str, Any]:

        print(f"DEBUG: CalcEngine.compute received payload type: {type(payload)}")

        # merge payload -> CalcInputs
        if isinstance(payload, dict):
            print(f"DEBUG: Payload is dict with run_cf_sensitivity = {payload.get('run_cf_sensitivity')}")
            x = CalcInputs.from_dict(payload)
            for k in (
                'series_window_points',  # kept for BW compat
                'global_window_points', 'global_window_step_points', 'global_no_overlap',
                'analysis_mode',
            ):
                if k in payload:
                    setattr(x, k, payload[k])
            x.run_cf_sensitivity = payload.get('run_cf_sensitivity', False)
            print(f"DEBUG: CalcEngine extracted run_cf_sensitivity = {x.run_cf_sensitivity}")
        else:
            print(f"DEBUG: Payload is CalcInputs with run_cf_sensitivity = {payload.run_cf_sensitivity}")
            x = payload
        # --- Hydrostatics for KPIs only (do NOT override design collapse). ---
        # try:
            bottom_internal = float(x.top_internal_pressure_psi) + (float(x.internal_mud_ppg) * PSI_PER_FT_MUD_PER_PPG * float(x.water_depth_ft))
            bottom_external = PSI_PER_FT_WATER * float(x.water_depth_ft)
            differential = bottom_internal - bottom_external
        # except Exception:
        #     bottom_internal = bottom_external = differential = 0.0
        
        # Call the VBA-port entry point (handles grid normalization & spacing swap)
        # ---- live “Input sheet formulas” before engine call ----
        # GML mirrors LML
        x.corrosion_rate_gml_mm_per_yr = float(x.corrosion_rate_lml_mm_per_yr)

        # Groove depth (VBA parity): t_nom_mm - WT_Data.MinWall_mm - Loss_mm
        t_nom_mm = float(x.nominal_wall_in) * MM_PER_IN
        wt_min_mm = _grid_min_wall_mm(grid_mm, t_nom_mm)
        gd = max(0.0, t_nom_mm - wt_min_mm - float(x.loss_mm))
        x.groove_depth_mm = round(gd, 3)
        # x.groove_depth_mm = 0.24
        # Map Local/Global series windows to the engine’s single knob (Excel defaults are equal)
        # If the four are different, use the min to be conservative (mirrors legacy behavior).
        series_sizes = [x.axial_lml_col_size, x.collapse_lml_col_size,
                        x.von_mises_lml_col_size, x.burst_lml_col_size]
        setattr(x, 'series_window_points', int(min(series_sizes)))

        # Hydrostatics for UI + VM bottom pressure rule for Main Pipe
        # bottom_internal = (
        #     float(x.top_internal_pressure_psi)
        #     + self.psi_per_ft_mud_per_ppg * float(x.internal_mud_ppg) * float(x.water_depth_ft)
        # )
        # bottom_external = self.psi_per_ft_water * float(x.water_depth_ft)
        # differential = bottom_internal - bottom_external

        # if str(x.pipe_type).strip().lower().startswith('main'):
        #     # x.von_mises_bottom_pressure_psi = float(bottom_internal)
        #     x.von_mises_bottom_pressure_psi = float(differential)
        # # else: keep user-supplied value or fallback handled in vba_port

        # ---- progress wrapper ----
        progress_cb: Optional[Callable[[float, str], None]] = None
        if progress is not None:
            def _cb(frac: float, label: str = '') -> None:
                try:
                    progress(float(frac), label)
                except TypeError:
                    progress(float(frac))
                except Exception:
                    pass
            progress_cb = _cb

        
        # ---- call VBA-port adapter ----
        print(f"CalcEngine.compute: calling run_all with s_mm={s_mm}, c_mm={c_mm}")
        
        out = run_all(
            x,
            grid_mm=grid_mm,
            s_mm=s_mm or x.s_mm,
            c_mm=c_mm or x.c_factor,
            progress=progress_cb,
            mode=getattr(x, 'analysis_mode', 'global'),
            run_analyses=run_analyses,  # Pass selection
        )
        
        # -------- normalize keys for the UI (table + chart expect these) --------
        pos = out.get('positions_mm') or out.get('axial_positions_mm') or out.get('long_pos_mm')
        if pos is not None:
            out['positions_mm'] = pos

        series_aliases: List[Tuple[str, List[str]]] = [
            ('series_collapse_years', ['rl_collapse_years', 'collapse_years', 'years_collapse']),
            ('series_burst_years',    ['rl_burst_years',    'burst_years',    'years_burst']),
            ('series_cf_bottom_years',['rl_cf_bottom_years','cf_bottom_years','years_cf_bottom','series_circum_bottom_years']),
            ('series_cf_top_years',   ['rl_cf_top_years',   'cf_top_years',   'years_cf_top','only_axial_years','series_circum_top_years']),
        ]
        for canon, candidates in series_aliases:
            if canon not in out:
                for c in candidates:
                    if c in out:
                        out[canon] = out[c]
                        break

        kpi_aliases: List[Tuple[str, List[str]]] = [
            ('ip_remaining_life_years', ['ip_all_years', 'ip_years']),
            ('ip_rsf_min',              ['ip_all_rsf_min', 'rsf_min']),
            ('ip_rsfa_limit',           ['ip_all_rsfa_limit', 'rsfa_limit']),
            ('ip_mawp_psi',             ['ip_all_mawp_psi', 'mawp_psi']),

            ('ep_remaining_life_years', ['ep_all_years', 'ep_years']),
            ('ep_safety_factor',        ['ep_all_sf', 'ep_sf']),
            ('ep_mawpr_psi',            ['ep_all_mawpr_psi', 'mawpr_psi']),

            ('cf_remaining_life_years', ['cf_all_years', 'cf_years']),
            ('cf_safety_factor',        ['cf_all_sf', 'cf_sf']),
            ('cf_maximum_stress_mpa',   ['cf_all_maximum_stress_mpa', 'maximum_stress_mpa']),
            ('cf_sigma_circumferential_mpa', ['cf_all_sigma_circumferential_mpa', 'sigma_circumferential_mpa']),

            ('reference_wall_thickness_mm', ['reference_wall_thickness_mm_min', 'tr_min_mm']),
            ('avg_min_rows_mm',              ['reference_wall_thickness_mm_rows', 'tr_rows_mm', 'avg_rows_mm']),
            ('avg_min_cols_mm',              ['reference_wall_thickness_mm_cols', 'tr_cols_mm', 'avg_cols_mm']),
            ('loss_mm',                      ['loss_mm_min', 'loss_min_mm']),
        ]
        for canon, candidates in kpi_aliases:
            if canon not in out:
                for c in candidates:
                    if c in out:
                        out[canon] = out[c]
                        break

        # bubble mode back
        if 'analysis_mode' not in out:
            out['analysis_mode'] = getattr(x, 'analysis_mode', 'local')

        # add hydrostatics (rounded to 3 decimals) so UI can show even before vba_port fallback
        out.setdefault('bottom_internal_pressure_mud_psi', round(bottom_internal, 3))
        out.setdefault('bottom_external_pressure_water_psi', round(bottom_external, 3))
        out.setdefault('differential_pressure_psi', round(differential, 3))

        # expose the inputs we computed as “formula” values (3 dp)
        out['groove_depth_mm'] = round(x.groove_depth_mm, 3)
        out['corrosion_rate_gml_mm_per_yr'] = round(x.corrosion_rate_gml_mm_per_yr, 3)
        out['collapse_pressure_psi'] = round(float(getattr(x, 'collapse_pressure_psi', 0.0)), 3)
        print(f"DEBUG CalcEngine.compute returning:")
        print(f"  - positions_mm: {len(out.get('positions_mm', []))} points")
        print(f"  - series_collapse_years: {len(out.get('series_collapse_years', []))} points")
        print(f"  - series_burst_years: {len(out.get('series_burst_years', []))} points")
        print(f"  - series_cf_bottom_years: {len(out.get('series_cf_bottom_years', []))} points")
        print(f"  - series_cf_top_years: {len(out.get('series_cf_top_years', []))} points")
        print(f"  - First 5 positions: {out.get('positions_mm', [])[:5]}")
        print(f"  - First 5 collapse values: {out.get('series_collapse_years', [])[:5]}")

        self._publish('calc:computed', {'inputs': asdict(x), 'outputs': out})
        return out


__all__ = ["CalcInputs", "CalcEngine"]

