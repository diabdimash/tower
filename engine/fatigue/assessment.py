# engine/fatigue/assessment.py
"""
One fatigue assessment of a flaw - the single entry point for the backend,
the app and the regression harness.

A flaw's inputs are flat values (INPUT_NAMES). Turning them into the crack
growth input is engineering, so it is here rather than in a screen or the
session record: the weld type picks the pipe-pipe or pipe-flange material and
SCF, the static design membrane stress Pm0 is PM0_FACTOR (0.8) x the design
yield, and the Paris law comes from the environment unless custom values are
given. v1 called the design yield primary_membrane_mpa, and its batch screen
labelled it Pm0, so a Pm0 typed there was scaled by 0.8 again.
"""

from typing import Any, Callable, Mapping, Optional

from engine.fatigue.crack_growth_calculator import CrackGrowthCalculator, CrackGrowthInput
from engine.fatigue.fad_constants import DESIGN_YIELD_MPA, KM_DEFAULT, PB0_DEFAULT, PM0_FACTOR
from engine.fatigue.types import (
    AnalysisControl, BS7910Version, CathodicProtection, CrackGrowthResult, CrackLocation, Environment,
    FatigueHistogram, InitialCrack, LoadingCondition, MaterialProperties, ParisLawParams, PipeGeometry,
    SCFValues, WeldGeometry, WeldType,
)

# Everything a flaw's assessment depends on besides its stress histogram
INPUT_NAMES = (
    'outer_diameter_mm', 'wall_thickness_mm',
    'pp_yield_mpa', 'pp_ultimate_mpa', 'pp_elastic_modulus_mpa', 'pp_poisson_ratio', 'pp_ctod_mm',
    'pf_yield_mpa', 'pf_ultimate_mpa', 'pf_elastic_modulus_mpa', 'pf_poisson_ratio', 'pf_ctod_mm',
    'scf_pp_ktm', 'scf_pp_ktb', 'scf_pp_ksr', 'scf_pf_ktm', 'scf_pf_ktb', 'scf_pf_ksr',
    'weld_attachment_length_mm', 'weld_hi_low_mm', 'weld_wt_tolerance_percent',
    'environment', 'in_weld', 'cathodic_protection',
    'ref_membrane_ratio_pp', 'ref_membrane_ratio_pf', 'ref_bending_ratio',
    'design_yield_mpa', 'primary_bending_mpa', 'km_misalignment',
    'paris_C1', 'paris_m1', 'paris_C2', 'paris_m2', 'paris_delta_K_th', 'paris_delta_K_trans',
    'n_blocks', 'n_increments', 'max_years', 'bs7910_version',
    'weld_type', 'initial_a_mm', 'initial_2c_mm', 'embedment_p_mm', 'crack_location',
)

PIPE_PIPE = 'B'   # weld type B uses the pipe-pipe material and SCF; the flange welds (A, C) pipe-flange


def build_input(inputs: Mapping[str, Any], histogram: FatigueHistogram, name: str = 'flaw') -> CrackGrowthInput:
    """The crack growth input for a flaw's inputs (every name in INPUT_NAMES) and stress histogram."""
    side = 'pp' if inputs['weld_type'] == PIPE_PIPE else 'pf'
    return CrackGrowthInput(
        joint_id=name,
        geometry=PipeGeometry(inputs['outer_diameter_mm'], inputs['wall_thickness_mm']),
        weld_geometry=WeldGeometry(
            attachment_length_mm=inputs['weld_attachment_length_mm'],
            hi_low_mm=inputs['weld_hi_low_mm'],
            wt_tolerance_percent=inputs['weld_wt_tolerance_percent'],
        ),
        material=MaterialProperties(
            yield_strength_mpa=inputs[f'{side}_yield_mpa'],
            ultimate_strength_mpa=inputs[f'{side}_ultimate_mpa'],
            elastic_modulus_mpa=inputs[f'{side}_elastic_modulus_mpa'],
            poisson_ratio=inputs[f'{side}_poisson_ratio'],
            ctod_mm=inputs[f'{side}_ctod_mm'],
        ),
        scf=SCFValues(inputs[f'scf_{side}_ktm'], inputs[f'scf_{side}_ktb'], inputs[f'scf_{side}_ksr']),
        initial_crack=InitialCrack(
            depth_mm=inputs['initial_a_mm'],
            half_length_mm=inputs['initial_2c_mm'] / 2,
            embedment_mm=inputs['embedment_p_mm'],
        ),
        crack_location=CrackLocation.from_string(inputs['crack_location']),
        weld_type=WeldType.from_string(inputs['weld_type']),
        loading=_loading(inputs),
        histogram=histogram,
        paris_law=paris_law(inputs),
        control=AnalysisControl(
            n_blocks=inputs['n_blocks'],
            n_increments=inputs['n_increments'],
            max_years=inputs['max_years'],
            bs7910_version=BS7910Version(inputs['bs7910_version']),
        ),
    )


def assess(inputs: Mapping[str, Any], histogram: FatigueHistogram, name: str = 'flaw',
           progress: Optional[Callable[[float, str], None]] = None) -> CrackGrowthResult:
    """Grow the flaw's crack through its stress histogram until it fails or reaches max_years."""
    return CrackGrowthCalculator(build_input(inputs, histogram, name)).run(progress)


def _loading(inputs: Mapping[str, Any]) -> LoadingCondition:
    # Pm0 = 0.8 x the design yield, 555 MPa when not given (Pm0 = 444, as in the MATLAB original)
    design_yield = inputs['design_yield_mpa'] if inputs['design_yield_mpa'] is not None else DESIGN_YIELD_MPA
    return LoadingCondition(
        membrane_stress_mpa=PM0_FACTOR * design_yield,
        bending_stress_mpa=inputs['primary_bending_mpa'] if inputs['primary_bending_mpa'] is not None else PB0_DEFAULT,
        ref_membrane_ratio_pp=inputs['ref_membrane_ratio_pp'],
        ref_membrane_ratio_pf=inputs['ref_membrane_ratio_pf'],
        ref_bending_ratio=inputs['ref_bending_ratio'],
        km_misalignment=inputs['km_misalignment'] if inputs['km_misalignment'] is not None else KM_DEFAULT,
    )


_PARIS = (('C1', 'paris_C1'), ('m1', 'paris_m1'), ('C2', 'paris_C2'), ('m2', 'paris_m2'),
          ('delta_K_th', 'paris_delta_K_th'), ('delta_K_transition', 'paris_delta_K_trans'))


def paris_law(inputs: Mapping[str, Any]) -> ParisLawParams:
    """BS7910's two-stage law for the environment; any custom value given replaces its standard one."""
    environment = Environment.from_string(inputs['environment'])
    cathodic = CathodicProtection.from_string(inputs['cathodic_protection']) if inputs['cathodic_protection'] else None
    standard = ParisLawParams.from_environment(environment, bool(inputs['in_weld']), cathodic)
    if all(inputs[name] is None for _, name in _PARIS):
        return standard
    return ParisLawParams(
        **{field: inputs[name] if inputs[name] is not None else getattr(standard, field) for field, name in _PARIS},
        environment=inputs['environment'],
        in_weld=bool(inputs['in_weld']),
        cathodic=inputs['cathodic_protection'],
        is_custom=True,
    )
