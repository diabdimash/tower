# backend/domain/fatigue_assessment.py
"""
A flaw's fatigue inputs, and the record a fatigue assessment leaves (ADR 0003).

FlawInputs is the typed form of the engine's flaw inputs: exactly
engine.fatigue.assessment.INPUT_NAMES (a test keeps them equal), with v1's
defaults for a new session. The stress histogram is not an input field: it is
captured separately (domain/flaw.py) and fingerprinted alongside. Unknown
fields and values outside the engine's choices are rejected, so a misspelled
or mistyped input fails instead of quietly using a default as v1 did.
"""

from datetime import datetime
from typing import Any, Dict, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

from backend.domain.assessment import Scalar, values_fingerprint
from backend.domain.flaw import StressHistogram
from backend.domain.origin import Origin



class FlawInputs(BaseModel):
    model_config = ConfigDict(frozen=True, extra='forbid')

    # Pipe
    outer_diameter_mm: float = Field(546.1, gt=0)
    wall_thickness_mm: float = Field(25.4, gt=0)

    # Material: pipe-pipe welds (weld type B) and pipe-flange welds (A, C)
    pp_yield_mpa: float = Field(555.0, gt=0)
    pp_ultimate_mpa: float = Field(625.0, gt=0)
    pp_elastic_modulus_mpa: float = Field(207000.0, gt=0)
    pp_poisson_ratio: float = Field(0.3, gt=0, lt=0.5)
    pp_ctod_mm: float = Field(0.254, gt=0)
    pf_yield_mpa: float = Field(529.0, gt=0)
    pf_ultimate_mpa: float = Field(691.0, gt=0)
    pf_elastic_modulus_mpa: float = Field(207000.0, gt=0)
    pf_poisson_ratio: float = Field(0.3, gt=0, lt=0.5)
    pf_ctod_mm: float = Field(0.254, gt=0)

    # Stress concentration factors, same split
    scf_pp_ktm: float = Field(1.1, gt=0)
    scf_pp_ktb: float = Field(1.0, gt=0)
    scf_pp_ksr: float = Field(1.1, gt=0)
    scf_pf_ktm: float = Field(1.1, gt=0)
    scf_pf_ktb: float = Field(1.0, gt=0)
    scf_pf_ksr: float = Field(1.1, gt=0)

    # Weld geometry
    weld_attachment_length_mm: float = Field(10.0, ge=0)
    weld_hi_low_mm: float = Field(1.0, ge=0)
    weld_wt_tolerance_percent: float = Field(0.0, ge=0)

    # Environment (picks the BS7910 Paris law)
    environment: Literal['AIR', 'MARINE'] = 'MARINE'
    in_weld: bool = True
    cathodic_protection: Literal['FREE', '-850', '-1100'] = '-850'

    # Loading
    ref_membrane_ratio_pp: float = Field(0.80, ge=0)
    ref_membrane_ratio_pf: float = Field(0.67, ge=0)
    ref_bending_ratio: float = Field(0.0, ge=0)
    design_yield_mpa: Optional[float] = Field(None, gt=0)   # Pm0 = 0.8 x it; None means 555 (Pm0 444)
    primary_bending_mpa: Optional[float] = None
    km_misalignment: Optional[float] = Field(None, gt=0)

    # Custom Paris law; any left None comes from the environment
    paris_C1: Optional[float] = None
    paris_m1: Optional[float] = None
    paris_C2: Optional[float] = None
    paris_m2: Optional[float] = None
    paris_delta_K_th: Optional[float] = None
    paris_delta_K_trans: Optional[float] = None

    # Analysis control
    n_blocks: int = Field(1, ge=1)
    n_increments: int = Field(1, ge=1)
    max_years: int = Field(60, gt=0)
    bs7910_version: Literal[2005, 2015] = 2015

    # The crack
    weld_type: Literal['A', 'B', 'C'] = 'B'
    initial_a_mm: float = Field(0.5, gt=0)
    initial_2c_mm: float = Field(2.0, gt=0)
    embedment_p_mm: float = Field(0.0, ge=0)
    crack_location: Literal['EXT', 'INT', 'EMB', 'PLT', 'EPL'] = 'EXT'

    def to_engine(self) -> Dict[str, Any]:
        """The inputs dict engine.fatigue.assessment.assess takes."""
        return self.model_dump()

    @property
    def fingerprint(self) -> str:
        """SHA-256 of every input value, independent of field order."""
        return values_fingerprint(self)


Number = Optional[Union[int, float]]   # as the engine gave it: NaN and infinities kept, an int stays an int


class CrackGrowthResults(BaseModel):
    """
    A fatigue assessment's single-value results, named as the engine names them (CrackGrowthResult).
    Every field is optional: an assessment keeps exactly the values it was stored with, so one made by
    an older engine may lack some, and keys this model doesn't name are kept too.
    """
    model_config = ConfigDict(frozen=True, extra='allow')

    remaining_life_years: Number = None
    cycles_to_failure: Number = None
    histogram_loops: Number = None        # years of the histogram simulated
    failure_mode: Optional[str] = None
    final_a_mm: Number = None             # the crack at failure (or at the end)
    final_2c_mm: Number = None
    final_Kr: Number = None
    final_Lr: Number = None
    a_over_B: Number = None
    a_over_2c: Number = None
    kmat_mpa_sqrt_m: Number = None
    stable_a_mm: Number = None
    stable_2c_mm: Number = None
    error_message: Optional[str] = None

    def as_stored(self) -> Dict[str, Scalar]:
        """The values exactly as they were given: only the keys given, extra ones included."""
        return self.model_dump(exclude_unset=True)


class FatigueAssessment(BaseModel):
    """One evaluation of one flaw with one set of inputs and one stress histogram by one engine version."""
    model_config = ConfigDict(frozen=True)

    id: str
    flaw_id: str
    created_at: datetime
    engine_version: str
    inputs_fingerprint: str
    inputs: FlawInputs
    histogram: StressHistogram   # the histogram it was assessed against
    results: CrackGrowthResults   # every single-value result: remaining life, failure mode, final crack, ...
    seconds: float
    origin: Optional[Origin] = None   # received from another machine: where from; None when made here

    @property
    def remaining_life_years(self) -> Optional[float]:
        return self.results.remaining_life_years
