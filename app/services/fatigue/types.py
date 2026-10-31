
# app/screens/fatigue/shared/types.py
"""
Fatigue module type definitions.

All dataclasses and enums used throughout the fatigue module.
Based on BS7910:2015 and MATLAB implementation.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, List, Dict, Any, Tuple
import numpy as np
import json
import math

# ===========================================================================
# ENUMS
# ===========================================================================


class WeldType(Enum):
    """
    Weld type determines which material/SCF set to use.
    From MATLAB: 'A', 'B', 'C' in jointData spreadsheet.
    """
    PIPE_PIPE = 'B'           # Pipe-to-Pipe weld -> uses index 1 (array index 0)
    PIPE_FLANGE_BOX = 'A'     # Box End (Flange->Pipe) -> uses index 2 (array index 1)
    PIPE_FLANGE_PIN = 'C'     # Pin End (Flange->Pipe) -> uses index 2 (array index 1)
    
    @property
    def uses_pipe_pipe_properties(self) -> bool:
        """True if this weld type uses pipe-pipe material/SCF."""
        return self == WeldType.PIPE_PIPE
    
    @property
    def scf_index(self) -> int:
        """Return 0 for pipe-pipe, 1 for pipe-flange."""
        return 0 if self == WeldType.PIPE_PIPE else 1
    
    @property
    def material_index(self) -> int:
        """Return 0 for pipe-pipe, 1 for pipe-flange."""
        return 0 if self == WeldType.PIPE_PIPE else 1
    
    @property
    def display_name(self) -> str:
        return {
            WeldType.PIPE_PIPE: 'Pipe-Pipe (B)',
            WeldType.PIPE_FLANGE_BOX: 'Box End (A)',
            WeldType.PIPE_FLANGE_PIN: 'Pin End (C)'
        }[self]
    
    @property
    def property_set_name(self) -> str:
        """Name of which property set this uses."""
        return 'Pipe-Pipe' if self.uses_pipe_pipe_properties else 'Pipe-Flange'
    
    @classmethod
    def from_string(cls, value: str) -> 'WeldType':
        """Parse from string value."""
        value = value.upper().strip()
        mapping = {'A': cls.PIPE_FLANGE_BOX, 'B': cls.PIPE_PIPE, 'C': cls.PIPE_FLANGE_PIN}
        if value in mapping:
            return mapping[value]
        raise ValueError(f"Invalid weld type: {value}. Must be A, B, or C.")


class CrackLocation(Enum):
    """
    Crack location determines which BS7910 SIF equations to use.
    From MATLAB: crackType in evalFlawSize3.
    """
    EXTERNAL = 'EXT'          # External surface -> m734, p104
    INTERNAL = 'INT'          # Internal surface -> m732, p102
    EMBEDDED = 'EMB'          # Embedded flaw -> m736, p106
    PLATE = 'PLT'             # Surface in plate -> m734/m41, p61
    EMBEDDED_PLATE = 'EPL'    # Embedded in plate -> m43, p63
    
    @property
    def is_embedded(self) -> bool:
        """True if this is an embedded flaw (needs embedment depth p)."""
        return self in (CrackLocation.EMBEDDED, CrackLocation.EMBEDDED_PLATE)
    
    @property
    def is_internal(self) -> bool:
        """True if crack is on internal surface."""
        return self == CrackLocation.INTERNAL
    
    @property
    def is_plate(self) -> bool:
        """True if using plate equations (not cylinder)."""
        return self in (CrackLocation.PLATE, CrackLocation.EMBEDDED_PLATE)
    
    @property
    def uses_mk_one(self) -> bool:
        """
        True if Mk factors = 1.0 for this crack location.
        
        From MATLAB evalFlawSize3.m:
        - EMBEDDED (lines 72-73): Mk all set to 1.0
        - PLATE (lines 88-91): Mk all set to 1.0
        - EMBEDDEDPLATE (line 96): Mk all set to 1.0
        - EXTERNAL/INTERNAL: Mk calculated from m1112
        """
        return self in (CrackLocation.EMBEDDED, CrackLocation.EMBEDDED_PLATE, CrackLocation.PLATE)
    
    @property
    def display_name(self) -> str:
        return {
            CrackLocation.EXTERNAL: 'External Surface',
            CrackLocation.INTERNAL: 'Internal Surface',
            CrackLocation.EMBEDDED: 'Embedded',
            CrackLocation.PLATE: 'Plate Surface',
            CrackLocation.EMBEDDED_PLATE: 'Plate Embedded'
        }[self]
    
    @property
    def matlab_name(self) -> str:
        """Return MATLAB-compatible name for equations."""
        return {
            CrackLocation.EXTERNAL: 'EXTERNAL',
            CrackLocation.INTERNAL: 'INTERNAL',
            CrackLocation.EMBEDDED: 'EMBEDDED',
            CrackLocation.PLATE: 'PLATE',
            CrackLocation.EMBEDDED_PLATE: 'EMBEDDEDPLATE'
        }[self]
    
    @classmethod
    def from_string(cls, value: str) -> 'CrackLocation':
        """Parse from string value (flexible matching)."""
        value = value.upper().strip()
        mapping = {
            'EXT': cls.EXTERNAL, 'EXTERNAL': cls.EXTERNAL,
            'INT': cls.INTERNAL, 'INTERNAL': cls.INTERNAL,
            'EMB': cls.EMBEDDED, 'EMBEDDED': cls.EMBEDDED,
            'PLT': cls.PLATE, 'PLATE': cls.PLATE,
            'EPL': cls.EMBEDDED_PLATE, 'EMBEDDEDPLATE': cls.EMBEDDED_PLATE,
            'EMBPLATE': cls.EMBEDDED_PLATE
        }
        if value in mapping:
            return mapping[value]
        raise ValueError(f"Invalid crack location: {value}")


class Zone(Enum):
    """Fatigue zone for histogram selection."""
    A = 'A'
    B = 'B'
    C = 'C'
    D = 'D'
    E = 'E'
    
    @property
    def index(self) -> int:
        """0-based index for histogram column selection."""
        return ord(self.value) - ord('A')
    
    @classmethod
    def from_string(cls, value: str) -> 'Zone':
        value = value.upper().strip()
        if value in ['A', 'B', 'C', 'D', 'E']:
            return cls(value)
        if value in ['1', '2', '3', '4', '5']:
            return cls(chr(ord('A') + int(value) - 1))
        raise ValueError(f"Invalid zone: {value}. Must be A-E or 1-5.")



class Environment(Enum):
    """Environment for Paris law selection."""
    AIR = 'AIR'
    MARINE = 'MARINE'
    
    @property
    def label(self) -> str:
        """Human-readable label for UI."""
        return {'AIR': 'Air', 'MARINE': 'Marine'}[self.value]
    
    @property
    def needs_cathodic_protection(self) -> bool:
        """True if cathodic protection selection is relevant."""
        return self == Environment.MARINE
    
    @classmethod
    def ui_options(cls) -> dict:
        """NiceGUI select expects dict {value: label} if you want labels."""
        opts = {e.value: e.label for e in cls}
        print(f"DEBUG Environment.ui_options() returning: {opts}")
        return opts
    
    @classmethod
    def from_string(cls, value) -> 'Environment':
        """Parse from various input formats."""
        if value is None:
            return cls.MARINE  # Default
        
        if isinstance(value, cls):
            return value
        
        # Handle dict from NiceGUI select (prefer 'value' key which has our enum value)
        if isinstance(value, dict):
            value = value.get('value') or value.get('VALUE') or \
                    value.get('label') or value.get('LABEL')
        
        if value is None:
            return cls.MARINE
        
        value = str(value).strip().upper()
        
        # Direct match against enum values
        for member in cls:
            if value == member.value:
                return member
        
        # Match against labels
        for member in cls:
            if value == member.label.upper():
                return member
        
        import logging
        logging.warning(f"Invalid environment value '{value}', defaulting to MARINE")
        return cls.MARINE


class CathodicProtection(Enum):
    """Cathodic protection level for Paris law selection."""
    FREE = 'FREE'
    MINUS_850 = '-850'
    MINUS_1100 = '-1100'
    
    @property
    def label(self) -> str:
        """Human-readable label for UI."""
        labels = {
            'FREE': 'Free Corrosion',
            '-850': '-850 mV',
            '-1100': '-1100 mV',
        }
        return labels[self.value]
    
    @classmethod
    def ui_options(cls) -> dict:
        """NiceGUI select expects dict {value: label} if you want labels."""
        opts = {e.value: e.label for e in cls}
        print(f"DEBUG CathodicProtection.ui_options() returning: {opts}")
        return opts
    
    @classmethod
    def from_string(cls, value) -> 'CathodicProtection':
        """Parse from various input formats."""
        if value is None:
            return cls.MINUS_850  # Default
        
        if isinstance(value, cls):
            return value
        
        # Handle dict from NiceGUI select (prefer 'value' key which has our enum value)
        if isinstance(value, dict):
            value = value.get('value') or value.get('VALUE') or \
                    value.get('label') or value.get('LABEL')
        
        if value is None:
            return cls.MINUS_850
        
        value = str(value).strip()
        
        # Direct match against enum values
        for member in cls:
            if value == member.value:
                return member
        
        # Normalize for fuzzy matching
        value_norm = value.upper().replace('MV', '').replace(' ', '').strip()
        
        mapping = {
            'FREE': cls.FREE,
            'FREECORROSION': cls.FREE,
            '-850': cls.MINUS_850,
            '850': cls.MINUS_850,
            '-1100': cls.MINUS_1100,
            '1100': cls.MINUS_1100,
        }
        
        if value_norm in mapping:
            return mapping[value_norm]
        
        import logging
        logging.warning(f"Invalid cathodic protection value '{value}', defaulting to -850")
        return cls.MINUS_850

class BS7910Version(Enum):
    """BS7910 standard version for FAD curve."""
    V2005 = 2005
    V2015 = 2015
    
    @property
    def option(self) -> int:
        """MATLAB kLimit option number."""
        return 1 if self == BS7910Version.V2015 else 2




class FailureMode(Enum):
    """Failure mode from crack growth analysis."""
    STABLE = 'STABLE'
    FAD_EXCEEDED = 'FAD_EXCEEDED'
    CRACK_THROUGH = 'CRACK_THROUGH'
    GEOMETRY_LIMIT = 'GEOMETRY_LIMIT'
    MAX_YEARS = 'MAX_YEARS'
    
    @property
    def display_name(self) -> str:
        return {
            FailureMode.STABLE: 'Stable (Max Years)',
            FailureMode.FAD_EXCEEDED: 'FAD Exceeded',
            FailureMode.CRACK_THROUGH: 'Through-Wall',
            FailureMode.GEOMETRY_LIMIT: 'Geometry Limit',
            FailureMode.MAX_YEARS: 'Max Years Reached'
        }[self]


class JointStatus(Enum):
    """Joint analysis status in batch mode."""
    PENDING = 'pending'
    PROCESSING = 'processing'
    COMPLETE = 'complete'
    ERROR = 'error'


# ===========================================================================
# INPUT DATACLASSES
# ===========================================================================


@dataclass
class PipeGeometry:
    """Pipe geometry parameters."""
    outer_diameter_mm: float
    wall_thickness_mm: float
    
    @property
    def outer_radius_mm(self) -> float:
        return self.outer_diameter_mm / 2
    
    @property
    def inner_radius_mm(self) -> float:
        return self.outer_radius_mm - self.wall_thickness_mm
    
    @property
    def inner_diameter_mm(self) -> float:
        return self.inner_radius_mm * 2
    
    @property
    def width_mm(self) -> float:
        """Mid-wall circumference W for BS7910 equations."""
        mean_radius = (self.outer_radius_mm + self.inner_radius_mm) / 2
        return 2 * np.pi * mean_radius
    
    @property
    def B(self) -> float:
        """Wall thickness (MATLAB notation)."""
        return self.wall_thickness_mm
    
    def validate(self) -> List[str]:
        errors = []
        if self.outer_diameter_mm <= 0:
            errors.append("Outer diameter must be positive")
        if self.wall_thickness_mm <= 0:
            errors.append("Wall thickness must be positive")
        if self.wall_thickness_mm >= self.outer_diameter_mm / 2:
            errors.append("Wall thickness must be less than radius")
        return errors
    
    def to_dict(self) -> dict:
        return {
            'outer_diameter_mm': self.outer_diameter_mm,
            'wall_thickness_mm': self.wall_thickness_mm,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'PipeGeometry':
        return cls(
            outer_diameter_mm=data['outer_diameter_mm'],
            wall_thickness_mm=data['wall_thickness_mm']
        )
    
    @classmethod
    def from_inches(cls, od_in: float, wt_in: float) -> 'PipeGeometry':
        return cls(
            outer_diameter_mm=od_in * 25.4,
            wall_thickness_mm=wt_in * 25.4
        )


@dataclass
class MaterialProperties:
    """
    Material properties for fracture analysis.
    
    CRITICAL FIX: Kmat calculation now uses BS7910:2015 Eq.16
    with constraint factor m = 1.517 × (σy/σu)^(-0.3188)
    """
    yield_strength_mpa: float
    ultimate_strength_mpa: float
    elastic_modulus_mpa: float = 207000.0
    poisson_ratio: float = 0.3
    ctod_mm: float = 0.254
    
    @property
    def constraint_factor_m(self) -> float:
        """
        BS7910:2015 constraint factor m from Eq.16.
        Valid for 0.3 < σy/σu < 0.98
        """
        if self.ultimate_strength_mpa == 0:
            return 1.5
        
        ratio = self.yield_strength_mpa / self.ultimate_strength_mpa
        
        # BS7910:2015 validity range
        if 0.3 < ratio < 0.98:
            return 1.517 * (ratio ** -0.3188)
        else:
            # Fallback for out-of-range
            return 1.5
    
    @property
    def kmat_mpa_sqrt_mm(self) -> float:
        """
        Kmat in MPa√mm (for direct use in K calculations).
        
        BS7910:2015 Section 7.1.4.6, Equation 16:
        Kmat = √(m × σy × δmat × E / (1 - ν²))
        
        Where δmat is in mm, result is MPa√mm.
        """
        m = self.constraint_factor_m
        numerator = m * self.yield_strength_mpa * self.ctod_mm * self.elastic_modulus_mpa
        denominator = 1 - self.poisson_ratio ** 2
        
        if denominator <= 0:
            return 0.0
        
        return math.sqrt(numerator / denominator)
    
    @property
    def kmat_mpa_sqrt_m(self) -> float:
        """Kmat in MPa√m (for display and comparison)."""
        return self.kmat_mpa_sqrt_mm / math.sqrt(1000)
    
    @property
    def lr_max(self) -> float:
        """Maximum Lr for plastic collapse cutoff."""
        if self.yield_strength_mpa == 0:
            return 1.0
        return (self.yield_strength_mpa + self.ultimate_strength_mpa) / (2 * self.yield_strength_mpa)
    
    @property
    def mu(self) -> float:
        """Material parameter for FAD curve."""
        if self.yield_strength_mpa == 0:
            return 0.6
        return min(0.6, 0.001 * self.elastic_modulus_mpa / self.yield_strength_mpa)
    
    @property
    def N_hardening(self) -> float:
        """Strain hardening exponent N for FAD."""
        if self.ultimate_strength_mpa == 0:
            return 0.0
        return 0.3 * (1 - self.yield_strength_mpa / self.ultimate_strength_mpa)
    
    def validate(self) -> List[str]:
        errors = []
        if self.yield_strength_mpa <= 0:
            errors.append("Yield strength must be positive")
        if self.ultimate_strength_mpa <= 0:
            errors.append("Ultimate strength must be positive")
        if self.ultimate_strength_mpa < self.yield_strength_mpa:
            errors.append("Ultimate strength must be >= yield strength")
        if self.elastic_modulus_mpa <= 0:
            errors.append("Elastic modulus must be positive")
        if not 0 < self.poisson_ratio < 0.5:
            errors.append("Poisson ratio must be between 0 and 0.5")
        if self.ctod_mm <= 0:
            errors.append("CTOD must be positive")
        return errors
    
    def to_dict(self) -> dict:
        return {
            'yield_strength_mpa': self.yield_strength_mpa,
            'ultimate_strength_mpa': self.ultimate_strength_mpa,
            'elastic_modulus_mpa': self.elastic_modulus_mpa,
            'poisson_ratio': self.poisson_ratio,
            'ctod_mm': self.ctod_mm,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'MaterialProperties':
        return cls(
            yield_strength_mpa=data['yield_strength_mpa'],
            ultimate_strength_mpa=data['ultimate_strength_mpa'],
            elastic_modulus_mpa=data.get('elastic_modulus_mpa', 207000.0),
            poisson_ratio=data.get('poisson_ratio', 0.3),
            ctod_mm=data.get('ctod_mm', 0.254)
        )


@dataclass
class SCFValues:
    """Stress Concentration Factors."""
    ktm: float = 1.1          # Membrane stress intensity SCF
    ktb: float = 1.0          # Bending stress intensity SCF
    ksr: float = 1.1          # Reference stress SCF
    
    def to_dict(self) -> dict:
        return {'ktm': self.ktm, 'ktb': self.ktb, 'ksr': self.ksr}
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SCFValues':
        return cls(
            ktm=data.get('ktm', 1.1),
            ktb=data.get('ktb', 1.0),
            ksr=data.get('ksr', 1.1)
        )


@dataclass 
class WeldGeometry:
    """Weld geometry parameters."""
    attachment_length_mm: float = 10.0
    hi_low_mm: float = 1.0
    wt_tolerance_percent: float = 0.0
    
    def to_dict(self) -> dict:
        return {
            'attachment_length_mm': self.attachment_length_mm,
            'hi_low_mm': self.hi_low_mm,
            'wt_tolerance_percent': self.wt_tolerance_percent
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'WeldGeometry':
        return cls(
            attachment_length_mm=data.get('attachment_length_mm', 10.0),
            hi_low_mm=data.get('hi_low_mm', 1.0),
            wt_tolerance_percent=data.get('wt_tolerance_percent', 0.0)
        )

@dataclass
class ParisLawParams:
    """
    Two-stage Paris law parameters.
    
    From MATLAB getCrackGrowthParam.m
    
    Stage 1: da/dN = C1 × ΔK^m1  for ΔK_th ≤ ΔK ≤ ΔK_transition
    Stage 2: da/dN = C2 × ΔK^m2  for ΔK > ΔK_transition
    
    UNITS (matching MATLAB exactly):
    - ΔK in MPa√mm (same as N/mm^1.5)
    - da/dN in mm/cycle (MATLAB uses m/cycle but we convert)
    - C values are calibrated for ΔK in MPa√mm
    
    CRITICAL: MATLAB does NOT convert K to MPa√m. All K values stay in MPa√mm.
    """
    # Stage 1
    C1: float
    m1: float
    
    # Stage 2 (optional)
    C2: Optional[float] = None
    m2: Optional[float] = None
    
    # Thresholds in MPa√mm (NOT MPa√m!)
    delta_K_th: float = 0.0
    delta_K_transition: Optional[float] = None
    
    # Source info
    environment: Optional[str] = None
    in_weld: Optional[bool] = None
    cathodic: Optional[str] = None
    
    is_custom: bool = False

    # @property
    # def is_two_stage(self) -> bool:
    #     return self.C2 is not None and self.m2 is not None and self.delta_K_transition is not None

    @property
    def is_two_stage(self) -> bool:
        """Check if this is a two-stage Paris law."""
        if self.C2 is None or self.m2 is None:
            return False
        # Two-stage if C or m differ between stages
        return not (
            abs(self.C1 - self.C2) < 1e-30 and 
            abs(self.m1 - self.m2) < 0.001
        )
    
    def matches_standard(
        self, 
        environment: 'Environment', 
        in_weld: bool, 
        cathodic: Optional['CathodicProtection'] = None
    ) -> bool:
        """
        Check if current parameters match the standard values for the given environment.
        
        Args:
            environment: Environment enum (AIR or MARINE)
            in_weld: True if crack is in weld HAZ
            cathodic: CathodicProtection level (only for MARINE)
            
        Returns:
            True if all parameters match standard values (within tolerance)
        """
        standard = ParisLawParams.from_environment(environment, in_weld, cathodic)
        
        # Compare all 6 parameters with appropriate tolerances
        # C values need relative tolerance due to exponential notation
        def rel_close(a, b, rel_tol=1e-6):
            if a == 0 and b == 0:
                return True
            if a == 0 or b == 0:
                return False
            return abs(a - b) / max(abs(a), abs(b)) < rel_tol
        
        return (
            rel_close(self.C1, standard.C1) and
            abs(self.m1 - standard.m1) < 0.001 and
            rel_close(self.C2 or 0, standard.C2 or 0) and
            abs((self.m2 or 0) - (standard.m2 or 0)) < 0.001 and
            abs(self.delta_K_th - standard.delta_K_th) < 0.1 and
            abs(self.delta_K_transition - standard.delta_K_transition) < 0.1
        )
    
    def get_standard_for_current_environment(self) -> 'ParisLawParams':
        """
        Get the standard Paris law for the current environment settings.
        
        Uses stored environment/in_weld/cathodic to look up standard.
        """
        from app.services.fatigue.types import Environment, CathodicProtection
        
        env = Environment.from_string(self.environment) if self.environment else Environment.AIR
        cat = CathodicProtection.from_string(self.cathodic) if self.cathodic else None
        in_weld = self.in_weld if self.in_weld is not None else False
        
        return ParisLawParams.from_environment(env, in_weld, cat)
    
    
    # Backward compat
    @property
    def C(self) -> float:
        return self.C1
    
    @property
    def m(self) -> float:
        return self.m1
    
    def growth_rate_mm_per_cycle(self, delta_K_mpa_sqrt_mm: float) -> float:
        """
        Calculate da/dN in mm/cycle.
        
        MATLAB fCrackGrow6.m lines 100-117:
            if dK90 < dK_0
                dadN = 0;
            else
                if dK90 <= dK(2)
                    dadN = C(1)*dK90^m(1);
                else
                    dadN = C(2)*dK90^m(2);
                end
            end
        
        Args:
            delta_K_mpa_sqrt_mm: ΔK in MPa√mm (NOT MPa√m!)
        """
        # MATLAB: if dK90 < dK_0 (strict <, not <=)
        if delta_K_mpa_sqrt_mm < self.delta_K_th:
            return 0.0
        
        # MATLAB: if dK90 <= dK(2) -> stage 1, else stage 2
        if self.is_two_stage and delta_K_mpa_sqrt_mm > self.delta_K_transition:
            return self.C2 * (delta_K_mpa_sqrt_mm ** self.m2)
        
        return self.C1 * (delta_K_mpa_sqrt_mm ** self.m1)
    
    
    @classmethod
    def from_environment(cls, 
                         environment: Environment,
                         in_weld: bool,
                         cathodic: CathodicProtection) -> 'ParisLawParams':
        """
        Get Paris law parameters from MATLAB getCrackGrowthParam.m.
        
        UNITS (matching MATLAB exactly):
        - ΔK thresholds in MPa√mm (same as N/mm^1.5)
        - da/dN in m/cycle
        - C in m/(cycle × (MPa√mm)^m)
        
        MATLAB comment says "MPa sqrt(m)" but actually uses MPa√mm in calculations.
        The values 63, 144, 170, etc. are all in MPa√mm.
        """
        env = environment.value
        cath = cathodic.value
        
        # Default: MARINE + YES + -850
        params = cls(
            C1=2.1e-17, m1=5.10,
            C2=1.29e-11, m2=2.88,
            delta_K_th=63.0,          # MPa√mm
            delta_K_transition=405.0,  # MPa√mm
            environment=env, in_weld=in_weld, cathodic=cath
        )
        
        if environment == Environment.AIR:
            if in_weld:
                params = cls(
                    C1=2.1e-17, m1=5.10,
                    C2=1.29e-12, m2=2.88,
                    delta_K_th=63.0,           # MPa√mm
                    delta_K_transition=144.0,  # MPa√mm
                    environment=env, in_weld=in_weld, cathodic=cath
                )
            else:
                params = cls(
                    C1=4.8e-18, m1=5.10,
                    C2=5.86e-13, m2=2.88,
                    delta_K_th=170.0,          # MPa√mm
                    delta_K_transition=196.0,  # MPa√mm
                    environment=env, in_weld=in_weld, cathodic=cath
                )
        
        elif environment == Environment.MARINE:
            if in_weld:
                if cathodic == CathodicProtection.FREE:
                    params = cls(
                        C1=1.72e-13, m1=3.42,
                        C2=7.48e-7, m2=1.11,
                        delta_K_th=0.0,            # No threshold
                        delta_K_transition=748.0,  # MPa√mm
                        environment=env, in_weld=in_weld, cathodic=cath
                    )
                elif cathodic == CathodicProtection.MINUS_850:
                    params = cls(
                        C1=2.1e-17, m1=5.10,
                        C2=1.29e-11, m2=2.88,
                        delta_K_th=63.0,           # MPa√mm
                        delta_K_transition=405.0,  # MPa√mm
                        environment=env, in_weld=in_weld, cathodic=cath
                    )
                elif cathodic == CathodicProtection.MINUS_1100:
                    params = cls(
                        C1=2.1e-17, m1=5.10,
                        C2=1.02e-7, m2=1.40,
                        delta_K_th=63.0,           # MPa√mm
                        delta_K_transition=415.0,  # MPa√mm
                        environment=env, in_weld=in_weld, cathodic=cath
                    )
            else:  # NOT in weld
                if cathodic == CathodicProtection.FREE:
                    params = cls(
                        C1=8.55e-14, m1=3.42,
                        C2=1.93e-7, m2=1.30,
                        delta_K_th=0.0,            # No threshold
                        delta_K_transition=993.0,  # MPa√mm
                        environment=env, in_weld=in_weld, cathodic=cath
                    )
                elif cathodic == CathodicProtection.MINUS_850:
                    params = cls(
                        C1=4.37e-26, m1=8.16,
                        C2=1.32e-11, m2=2.67,
                        delta_K_th=170.0,          # MPa√mm
                        delta_K_transition=434.0,  # MPa√mm
                        environment=env, in_weld=in_weld, cathodic=cath
                    )
                elif cathodic == CathodicProtection.MINUS_1100:
                    params = cls(
                        C1=4.37e-26, m1=8.16,
                        C2=9.24e-8, m2=1.40,
                        delta_K_th=170.0,          # MPa√mm
                        delta_K_transition=514.0,  # MPa√mm
                        environment=env, in_weld=in_weld, cathodic=cath
                    )
        
        return params
    
    def to_dict(self) -> dict:
        return {
            'C1': self.C1, 'm1': self.m1,
            'C2': self.C2, 'm2': self.m2,
            'delta_K_th': self.delta_K_th,
            'delta_K_transition': self.delta_K_transition,
            'environment': self.environment,
            'in_weld': self.in_weld,
            'cathodic': self.cathodic
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ParisLawParams':
        # Handle old format with C/m
        c1 = data.get('C1', data.get('C'))
        m1 = data.get('m1', data.get('m'))
        return cls(
            C1=c1, m1=m1,
            C2=data.get('C2'), m2=data.get('m2'),
            delta_K_th=data.get('delta_K_th', 0.0),
            delta_K_transition=data.get('delta_K_transition'),
            environment=data.get('environment'),
            in_weld=data.get('in_weld'),
            cathodic=data.get('cathodic')
        )
    

@dataclass
class InitialCrack:
    """Initial crack dimensions."""
    depth_mm: float
    half_length_mm: float
    embedment_mm: float = 0.0
    
    @property
    def length_mm(self) -> float:
        """Full surface length 2c."""
        return 2 * self.half_length_mm
    
    @property
    def aspect_ratio(self) -> float:
        """a/c ratio."""
        return self.depth_mm / self.half_length_mm if self.half_length_mm > 0 else 0
    
    @property
    def a_over_2c(self) -> float:
        """a/2c ratio."""
        return self.depth_mm / self.length_mm if self.length_mm > 0 else 0
    
    def validate(self) -> List[str]:
        errors = []
        if self.depth_mm <= 0:
            errors.append("Crack depth must be positive")
        if self.half_length_mm <= 0:
            errors.append("Crack half-length must be positive")
        if self.embedment_mm < 0:
            errors.append("Embedment depth cannot be negative")
        return errors
    
    def to_dict(self) -> dict:
        return {
            'depth_mm': self.depth_mm,
            'half_length_mm': self.half_length_mm,
            'embedment_mm': self.embedment_mm
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'InitialCrack':
        if 'half_length_mm' in data:
            half_length = data['half_length_mm']
        elif 'length_mm' in data:
            half_length = data['length_mm'] / 2
        elif '2c_mm' in data:
            half_length = data['2c_mm'] / 2
        else:
            half_length = 0
        
        return cls(
            depth_mm=data['depth_mm'],
            half_length_mm=half_length,
            embedment_mm=data.get('embedment_mm', 0.0)
        )
    

@dataclass
class LoadingCondition:
    """
    Primary loading stresses.
    
    MATLAB UnstableFractureInputData.m:
        Pm0 = 0.8 * 555 = 444 MPa (ALWAYS, regardless of weld type)
        Pb0 = 0 MPa
        
    The refPm ratios [0.8, 0.67] are for refLoad calculation, NOT for Pm0.
    Pm0 is hardcoded to use pipe-pipe yield (555 MPa).
    """
    membrane_stress_mpa: float = 444.0    # Pm0 (0.8 × 555, factor already applied)
    bending_stress_mpa: float = 0.0       # Pb0
    
    # Reference ratios (for refLoad, NOT for Pm0)
    ref_membrane_ratio_pp: float = 0.80   # Pipe-Pipe (weld B)
    ref_membrane_ratio_pf: float = 0.67   # Pipe-Flange (weld A, C)
    ref_bending_ratio: float = 0.0
    
    km_misalignment: float = 1.1 
    # ===================================================================
    # MATLAB HARDCODED VALUES FOR FAD STATIC CHECK
    # From UnstableFractureInputData.m:
    #   Pm0 = 0.8 * 555 = 444 MPa (always uses pipe-pipe yield)
    #   Pb0 = 0 MPa
    # These are NOT weld-type dependent!
    # ===================================================================
    
    def get_Pm0(self, weld_type: WeldType = None) -> float:
        return self.membrane_stress_mpa   # USE THE FIELD
    
    def get_Pb0(self, weld_type: WeldType = None) -> float:
        return self.bending_stress_mpa    # USE THE FIELD
    
    def get_ref_membrane_ratio(self, weld_type: WeldType) -> float:
        """
        Get refPm ratio for weld type (used for refLoad, not Pm0).
        
        MATLAB: refPm = [0.8, 0.67] for [pipe-pipe, pipe-flange]
        """
        if weld_type.uses_pipe_pipe_properties:
            return self.ref_membrane_ratio_pp
        return self.ref_membrane_ratio_pf
    
    def get_refLoad(self, weld_type: WeldType, yield_strength: float) -> float:
        """
        Get reference load for weld type.
        
        MATLAB: Inp.refLoad = Inparam.refPm(iConct) * Inp.Y
        """
        return self.get_ref_membrane_ratio(weld_type) * yield_strength
    
    def to_dict(self) -> dict:
        return {
            'membrane_stress_mpa': self.membrane_stress_mpa,
            'bending_stress_mpa': self.bending_stress_mpa,
            'ref_membrane_ratio_pp': self.ref_membrane_ratio_pp,
            'ref_membrane_ratio_pf': self.ref_membrane_ratio_pf,
            'ref_bending_ratio': self.ref_bending_ratio,
            'km_misalignment': self.km_misalignment,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'LoadingCondition':
        # Handle old format with single ref_membrane_ratio
        if 'ref_membrane_ratio' in data and 'ref_membrane_ratio_pp' not in data:
            old_ratio = data.get('ref_membrane_ratio', 0.8)
            return cls(
                membrane_stress_mpa=data.get('membrane_stress_mpa', 444.0),
                bending_stress_mpa=data.get('bending_stress_mpa', 0.0),
                ref_membrane_ratio_pp=old_ratio,
                ref_membrane_ratio_pf=0.67,
                ref_bending_ratio=data.get('ref_bending_ratio', 0.0),
                km_misalignment=data.get('km_misalignment', 1.1),
            )
        
        return cls(
            membrane_stress_mpa=data.get('membrane_stress_mpa', 444.0),
            bending_stress_mpa=data.get('bending_stress_mpa', 0.0),
            ref_membrane_ratio_pp=data.get('ref_membrane_ratio_pp', 0.80),
            ref_membrane_ratio_pf=data.get('ref_membrane_ratio_pf', 0.67),
            ref_bending_ratio=data.get('ref_bending_ratio', 0.0),
            km_misalignment=data.get('km_misalignment', 1.1)
        )
    

@dataclass
class FatigueHistogram:
    """
    Combined VIV + Wave Motion fatigue histogram.
    From MATLAB loadHistograms: combines VIV and WM CSVs.
    """
    stress_ranges_mpa: np.ndarray     # Stress amplitudes (will be multiplied by 2 for Pm)
    cycle_counts: np.ndarray          # Number of cycles per bin
    water_depth_ft: float
    zone: Zone
    viv_stress_mpa: Optional[np.ndarray] = None
    viv_cycles: Optional[np.ndarray] = None
    wm_stress_mpa: Optional[np.ndarray] = None
    wm_cycles: Optional[np.ndarray] = None

    @property
    def total_cycles(self) -> float:
        """Total cycles per year (Ntot in MATLAB)."""
        return float(np.sum(self.cycle_counts))
    
    @property
    def num_bins(self) -> int:
        """Number of histogram bins."""
        return len(self.stress_ranges_mpa)
    
    @property
    def has_original_data(self) -> bool:
        """Check if original VIV/WM data is available."""
        return (self.viv_stress_mpa is not None and len(self.viv_stress_mpa) > 0) or \
               (self.wm_stress_mpa is not None and len(self.wm_stress_mpa) > 0)
    
    @property
    def viv_total_cycles(self) -> float:
        """Total VIV cycles."""
        return float(np.sum(self.viv_cycles)) if self.viv_cycles is not None else 0.0
    
    @property
    def wm_total_cycles(self) -> float:
        """Total WM cycles."""
        return float(np.sum(self.wm_cycles)) if self.wm_cycles is not None else 0.0
    
    def to_load_array(self) -> np.ndarray:
        """
        Convert to [Pm, Pb, N] format for crack growth calculation.
        From MATLAB loadHisto: Pm = 2 × stress amplitude (range), Pb = 0.
        
        Returns:
            Array of shape (num_bins, 3) with [Pm, Pb, N] per row
        """
        n = self.num_bins
        load_array = np.zeros((n, 3))
        load_array[:, 0] = 2 * self.stress_ranges_mpa  # Pm = 2× amplitude (full range)
        load_array[:, 1] = 0.0                          # Pb = 0 (no bending from histogram)
        load_array[:, 2] = self.cycle_counts            # N = cycles
        return load_array
    
    # def to_dict(self) -> dict:
    #     return {
    #         'stress_ranges_mpa': self.stress_ranges_mpa.tolist(),
    #         'cycle_counts': self.cycle_counts.tolist(),
    #         'water_depth_ft': self.water_depth_ft,
    #         'zone': self.zone.value,
    #         'total_cycles': self.total_cycles,
    #         'num_bins': self.num_bins
    #     }
    
    # @classmethod
    # def from_dict(cls, data: dict) -> 'FatigueHistogram':
    #     return cls(
    #         stress_ranges_mpa=np.array(data['stress_ranges_mpa']),
    #         cycle_counts=np.array(data['cycle_counts']),
    #         water_depth_ft=data['water_depth_ft'],
    #         zone=Zone(data['zone'])
    #     )
    def to_dict(self) -> dict:
        result = {
            'stress_ranges_mpa': self.stress_ranges_mpa.tolist(),
            'cycle_counts': self.cycle_counts.tolist(),
            'water_depth_ft': self.water_depth_ft,
            'zone': self.zone.value,
            'total_cycles': self.total_cycles,
            'num_bins': self.num_bins
        }
        # Include original data if available
        if self.viv_stress_mpa is not None:
            result['viv_stress_mpa'] = self.viv_stress_mpa.tolist()
            result['viv_cycles'] = self.viv_cycles.tolist() if self.viv_cycles is not None else []
        if self.wm_stress_mpa is not None:
            result['wm_stress_mpa'] = self.wm_stress_mpa.tolist()
            result['wm_cycles'] = self.wm_cycles.tolist() if self.wm_cycles is not None else []
        return result
    
    @classmethod
    def from_dict(cls, data: dict) -> 'FatigueHistogram':
        return cls(
            stress_ranges_mpa=np.array(data['stress_ranges_mpa']),
            cycle_counts=np.array(data['cycle_counts']),
            water_depth_ft=data['water_depth_ft'],
            zone=Zone(data['zone']),
            viv_stress_mpa=np.array(data['viv_stress_mpa']) if 'viv_stress_mpa' in data else None,
            viv_cycles=np.array(data['viv_cycles']) if 'viv_cycles' in data else None,
            wm_stress_mpa=np.array(data['wm_stress_mpa']) if 'wm_stress_mpa' in data else None,
            wm_cycles=np.array(data['wm_cycles']) if 'wm_cycles' in data else None,
        )


@dataclass
class AnalysisControl:
    """
    Analysis control parameters.
    From MATLAB: Nblock, Nincrement, max iterations.
    """
    n_blocks: int = 1             # Nblock in MATLAB
    n_increments: int = 1       # Nincrement in MATLAB
    max_years: int = 60           # Maximum years to simulate
    bs7910_version: BS7910Version = BS7910Version.V2015
    store_history: bool = True    # Store full crack growth history
    history_interval: int = 1     # Store every Nth state
    
    def validate(self) -> List[str]:
        """Return list of validation errors."""
        errors = []
        if self.n_blocks < 1:
            errors.append("n_blocks must be at least 1")
        if self.n_increments < 1:
            errors.append("n_increments must be at least 1")
        if self.max_years < 1:
            errors.append("max_years must be at least 1")
        return errors
    
    def to_dict(self) -> dict:
        return {
            'n_blocks': self.n_blocks,
            'n_increments': self.n_increments,
            'max_years': self.max_years,
            'bs7910_version': self.bs7910_version.value,
            'store_history': self.store_history,
            'history_interval': self.history_interval
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'AnalysisControl':
        return cls(
            n_blocks=data.get('n_blocks', 1),
            n_increments=data.get('n_increments', 1),
            max_years=data.get('max_years', 60),
            bs7910_version=BS7910Version(data.get('bs7910_version', 2015)),
            store_history=data.get('store_history', True),
            history_interval=data.get('history_interval', 1)
        )


# ===========================================================================
# JOINT DEFINITION
# ===========================================================================

@dataclass
class JointDefinition:
    """
    Complete joint definition for analysis.
    From MATLAB jointData spreadsheet.
    """
    joint_id: str
    weld_type: WeldType
    crack_location: CrackLocation
    zone: Zone
    initial_crack: InitialCrack
    
    # Optional overrides (if None, use session defaults)
    material_override: Optional[MaterialProperties] = None
    scf_override: Optional[SCFValues] = None
    loading_override: Optional[LoadingCondition] = None
    
    def validate(self) -> List[str]:
        """Return list of validation errors."""
        errors = []
        if not self.joint_id:
            errors.append("Joint ID is required")
        errors.extend(self.initial_crack.validate())
        return errors
    
    def to_dict(self) -> dict:
        return {
            'joint_id': self.joint_id,
            'weld_type': self.weld_type.value,
            'crack_location': self.crack_location.value,
            'zone': self.zone.value,
            'initial_crack': self.initial_crack.to_dict(),
            'material_override': self.material_override.to_dict() if self.material_override else None,
            'scf_override': self.scf_override.to_dict() if self.scf_override else None,
            'loading_override': self.loading_override.to_dict() if self.loading_override else None
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'JointDefinition':
        return cls(
            joint_id=data['joint_id'],
            weld_type=WeldType.from_string(data['weld_type']),
            crack_location=CrackLocation.from_string(data['crack_location']),
            zone=Zone.from_string(data['zone']),
            initial_crack=InitialCrack.from_dict(data['initial_crack']),
            material_override=MaterialProperties.from_dict(data['material_override']) if data.get('material_override') else None,
            scf_override=SCFValues.from_dict(data['scf_override']) if data.get('scf_override') else None,
            loading_override=LoadingCondition.from_dict(data['loading_override']) if data.get('loading_override') else None
        )
    
    @classmethod
    def from_excel_row(cls, row: list) -> 'JointDefinition':
        """
        Create from Excel row.
        Expected columns: [Joint#, WeldID, a, 2c, p, Type, Zone]
        From MATLAB loadJointList.
        """
        return cls(
            joint_id=str(row[0]),
            weld_type=WeldType.from_string(str(row[1])),
            initial_crack=InitialCrack(
                depth_mm=float(row[2]),
                half_length_mm=float(row[3]) / 2,  # 2c -> c
                embedment_mm=float(row[4]) if row[4] and not np.isnan(float(row[4])) else 0.0
            ),
            crack_location=CrackLocation.from_string(str(row[5])),
            zone=Zone.from_string(str(row[6]))
        )


# ===========================================================================
# OUTPUT DATACLASSES
# ===========================================================================

@dataclass
class CrackState:
    """
    Current crack state at a point in time.
    From MATLAB Mstore array columns.
    """
    a_mm: float               # Current depth
    c_mm: float               # Current half-length
    cycles: float             # Accumulated cycles
    years: float              # Equivalent years
    
    # FAD coordinates
    Kr: float = 0.0
    Lr: float = 0.0
    Kr_dyn: float = 0.0    # ADD: Dynamic (from histogram Pm) - for operational view
    Lr_dyn: float = 0.0

    # Stress intensity factors
    K0_mpa_sqrt_m: float = 0.0    # At 0° (surface/length direction)
    K90_mpa_sqrt_m: float = 0.0   # At 90° (deepest point/depth direction)
    delta_K_mpa_sqrt_mm: float = 0.0  # ΔK used for growth
    
    # Growth rates
    da_dN: float = 0.0        # Depth growth rate (mm/cycle)
    dc_dN: float = 0.0        # Half-length growth rate (mm/cycle)
    
    @property
    def aspect_ratio(self) -> float:
        """a/c ratio."""
        return self.a_mm / self.c_mm if self.c_mm > 0 else 0
    
    @property
    def length_mm(self) -> float:
        """Full surface length 2c."""
        return 2 * self.c_mm
    
    def to_dict(self) -> dict:
        return {
            'a_mm': self.a_mm,
            'c_mm': self.c_mm,
            '2c_mm': self.length_mm,
            'cycles': self.cycles,
            'years': self.years,
            'Kr': self.Kr,
            'Lr': self.Lr,
            'K0': self.K0_mpa_sqrt_m,
            'K90': self.K90_mpa_sqrt_m,
            'delta_K': self.delta_K_mpa_sqrt_mm,
            'da_dN': self.da_dN,
            'dc_dN': self.dc_dN
        }


@dataclass
class CrackGrowthHistory:
    """
    Complete crack growth history.
    Corresponds to MATLAB Mstore matrix.
    """
    states: List[CrackState] = field(default_factory=list)
    fad_curve_Lr: Optional[List[float]] = None  
    fad_curve_Kr: Optional[List[float]] = None  

    def add_state(self, state: CrackState):
        """Add a state to the history."""
        self.states.append(state)
    
    def __len__(self) -> int:
        return len(self.states)
    
    @property
    def depths(self) -> np.ndarray:
        """Array of crack depths."""
        return np.array([s.a_mm for s in self.states])
    
    @property
    def lengths(self) -> np.ndarray:
        """Array of crack lengths (2c)."""
        return np.array([s.length_mm for s in self.states])
    
    @property
    def half_lengths(self) -> np.ndarray:
        """Array of crack half-lengths (c)."""
        return np.array([s.c_mm for s in self.states])
    
    @property
    def cycles(self) -> np.ndarray:
        """Array of cycle counts."""
        return np.array([s.cycles for s in self.states])
    
    @property
    def years(self) -> np.ndarray:
        """Array of years."""
        return np.array([s.years for s in self.states])
    
    @property
    def Kr_values(self) -> np.ndarray:
        """Array of Kr values."""
        return np.array([s.Kr for s in self.states])
    
    @property
    def Lr_values(self) -> np.ndarray:
        """Array of Lr values."""
        return np.array([s.Lr for s in self.states])
    
    @property
    def Lr_dyn_values(self) -> np.ndarray:
        return np.array([s.Lr_dyn for s in self.states])

    @property
    def Kr_dyn_values(self) -> np.ndarray:
        return np.array([s.Kr_dyn for s in self.states])

    @property
    def delta_K_values(self) -> np.ndarray:
        """Array of ΔK values."""
        return np.array([s.delta_K_mpa_sqrt_mm for s in self.states])
    
    def to_dataframe(self):
        """Convert to pandas DataFrame for export."""
        import pandas as pd
        return pd.DataFrame([s.to_dict() for s in self.states])
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            'num_states': len(self.states),
            'states': [s.to_dict() for s in self.states],
            'fad_curve_Lr': self.fad_curve_Lr,  # ADD
            'fad_curve_Kr': self.fad_curve_Kr,  # ADD
        }


@dataclass
class FADCurve:
    """
    Failure Assessment Diagram curve.
    From MATLAB kLimit function.
    """
    Lr_values: np.ndarray
    Kr_values: np.ndarray
    Lr_max: float
    Y1: float                 # Kr at Lr=1
    version: BS7910Version
    
    def is_inside(self, Lr: float, Kr: float) -> bool:
        """
        Check if point (Lr, Kr) is inside the safe region.
        Returns True if the crack is stable.
        """
        if Lr >= self.Lr_max or Lr < 0:
            return False
        if Kr < 0:
            return False
        
        # Interpolate Kr_limit at this Lr
        Kr_limit = np.interp(Lr, self.Lr_values, self.Kr_values)
        return Kr <= Kr_limit
    
    def get_kr_limit(self, Lr: float) -> float:
        """Get the Kr limit at a given Lr."""
        if Lr >= self.Lr_max:
            return 0.0
        return float(np.interp(Lr, self.Lr_values, self.Kr_values))
    
    def to_dict(self) -> dict:
        return {
            'Lr_values': self.Lr_values.tolist(),
            'Kr_values': self.Kr_values.tolist(),
            'Lr_max': self.Lr_max,
            'Y1': self.Y1,
            'version': self.version.value
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'FADCurve':
        return cls(
            Lr_values=np.array(data['Lr_values']),
            Kr_values=np.array(data['Kr_values']),
            Lr_max=data['Lr_max'],
            Y1=data['Y1'],
            version=BS7910Version(data['version'])
        )


@dataclass
class CrackGrowthResult:
    """
    Complete result for one joint analysis.
    Summary of fCrackGrow6 output.
    """
    joint_id: str
    
    # Final crack state
    final_a_mm: float
    final_2c_mm: float
    
    
    # Life metrics
    cycles_to_failure: float
    remaining_life_years: float
    histogram_loops: int          # Number of histogram loops (years) simulated
    
    # Failure info
    failure_mode: FailureMode
    final_Kr: float
    final_Lr: float
    
    # Geometry ratios at failure
    a_over_B: float               # a/wall_thickness
    a_over_2c: float              # a/2c
    
    # Material parameters used
    kmat_mpa_sqrt_m: float
    paris_law: ParisLawParams
    
    # Optional history
    history: Optional[CrackGrowthHistory] = None
    
    # Timing
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    calculation_time_seconds: Optional[float] = None
    error_message: Optional[str] = None
    
    stable_a_mm: float = 0.0
    stable_2c_mm: float = 0.0

    def to_dict(self) -> dict:
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"DEBUG to_dict: stable_a_mm={self.stable_a_mm}, stable_2c_mm={self.stable_2c_mm}")
        return {
            'joint_id': self.joint_id,
            'final_a_mm': self.final_a_mm,
            'final_2c_mm': self.final_2c_mm,
            'stable_a_mm': self.stable_a_mm,      
            'stable_2c_mm': self.stable_2c_mm,
            'cycles_to_failure': self.cycles_to_failure,
            'remaining_life_years': self.remaining_life_years,
            'histogram_loops': self.histogram_loops,
            'failure_mode': self.failure_mode.value,
            'final_Kr': self.final_Kr,
            'final_Lr': self.final_Lr,
            'a_over_B': self.a_over_B,
            'a_over_2c': self.a_over_2c,
            'kmat_mpa_sqrt_m': self.kmat_mpa_sqrt_m,
            'paris_law': self.paris_law.to_dict(),
            'started_at': self.started_at,
            'completed_at': self.completed_at,
            'calculation_time_seconds': self.calculation_time_seconds,
            'error_message': self.error_message
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'CrackGrowthResult':
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"DEBUG from_dict: stable_a_mm={data.get('stable_a_mm')}, stable_2c_mm={data.get('stable_2c_mm')}")
        return cls(
            joint_id=data['joint_id'],
            final_a_mm=data['final_a_mm'],
            final_2c_mm=data['final_2c_mm'],
            cycles_to_failure=data['cycles_to_failure'],
            remaining_life_years=data['remaining_life_years'],
            histogram_loops=data['histogram_loops'],
            failure_mode=FailureMode(data['failure_mode']),
            final_Kr=data['final_Kr'],
            final_Lr=data['final_Lr'],
            a_over_B=data['a_over_B'],
            a_over_2c=data['a_over_2c'],
            kmat_mpa_sqrt_m=data['kmat_mpa_sqrt_m'],
            paris_law=ParisLawParams.from_dict(data['paris_law']),
            started_at=data.get('started_at'),
            completed_at=data.get('completed_at'),
            calculation_time_seconds=data.get('calculation_time_seconds'),
            error_message=data.get('error_message'),
            stable_a_mm=data.get('stable_a_mm', 0.0),      # ADD THIS
            stable_2c_mm=data.get('stable_2c_mm', 0.0),   
        )


# ===========================================================================
# SESSION CONFIGURATION
# ===========================================================================


@dataclass
class FatigueSessionConfig:
    """Complete session configuration."""
    geometry: PipeGeometry
    material_pipe_pipe: MaterialProperties
    material_pipe_flange: MaterialProperties
    scf_pipe_pipe: SCFValues
    scf_pipe_flange: SCFValues
    weld_geometry: WeldGeometry
    environment: Environment = Environment.MARINE
    in_weld: bool = True
    cathodic_protection: CathodicProtection = CathodicProtection.MINUS_850
    default_loading: LoadingCondition = field(default_factory=LoadingCondition)
    analysis_control: AnalysisControl = field(default_factory=AnalysisControl)
    water_depth_ft: float = 5000.0
    histogram_dataset_id: Optional[str] = None
    
    def get_material(self, weld_type: WeldType) -> MaterialProperties:
        """Get material properties for weld type."""
        if weld_type.uses_pipe_pipe_properties:
            return self.material_pipe_pipe
        return self.material_pipe_flange
    
    def get_scf(self, weld_type: WeldType) -> SCFValues:
        """Get SCF values for weld type."""
        if weld_type.uses_pipe_pipe_properties:
            return self.scf_pipe_pipe
        return self.scf_pipe_flange
    
    # def get_paris_law(self) -> ParisLawParams:
    #     """Get Paris law parameters from environment settings."""
    #     return ParisLawParams.from_environment(
    #         self.environment,
    #         self.in_weld,
    #         self.cathodic_protection
    #     )
    def get_paris_law(self) -> ParisLawParams:
        """
        Get Paris law parameters, checking for custom values first.
        
        Logic:
        1. If any custom paris_* column is non-NULL -> use custom values
        2. Otherwise -> derive from environment/in_weld/cathodic
        
        Returns:
            ParisLawParams with appropriate values and is_custom flag
        """
        # Check if any custom Paris values are set
        has_custom = self.paris_C1 is not None
        
        if has_custom:
            # Use custom values from database
            return ParisLawParams(
                C1=self.paris_C1,
                m1=self.paris_m1 if self.paris_m1 is not None else 3.0,
                C2=self.paris_C2,
                m2=self.paris_m2,
                delta_K_th=self.paris_delta_K_th if self.paris_delta_K_th is not None else 0.0,
                delta_K_transition=self.paris_delta_K_trans if self.paris_delta_K_trans is not None else 0.0,
                environment=self.environment,
                in_weld=bool(self.in_weld),
                cathodic=self.cathodic_protection,
                is_custom=True,
            )
        
        # Derive from environment (existing behavior)
        environment = Environment.from_string(self.environment)
        cathodic = CathodicProtection.from_string(self.cathodic_protection) if self.cathodic_protection else None
        in_weld = bool(self.in_weld)
        
        return ParisLawParams.from_environment(environment, in_weld, cathodic)


    def get_fad_constants(self) -> dict:
        """
        Get FAD assessment constants (Pm0, Pb0, km).
        
        NOTE: These ONLY affect the static FAD limit check, NOT crack growth rates!
        - Pm0/Pb0 -> used in _check_static_fad_limit() to determine Kr_lim, Lr_lim
        - Histogram Pm/Pb -> used for ΔK calculation and actual crack growth
        
        NULL in database = use application default from fad_constants.py
        
        Returns dict with:
            pm0_mpa: Static design membrane stress
            pb0_mpa: Static design bending stress
            km_misalignment: Misalignment factor
        """
        from app.services.fatigue.fad_constants import PM0_DEFAULT, PB0_DEFAULT, KM_DEFAULT
        
        return {
            'pm0_mpa': self.primary_membrane_mpa if self.primary_membrane_mpa is not None else PM0_DEFAULT,
            'pb0_mpa': self.primary_bending_mpa if self.primary_bending_mpa is not None else PB0_DEFAULT,
            'km_misalignment': self.km_misalignment if self.km_misalignment is not None else KM_DEFAULT,
        }


    # ===============================================================================
    # NEW: STANDARD PARIS LAW VALUES LOOKUP
    # ===============================================================================

    def get_standard_paris_values(
        environment: str, 
        in_weld: bool, 
        cathodic: Optional[str]
    ) -> dict:
        """
        Get standard Paris law values for display/comparison.
        
        Args:
            environment: 'AIR' or 'MARINE'
            in_weld: True if crack in weld HAZ
            cathodic: 'FREE', '-850', '-1100' or None
            
        Returns:
            Dict with C1, m1, C2, m2, delta_K_th, delta_K_transition
        """
        env = Environment.from_string(environment)
        cat = CathodicProtection.from_string(cathodic) if cathodic else None
        
        paris = ParisLawParams.from_environment(env, in_weld, cat)
        
        return {
            'C1': paris.C1,
            'm1': paris.m1,
            'C2': paris.C2,
            'm2': paris.m2,
            'delta_K_th': paris.delta_K_th,
            'delta_K_transition': paris.delta_K_transition,
        }
    
    def get_Pm0(self, weld_type: WeldType) -> float:
        """Get Pm0 for FAD assessment."""
        material = self.get_material(weld_type)
        return self.default_loading.get_Pm0(weld_type, material.yield_strength_mpa)
    
    def get_Pb0(self, weld_type: WeldType) -> float:
        """Get Pb0 for FAD assessment."""
        material = self.get_material(weld_type)
        return self.default_loading.get_Pb0(weld_type, material.yield_strength_mpa)
    
    def validate(self) -> List[str]:
        """Return list of validation errors."""
        errors = []
        errors.extend(self.geometry.validate())
        errors.extend(self.material_pipe_pipe.validate())
        errors.extend(self.material_pipe_flange.validate())
        errors.extend(self.analysis_control.validate())
        return errors
    
    def to_dict(self) -> dict:
        return {
            'geometry': self.geometry.to_dict(),
            'material_pipe_pipe': self.material_pipe_pipe.to_dict(),
            'material_pipe_flange': self.material_pipe_flange.to_dict(),
            'scf_pipe_pipe': self.scf_pipe_pipe.to_dict(),
            'scf_pipe_flange': self.scf_pipe_flange.to_dict(),
            'weld_geometry': self.weld_geometry.to_dict(),
            'environment': self.environment.value,
            'in_weld': self.in_weld,
            'cathodic_protection': self.cathodic_protection.value,
            'default_loading': self.default_loading.to_dict(),
            'analysis_control': self.analysis_control.to_dict(),
            'water_depth_ft': self.water_depth_ft,
            'histogram_dataset_id': self.histogram_dataset_id
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'FatigueSessionConfig':
        return cls(
            geometry=PipeGeometry.from_dict(data['geometry']),
            material_pipe_pipe=MaterialProperties.from_dict(data['material_pipe_pipe']),
            material_pipe_flange=MaterialProperties.from_dict(data['material_pipe_flange']),
            scf_pipe_pipe=SCFValues.from_dict(data['scf_pipe_pipe']),
            scf_pipe_flange=SCFValues.from_dict(data['scf_pipe_flange']),
            weld_geometry=WeldGeometry.from_dict(data['weld_geometry']),
            environment=Environment.from_string(data['environment']),
            in_weld=data['in_weld'],
            cathodic_protection=CathodicProtection.from_string(data['cathodic_protection']),
            default_loading=LoadingCondition.from_dict(data['default_loading']),
            analysis_control=AnalysisControl.from_dict(data['analysis_control']),
            water_depth_ft=data['water_depth_ft'],
            histogram_dataset_id=data.get('histogram_dataset_id')
        )
    
    @classmethod
    def create_default(cls) -> 'FatigueSessionConfig':
        """Create configuration with default values from MATLAB."""
        return cls(
            geometry=PipeGeometry(
                outer_diameter_mm=21.5 * 25.4,  # 21.5 inches -> mm
                wall_thickness_mm=1.0 * 25.4     # 1 inch -> mm
            ),
            material_pipe_pipe=MaterialProperties(
                yield_strength_mpa=555,
                ultimate_strength_mpa=625
            ),
            material_pipe_flange=MaterialProperties(
                yield_strength_mpa=529,
                ultimate_strength_mpa=691
            ),
            scf_pipe_pipe=SCFValues(ktm=1.1, ktb=1.0, ksr=1.1),
            scf_pipe_flange=SCFValues(ktm=1.1, ktb=1.0, ksr=1.1),
            weld_geometry=WeldGeometry(
                attachment_length_mm=10.0,
                hi_low_mm=1.0,
                wt_tolerance_percent=0.0
            ),
            default_loading=LoadingCondition(
                ref_membrane_ratio_pp=0.80,   # Pipe-Pipe (weld B)
                ref_membrane_ratio_pf=0.67,   # Pipe-Flange (weld A, C)
                ref_bending_ratio=0.0
            )
        )
    

# ===========================================================================
# SESSION DATA TYPES (for state persistence)
# ===========================================================================

@dataclass
class ResultHistory:
    """History arrays for chart visualization."""
    years: List[float] = field(default_factory=list)
    a_mm: List[float] = field(default_factory=list)
    two_c_mm: List[float] = field(default_factory=list)
    Lr: List[float] = field(default_factory=list)
    Kr: List[float] = field(default_factory=list)
    Lr_dyn: List[float] = field(default_factory=list)  # ADD
    Kr_dyn: List[float] = field(default_factory=list)  # ADD
    delta_K: List[float] = field(default_factory=list)
    fad_curve_Lr: Optional[List[float]] = None  # ADD
    fad_curve_Kr: Optional[List[float]] = None  # ADD

    def to_dict(self) -> Dict[str, Any]:
        return {
            'years': self.years,
            'a_mm': self.a_mm,
            'two_c_mm': self.two_c_mm,
            'Lr': self.Lr,
            'Kr': self.Kr,
            'Lr_dyn': self.Lr_dyn,          
            'Kr_dyn': self.Kr_dyn,    
            'delta_K': self.delta_K,
            'fad_curve_Lr': self.fad_curve_Lr,  # ADD
            'fad_curve_Kr': self.fad_curve_Kr,  # ADD
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ResultHistory':
        if not data:
            return cls()
        return cls(
            years=data.get('years', []),
            a_mm=data.get('a_mm', []),
            two_c_mm=data.get('two_c_mm', []),
            Lr=data.get('Lr', []),
            Kr=data.get('Kr', []),
            Lr_dyn=data.get('Lr_dyn', []),   
            Kr_dyn=data.get('Kr_dyn', []),
            delta_K=data.get('delta_K', []),
            fad_curve_Lr=data.get('fad_curve_Lr'),  # ADD
            fad_curve_Kr=data.get('fad_curve_Kr'),  # ADD
        )
    
    @classmethod
    def from_crack_growth_history(cls, history: 'CrackGrowthHistory') -> 'ResultHistory':
        """Create from CrackGrowthHistory object."""
        if history is None or len(history) == 0:
            return cls()
        
        #DEBUG
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"from_crack_growth_history DEBUG:")
        logger.warning(f"  history.Lr_dyn_values length: {len(history.Lr_dyn_values)}")
        logger.warning(f"  history.Kr_dyn_values length: {len(history.Kr_dyn_values)}")
        if len(history.Lr_dyn_values) > 0:
            logger.warning(f"  Lr_dyn first 3: {history.Lr_dyn_values[:3]}")

        return cls(
            years=history.years.tolist(),
            a_mm=history.depths.tolist(),
            two_c_mm=history.lengths.tolist(),
            Lr=history.Lr_values.tolist(),
            Kr=history.Kr_values.tolist(),
            Lr_dyn=history.Lr_dyn_values.tolist(),   
            Kr_dyn=history.Kr_dyn_values.tolist(),
            delta_K=history.delta_K_values.tolist(),
            fad_curve_Lr=history.fad_curve_Lr,  
            fad_curve_Kr=history.fad_curve_Kr,  
            
        )


@dataclass
class ResultWithHistory:
    """Complete result including history for charts."""
    # Summary values
    remaining_life_years: float
    failure_mode: str
    final_a_mm: float
    final_2c_mm: float
    final_Lr: float
    final_Kr: float
    cycles_to_failure: int
    histogram_loops: int
    a_over_B: float
    a_over_2c: float
    kmat_mpa_sqrt_m: float
    
    # History for charts
    history: ResultHistory
    
    # Metadata
    calculated_at: Optional[str] = None
    calculation_time_seconds: Optional[float] = None
    inputs_snapshot: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'remaining_life_years': self.remaining_life_years,
            'failure_mode': self.failure_mode,
            'final_a_mm': self.final_a_mm,
            'final_2c_mm': self.final_2c_mm,
            'final_Lr': self.final_Lr,
            'final_Kr': self.final_Kr,
            'cycles_to_failure': self.cycles_to_failure,
            'histogram_loops': self.histogram_loops,
            'a_over_B': self.a_over_B,
            'a_over_2c': self.a_over_2c,
            'kmat_mpa_sqrt_m': self.kmat_mpa_sqrt_m,
            'history': self.history.to_dict(),
            'calculated_at': self.calculated_at,
            'calculation_time_seconds': self.calculation_time_seconds,
        }
    
    @property
    def failure_mode_display(self) -> str:
        """Get display name for failure mode."""
        display_map = {
            'FAD': 'FAD Failure',
            'WALL': 'Wall Penetration', 
            'MAX_CYCLES': 'Max Cycles',
            'MAX_YEARS': 'Max Years',
        }
        return display_map.get(self.failure_mode, self.failure_mode)


@dataclass
class JointWithResult:
    """Joint definition combined with its result (if any)."""
    db_id: str
    joint_id: str
    definition: JointDefinition
    status: str
    result: Optional[ResultWithHistory] = None
    error_message: Optional[str] = None
    inputs_hash: Optional[str] = None


@dataclass
class FullSessionData:
    """Complete session data for hydrating UI state."""
    session_id: str
    name: str
    created_at: str
    updated_at: str
    config: FatigueSessionConfig
    joints: List[JointWithResult]
    total_joints: int
    completed_joints: int
    
    @property
    def has_results(self) -> bool:
        return any(j.result is not None for j in self.joints)
    
    @property
    def first_joint(self) -> Optional[JointWithResult]:
        """Get first joint if exists."""
        return self.joints[0] if self.joints else None

def compute_inputs_hash(config: 'FatigueSessionConfig', joint: 'JointDefinition') -> str:
    """
    Compute hash of inputs for change detection.
    
    Args:
        config: Session configuration
        joint: Joint definition
        
    Returns:
        Hash string
    """
    import hashlib
    import json
    
    # Build dict of values that affect calculation
    inputs = {
        # Geometry
        'od': config.geometry.outer_diameter_mm,
        'wt': config.geometry.wall_thickness_mm,
        
        # Material (pipe-pipe)
        'pp_yield': config.material_pipe_pipe.yield_strength_mpa,
        'pp_uts': config.material_pipe_pipe.ultimate_strength_mpa,
        'pp_e': config.material_pipe_pipe.elastic_modulus_mpa,
        'pp_ctod': config.material_pipe_pipe.ctod_mm,
        
        # Material (pipe-flange)  
        'pf_yield': config.material_pipe_flange.yield_strength_mpa,
        'pf_uts': config.material_pipe_flange.ultimate_strength_mpa,
        
        # SCF
        'scf_pp': [config.scf_pipe_pipe.ktm, config.scf_pipe_pipe.ktb, config.scf_pipe_pipe.ksr],
        'scf_pf': [config.scf_pipe_flange.ktm, config.scf_pipe_flange.ktb, config.scf_pipe_flange.ksr],
        
        # Environment
        'env': config.environment.value,
        'cp': config.cathodic_protection.value,
        'in_weld': config.in_weld,
        
        # Analysis control
        'max_years': config.analysis_control.max_years,
        'bs7910': config.analysis_control.bs7910_version.value,
        
        # Histogram
        'water_depth': config.water_depth_ft,
        'histogram_path': config.histogram_dataset_id,
        
        # Joint specifics
        'weld_type': joint.weld_type.value,
        'crack_location': joint.crack_location.value,
        'zone': joint.zone.value,
        'initial_a': joint.initial_crack.depth_mm,
        'initial_2c': joint.initial_crack.length_mm,
        'embedment': joint.initial_crack.embedment_mm,
    }
    
    # Create stable JSON string and hash it
    json_str = json.dumps(inputs, sort_keys=True)
    return hashlib.sha256(json_str.encode()).hexdigest()[:16]