# # app/screens/fatigue/shared/types.py
# """
# Fatigue module type definitions.

# All dataclasses and enums used throughout the fatigue module.
# Based on BS7910:2015 and MATLAB implementation.
# """

# from __future__ import annotations
# from dataclasses import dataclass, field
# from enum import Enum
# from typing import Optional, List, Dict, Any, Tuple
# import numpy as np
# import json
# import math

# # ===========================================================================
# # ENUMS
# # ===========================================================================

# # class WeldType(Enum):
# #     """
# #     Weld type determines SCF selection.
# #     From MATLAB: 'A', 'B', 'C' in jointData spreadsheet.
# #     """
# #     PIPE_PIPE = 'B'           # Pipe-to-Pipe weld -> uses index 1 (array index 0)
# #     PIPE_FLANGE_BOX = 'A'     # Box End (Flange->Pipe) -> uses index 2 (array index 1)
# #     PIPE_FLANGE_PIN = 'C'     # Pin End (Flange->Pipe) -> uses index 2 (array index 1)
    
# #     @property
# #     def scf_index(self) -> int:
# #         """
# #         Return 0 for pipe-pipe, 1 for pipe-flange.
# #         Matches MATLAB: SCF_ktm(1) for pipe-pipe, SCF_ktm(2) for pipe-flange.
# #         """
# #         return 0 if self == WeldType.PIPE_PIPE else 1
    
# #     @property
# #     def material_index(self) -> int:
# #         """
# #         Return 0 for pipe-pipe, 1 for pipe-flange.
# #         Matches MATLAB: Yield(1) for pipe-pipe, Yield(2) for pipe-flange.
# #         """
# #         return 0 if self == WeldType.PIPE_PIPE else 1
    
# #     @property
# #     def display_name(self) -> str:
# #         return {
# #             WeldType.PIPE_PIPE: 'Pipe-Pipe (B)',
# #             WeldType.PIPE_FLANGE_BOX: 'Box End (A)',
# #             WeldType.PIPE_FLANGE_PIN: 'Pin End (C)'
# #         }[self]
    
# #     @classmethod
# #     def from_string(cls, value: str) -> 'WeldType':
# #         """Parse from string value."""
# #         value = value.upper().strip()
# #         mapping = {'A': cls.PIPE_FLANGE_BOX, 'B': cls.PIPE_PIPE, 'C': cls.PIPE_FLANGE_PIN}
# #         if value in mapping:
# #             return mapping[value]
# #         raise ValueError(f"Invalid weld type: {value}. Must be A, B, or C.")

# class WeldType(Enum):
#     """
#     Weld type determines which material/SCF set to use.
#     From MATLAB: 'A', 'B', 'C' in jointData spreadsheet.
#     """
#     PIPE_PIPE = 'B'           # Pipe-to-Pipe weld -> uses index 1 (array index 0)
#     PIPE_FLANGE_BOX = 'A'     # Box End (Flange->Pipe) -> uses index 2 (array index 1)
#     PIPE_FLANGE_PIN = 'C'     # Pin End (Flange->Pipe) -> uses index 2 (array index 1)
    
#     @property
#     def uses_pipe_pipe_properties(self) -> bool:
#         """True if this weld type uses pipe-pipe material/SCF."""
#         return self == WeldType.PIPE_PIPE
    
#     @property
#     def scf_index(self) -> int:
#         """Return 0 for pipe-pipe, 1 for pipe-flange."""
#         return 0 if self == WeldType.PIPE_PIPE else 1
    
#     @property
#     def material_index(self) -> int:
#         """Return 0 for pipe-pipe, 1 for pipe-flange."""
#         return 0 if self == WeldType.PIPE_PIPE else 1
    
#     @property
#     def display_name(self) -> str:
#         return {
#             WeldType.PIPE_PIPE: 'Pipe-Pipe (B)',
#             WeldType.PIPE_FLANGE_BOX: 'Box End (A)',
#             WeldType.PIPE_FLANGE_PIN: 'Pin End (C)'
#         }[self]
    
#     @property
#     def property_set_name(self) -> str:
#         """Name of which property set this uses."""
#         return 'Pipe-Pipe' if self.uses_pipe_pipe_properties else 'Pipe-Flange'
    
#     @classmethod
#     def from_string(cls, value: str) -> 'WeldType':
#         """Parse from string value."""
#         value = value.upper().strip()
#         mapping = {'A': cls.PIPE_FLANGE_BOX, 'B': cls.PIPE_PIPE, 'C': cls.PIPE_FLANGE_PIN}
#         if value in mapping:
#             return mapping[value]
#         raise ValueError(f"Invalid weld type: {value}. Must be A, B, or C.")


# # class CrackLocation(Enum):
# #     """
# #     Crack location determines which BS7910 SIF equations to use.
# #     From MATLAB: crackType in evalFlawSize3.
# #     """
# #     EXTERNAL = 'EXT'          # External surface -> m734, p104
# #     INTERNAL = 'INT'          # Internal surface -> m732, p102
# #     EMBEDDED = 'EMB'          # Embedded flaw -> m736, p106
# #     PLATE = 'PLT'             # Surface in plate -> m734/m41, p61
# #     EMBEDDED_PLATE = 'EPL'    # Embedded in plate -> m43, p63
    
# #     @property
# #     def display_name(self) -> str:
# #         return {
# #             CrackLocation.EXTERNAL: 'External Surface',
# #             CrackLocation.INTERNAL: 'Internal Surface',
# #             CrackLocation.EMBEDDED: 'Embedded',
# #             CrackLocation.PLATE: 'Plate Surface',
# #             CrackLocation.EMBEDDED_PLATE: 'Plate Embedded'
# #         }[self]
    
# #     @property
# #     def matlab_name(self) -> str:
# #         """Return MATLAB-compatible name for equations."""
# #         return {
# #             CrackLocation.EXTERNAL: 'EXTERNAL',
# #             CrackLocation.INTERNAL: 'INTERNAL',
# #             CrackLocation.EMBEDDED: 'EMBEDDED',
# #             CrackLocation.PLATE: 'PLATE',
# #             CrackLocation.EMBEDDED_PLATE: 'EMBEDDEDPLATE'
# #         }[self]
    
# #     @classmethod
# #     def from_string(cls, value: str) -> 'CrackLocation':
# #         """Parse from string value (flexible matching)."""
# #         value = value.upper().strip()
# #         mapping = {
# #             'EXT': cls.EXTERNAL, 'EXTERNAL': cls.EXTERNAL,
# #             'INT': cls.INTERNAL, 'INTERNAL': cls.INTERNAL,
# #             'EMB': cls.EMBEDDED, 'EMBEDDED': cls.EMBEDDED,
# #             'PLT': cls.PLATE, 'PLATE': cls.PLATE,
# #             'EPL': cls.EMBEDDED_PLATE, 'EMBEDDEDPLATE': cls.EMBEDDED_PLATE,
# #             'EMBPLATE': cls.EMBEDDED_PLATE
# #         }
# #         if value in mapping:
# #             return mapping[value]
# #         raise ValueError(f"Invalid crack location: {value}")

# class CrackLocation(Enum):
#     """
#     Crack location determines which BS7910 SIF equations to use.
#     From MATLAB: crackType in evalFlawSize3.
#     """
#     EXTERNAL = 'EXT'          # External surface -> m734, p104
#     INTERNAL = 'INT'          # Internal surface -> m732, p102
#     EMBEDDED = 'EMB'          # Embedded flaw -> m736, p106
#     PLATE = 'PLT'             # Surface in plate -> m734/m41, p61
#     EMBEDDED_PLATE = 'EPL'    # Embedded in plate -> m43, p63
    
#     @property
#     def is_embedded(self) -> bool:
#         """True if this is an embedded flaw (needs embedment depth p)."""
#         return self in (CrackLocation.EMBEDDED, CrackLocation.EMBEDDED_PLATE)
    
#     @property
#     def is_internal(self) -> bool:
#         """True if crack is on internal surface."""
#         return self == CrackLocation.INTERNAL
    
#     @property
#     def is_plate(self) -> bool:
#         """True if using plate equations (not cylinder)."""
#         return self in (CrackLocation.PLATE, CrackLocation.EMBEDDED_PLATE)
    
#     @property
#     def display_name(self) -> str:
#         return {
#             CrackLocation.EXTERNAL: 'External Surface',
#             CrackLocation.INTERNAL: 'Internal Surface',
#             CrackLocation.EMBEDDED: 'Embedded',
#             CrackLocation.PLATE: 'Plate Surface',
#             CrackLocation.EMBEDDED_PLATE: 'Plate Embedded'
#         }[self]
    
#     @property
#     def matlab_name(self) -> str:
#         """Return MATLAB-compatible name for equations."""
#         return {
#             CrackLocation.EXTERNAL: 'EXTERNAL',
#             CrackLocation.INTERNAL: 'INTERNAL',
#             CrackLocation.EMBEDDED: 'EMBEDDED',
#             CrackLocation.PLATE: 'PLATE',
#             CrackLocation.EMBEDDED_PLATE: 'EMBEDDEDPLATE'
#         }[self]
    
#     @classmethod
#     def from_string(cls, value: str) -> 'CrackLocation':
#         """Parse from string value (flexible matching)."""
#         value = value.upper().strip()
#         mapping = {
#             'EXT': cls.EXTERNAL, 'EXTERNAL': cls.EXTERNAL,
#             'INT': cls.INTERNAL, 'INTERNAL': cls.INTERNAL,
#             'EMB': cls.EMBEDDED, 'EMBEDDED': cls.EMBEDDED,
#             'PLT': cls.PLATE, 'PLATE': cls.PLATE,
#             'EPL': cls.EMBEDDED_PLATE, 'EMBEDDEDPLATE': cls.EMBEDDED_PLATE,
#             'EMBPLATE': cls.EMBEDDED_PLATE
#         }
#         if value in mapping:
#             return mapping[value]
#         raise ValueError(f"Invalid crack location: {value}")

# # class Zone(Enum):
# #     """
# #     Fatigue zone for histogram selection.
# #     From MATLAB: Zones A-E correspond to histogram columns.
# #     """
# #     A = 'A'
# #     B = 'B'
# #     C = 'C'
# #     D = 'D'
# #     E = 'E'
    
# #     @property
# #     def index(self) -> int:
# #         """0-based index for histogram column selection (1-5 in MATLAB -> 0-4)."""
# #         return ord(self.value) - ord('A')
    
# #     @classmethod
# #     def from_string(cls, value: str) -> 'Zone':
# #         """Parse from string value."""
# #         value = value.upper().strip()
# #         if value in ['A', 'B', 'C', 'D', 'E']:
# #             return cls(value)
# #         # Also accept numeric 1-5
# #         if value in ['1', '2', '3', '4', '5']:
# #             return cls(chr(ord('A') + int(value) - 1))
# #         raise ValueError(f"Invalid zone: {value}. Must be A-E or 1-5.")


# class Zone(Enum):
#     """Fatigue zone for histogram selection."""
#     A = 'A'
#     B = 'B'
#     C = 'C'
#     D = 'D'
#     E = 'E'
    
#     @property
#     def index(self) -> int:
#         """0-based index for histogram column selection."""
#         return ord(self.value) - ord('A')
    
#     @classmethod
#     def from_string(cls, value: str) -> 'Zone':
#         value = value.upper().strip()
#         if value in ['A', 'B', 'C', 'D', 'E']:
#             return cls(value)
#         if value in ['1', '2', '3', '4', '5']:
#             return cls(chr(ord('A') + int(value) - 1))
#         raise ValueError(f"Invalid zone: {value}. Must be A-E or 1-5.")


# # class Environment(Enum):
# #     """Environment for Paris law selection."""
# #     AIR = 'AIR'
# #     MARINE = 'MARINE'
    
# #     @classmethod
# #     def from_string(cls, value: str) -> 'Environment':
# #         value = value.upper().strip()
# #         if value in ['AIR', 'MARINE']:
# #             return cls(value)
# #         raise ValueError(f"Invalid environment: {value}")

# class Environment(Enum):
#     """Environment for Paris law selection."""
#     AIR = 'AIR'
#     MARINE = 'MARINE'
    
#     @property
#     def needs_cathodic_protection(self) -> bool:
#         """True if cathodic protection selection is relevant."""
#         return self == Environment.MARINE
    
#     @classmethod
#     def from_string(cls, value: str) -> 'Environment':
#         value = value.upper().strip()
#         if value in ['AIR', 'MARINE']:
#             return cls(value)
#         raise ValueError(f"Invalid environment: {value}")


# # class CathodicProtection(Enum):
# #     """Cathodic protection level for Paris law selection."""
# #     FREE = 'FREE'             # Free corrosion
# #     MINUS_850 = '-850'        # -850 mV
# #     MINUS_1100 = '-1100'      # -1100 mV
    
# #     @classmethod
# #     def from_string(cls, value: str) -> 'CathodicProtection':
# #         value = str(value).upper().strip()
# #         mapping = {
# #             'FREE': cls.FREE,
# #             '-850': cls.MINUS_850, '850': cls.MINUS_850,
# #             '-1100': cls.MINUS_1100, '1100': cls.MINUS_1100
# #         }
# #         if value in mapping:
# #             return mapping[value]
# #         raise ValueError(f"Invalid cathodic protection: {value}")

# class CathodicProtection(Enum):
#     """Cathodic protection level for Paris law selection."""
#     FREE = 'FREE'             # Free corrosion
#     MINUS_850 = '-850'        # -850 mV
#     MINUS_1100 = '-1100'      # -1100 mV
    
#     @classmethod
#     def from_string(cls, value: str) -> 'CathodicProtection':
#         value = str(value).upper().strip()
#         mapping = {
#             'FREE': cls.FREE,
#             '-850': cls.MINUS_850, '850': cls.MINUS_850,
#             '-1100': cls.MINUS_1100, '1100': cls.MINUS_1100
#         }
#         if value in mapping:
#             return mapping[value]
#         raise ValueError(f"Invalid cathodic protection: {value}")


# class BS7910Version(Enum):
#     """BS7910 standard version for FAD curve."""
#     V2005 = 2005
#     V2015 = 2015
    
#     @property
#     def option(self) -> int:
#         """MATLAB kLimit option number."""
#         return 1 if self == BS7910Version.V2015 else 2


# # class FailureMode(Enum):
# #     """Failure mode from crack growth analysis."""
# #     STABLE = 'STABLE'                     # Crack still stable at max years
# #     FAD_EXCEEDED = 'FAD_EXCEEDED'         # Point outside FAD curve
# #     CRACK_THROUGH = 'CRACK_THROUGH'       # a >= wall thickness
# #     GEOMETRY_LIMIT = 'GEOMETRY_LIMIT'     # BS7910 geometry limits exceeded
# #     MAX_YEARS = 'MAX_YEARS'               # Reached max analysis years
    
# #     @property
# #     def display_name(self) -> str:
# #         return {
# #             FailureMode.STABLE: 'Stable (Max Years)',
# #             FailureMode.FAD_EXCEEDED: 'FAD Exceeded',
# #             FailureMode.CRACK_THROUGH: 'Through-Wall',
# #             FailureMode.GEOMETRY_LIMIT: 'Geometry Limit',
# #             FailureMode.MAX_YEARS: 'Max Years Reached'
# #         }[self]

# class FailureMode(Enum):
#     """Failure mode from crack growth analysis."""
#     STABLE = 'STABLE'
#     FAD_EXCEEDED = 'FAD_EXCEEDED'
#     CRACK_THROUGH = 'CRACK_THROUGH'
#     GEOMETRY_LIMIT = 'GEOMETRY_LIMIT'
#     MAX_YEARS = 'MAX_YEARS'
    
#     @property
#     def display_name(self) -> str:
#         return {
#             FailureMode.STABLE: 'Stable (Max Years)',
#             FailureMode.FAD_EXCEEDED: 'FAD Exceeded',
#             FailureMode.CRACK_THROUGH: 'Through-Wall',
#             FailureMode.GEOMETRY_LIMIT: 'Geometry Limit',
#             FailureMode.MAX_YEARS: 'Max Years Reached'
#         }[self]


# class JointStatus(Enum):
#     """Joint analysis status in batch mode."""
#     PENDING = 'pending'
#     PROCESSING = 'processing'
#     COMPLETE = 'complete'
#     ERROR = 'error'


# # ===========================================================================
# # INPUT DATACLASSES
# # ===========================================================================

# # @dataclass
# # class PipeGeometry:
# #     """
# #     Pipe geometry parameters.
# #     From MATLAB UnstableFractureInputData.m: wt, ro, ri.
# #     """
# #     outer_diameter_mm: float
# #     wall_thickness_mm: float
    
# #     @property
# #     def outer_radius_mm(self) -> float:
# #         """ro in MATLAB."""
# #         return self.outer_diameter_mm / 2
    
# #     @property
# #     def inner_radius_mm(self) -> float:
# #         """ri in MATLAB: ri = ro - wt."""
# #         return self.outer_radius_mm - self.wall_thickness_mm
    
# #     @property
# #     def inner_diameter_mm(self) -> float:
# #         return self.inner_radius_mm * 2
    
# #     @property
# #     def width_mm(self) -> float:
# #         """
# #         Circumference at mean radius (W for BS7910 plate equations).
# #         Used for 2c limits checking.
# #         """
# #         mean_radius = (self.outer_radius_mm + self.inner_radius_mm) / 2
# #         return 2 * np.pi * mean_radius
    
# #     def validate(self) -> List[str]:
# #         """Return list of validation errors."""
# #         errors = []
# #         if self.outer_diameter_mm <= 0:
# #             errors.append("Outer diameter must be positive")
# #         if self.wall_thickness_mm <= 0:
# #             errors.append("Wall thickness must be positive")
# #         if self.wall_thickness_mm >= self.outer_diameter_mm / 2:
# #             errors.append("Wall thickness must be less than radius")
# #         return errors
    
# #     def to_dict(self) -> dict:
# #         return {
# #             'outer_diameter_mm': self.outer_diameter_mm,
# #             'wall_thickness_mm': self.wall_thickness_mm,
# #             'outer_radius_mm': self.outer_radius_mm,
# #             'inner_radius_mm': self.inner_radius_mm,
# #             'inner_diameter_mm': self.inner_diameter_mm
# #         }
    
# #     @classmethod
# #     def from_dict(cls, data: dict) -> 'PipeGeometry':
# #         return cls(
# #             outer_diameter_mm=data['outer_diameter_mm'],
# #             wall_thickness_mm=data['wall_thickness_mm']
# #         )
    
# #     @classmethod
# #     def from_inches(cls, od_in: float, wt_in: float) -> 'PipeGeometry':
# #         """Create from inch dimensions."""
# #         return cls(
# #             outer_diameter_mm=od_in * 25.4,
# #             wall_thickness_mm=wt_in * 25.4
# #         )


# # @dataclass
# # class MaterialProperties:
# #     """
# #     Material properties for fracture analysis.
# #     From MATLAB: Yield, Ultimate, Emod, dmat, poisson.
# #     Separate instances for pipe-pipe and pipe-flange welds.
# #     """
# #     yield_strength_mpa: float
# #     ultimate_strength_mpa: float
# #     elastic_modulus_mpa: float = 207000.0
# #     poisson_ratio: float = 0.3
# #     ctod_mm: float = 0.254  # dmat in MATLAB
    
# #     @property
# #     def kmat_mpa_sqrt_m(self) -> float:
# #         """
# #         Calculate Kmat from CTOD using BS7910 equation.
# #         From MATLAB calcKmatCTOD: Kmat = sqrt(m * σy * E * δmat / (1 - ν²))
# #         m = 1.5 for plane stress (surface flaws)
# #         """
# #         m = 1.5
# #         numerator = m * self.yield_strength_mpa * self.elastic_modulus_mpa * self.ctod_mm
# #         denominator = 1 - self.poisson_ratio ** 2
# #         return np.sqrt(numerator / denominator)
    
# #     @property
# #     def lr_max(self) -> float:
# #         """
# #         Maximum Lr for plastic collapse cutoff.
# #         From MATLAB kLimit: Lrmax = (Y + U) / (2 * Y)
# #         """
# #         return (self.yield_strength_mpa + self.ultimate_strength_mpa) / (2 * self.yield_strength_mpa)
    
# #     @property
# #     def mu(self) -> float:
# #         """Material parameter for FAD. From MATLAB: mu = min(0.6, 0.001*E/Y)"""
# #         return min(0.6, 0.001 * self.elastic_modulus_mpa / self.yield_strength_mpa)
    
# #     @property
# #     def N(self) -> float:
# #         """Strain hardening exponent. From MATLAB: N = 0.3*(1 - Y/U)"""
# #         return 0.3 * (1 - self.yield_strength_mpa / self.ultimate_strength_mpa)
    
# #     def validate(self) -> List[str]:
# #         """Return list of validation errors."""
# #         errors = []
# #         if self.yield_strength_mpa <= 0:
# #             errors.append("Yield strength must be positive")
# #         if self.ultimate_strength_mpa <= 0:
# #             errors.append("Ultimate strength must be positive")
# #         if self.ultimate_strength_mpa < self.yield_strength_mpa:
# #             errors.append("Ultimate strength must be >= yield strength")
# #         if self.elastic_modulus_mpa <= 0:
# #             errors.append("Elastic modulus must be positive")
# #         if not 0 < self.poisson_ratio < 0.5:
# #             errors.append("Poisson ratio must be between 0 and 0.5")
# #         if self.ctod_mm <= 0:
# #             errors.append("CTOD must be positive")
# #         return errors
    
# #     def to_dict(self) -> dict:
# #         return {
# #             'yield_strength_mpa': self.yield_strength_mpa,
# #             'ultimate_strength_mpa': self.ultimate_strength_mpa,
# #             'elastic_modulus_mpa': self.elastic_modulus_mpa,
# #             'poisson_ratio': self.poisson_ratio,
# #             'ctod_mm': self.ctod_mm,
# #             'kmat_mpa_sqrt_m': self.kmat_mpa_sqrt_m,
# #             'lr_max': self.lr_max
# #         }
    
# #     @classmethod
# #     def from_dict(cls, data: dict) -> 'MaterialProperties':
# #         return cls(
# #             yield_strength_mpa=data['yield_strength_mpa'],
# #             ultimate_strength_mpa=data['ultimate_strength_mpa'],
# #             elastic_modulus_mpa=data.get('elastic_modulus_mpa', 207000.0),
# #             poisson_ratio=data.get('poisson_ratio', 0.3),
# #             ctod_mm=data.get('ctod_mm', 0.254)
# #         )


# # @dataclass
# # class SCFValues:
# #     """
# #     Stress Concentration Factors.
# #     From MATLAB: SCF_ktm, SCF_ktb, SCF_SR.
# #     """
# #     ktm: float = 1.1          # Membrane stress intensity SCF
# #     ktb: float = 1.0          # Bending stress intensity SCF
# #     ksr: float = 1.1          # Reference stress SCF
    
# #     def to_dict(self) -> dict:
# #         return {'ktm': self.ktm, 'ktb': self.ktb, 'ksr': self.ksr}
    
# #     @classmethod
# #     def from_dict(cls, data: dict) -> 'SCFValues':
# #         return cls(
# #             ktm=data.get('ktm', 1.1),
# #             ktb=data.get('ktb', 1.0),
# #             ksr=data.get('ksr', 1.1)
# #         )
    
# #     def to_array(self) -> List[float]:
# #         """Return as [ksr, ktm, ktb] array for MATLAB compatibility."""
# #         return [self.ksr, self.ktm, self.ktb]


# # @dataclass 
# # class WeldGeometry:
# #     """
# #     Weld geometry parameters.
# #     From MATLAB: wLext, wHiLow, wttol.
# #     """
# #     attachment_length_mm: float = 10.0   # L_ext in BS7910
# #     hi_low_mm: float = 1.0               # Misalignment at ID (e in equations)
# #     wt_tolerance_percent: float = 0.0    # Wall thickness tolerance
    
# #     def to_dict(self) -> dict:
# #         return {
# #             'attachment_length_mm': self.attachment_length_mm,
# #             'hi_low_mm': self.hi_low_mm,
# #             'wt_tolerance_percent': self.wt_tolerance_percent
# #         }
    
# #     @classmethod
# #     def from_dict(cls, data: dict) -> 'WeldGeometry':
# #         return cls(
# #             attachment_length_mm=data.get('attachment_length_mm', 10.0),
# #             hi_low_mm=data.get('hi_low_mm', 1.0),
# #             wt_tolerance_percent=data.get('wt_tolerance_percent', 0.0)
# #         )


# # @dataclass
# # class ParisLawParams:
# #     """
# #     Paris law parameters for crack growth.
# #     From MATLAB getCrackGrowthParam: da/dN = C * ΔK^m
# #     Two-stage law for marine/-850 condition.
# #     """
# #     C: float                          # Coefficient (stage 1)
# #     m: float                          # Exponent (stage 1)
# #     C2: Optional[float] = None        # Stage 2 coefficient
# #     m2: Optional[float] = None        # Stage 2 exponent
# #     delta_K_th: float = 0.0           # Threshold ΔK (no growth below)
# #     delta_K_transition: Optional[float] = None  # Transition between stages
    
# #     # Source information
# #     environment: Optional[str] = None
# #     in_weld: Optional[bool] = None
# #     cathodic: Optional[str] = None
    
# #     @classmethod
# #     def from_environment(cls, 
# #                          environment: Environment,
# #                          in_weld: bool,
# #                          cathodic: CathodicProtection) -> 'ParisLawParams':
# #         """
# #         Get Paris law parameters from BS7910 Table 11.
# #         Based on MATLAB getCrackGrowthParam() function.
        
# #         Units: da/dN in mm/cycle, ΔK in MPa√mm
# #         """
# #         env_str = environment.value
# #         cath_str = cathodic.value
# #         weld_str = 'YES' if in_weld else 'NO'
        
# #         # AIR environment
# #         if environment == Environment.AIR:
# #             return cls(
# #                 C=5.21e-13, m=2.88, 
# #                 delta_K_th=63.0,  # MPa√mm threshold
# #                 environment=env_str, in_weld=in_weld, cathodic=cath_str
# #             )
        
# #         # MARINE environment
# #         if cathodic == CathodicProtection.FREE:
# #             # Free corrosion - no threshold
# #             if in_weld:
# #                 return cls(C=2.3e-12, m=3.0, delta_K_th=0.0,
# #                           environment=env_str, in_weld=in_weld, cathodic=cath_str)
# #             else:
# #                 return cls(C=7.27e-12, m=3.0, delta_K_th=0.0,
# #                           environment=env_str, in_weld=in_weld, cathodic=cath_str)
        
# #         elif cathodic == CathodicProtection.MINUS_850:
# #             # Two-stage Paris law
# #             if in_weld:
# #                 return cls(
# #                     C=4.37e-14, m=3.27,
# #                     C2=1.29e-17, m2=5.1,
# #                     delta_K_th=0.0,
# #                     delta_K_transition=504.0,  # MPa√mm
# #                     environment=env_str, in_weld=in_weld, cathodic=cath_str
# #                 )
# #             else:
# #                 return cls(
# #                     C=1.38e-13, m=3.27,
# #                     C2=4.08e-17, m2=5.1,
# #                     delta_K_th=0.0,
# #                     delta_K_transition=504.0,
# #                     environment=env_str, in_weld=in_weld, cathodic=cath_str
# #                 )
        
# #         else:  # -1100 mV
# #             if in_weld:
# #                 return cls(C=1.0e-11, m=3.5, delta_K_th=0.0,
# #                           environment=env_str, in_weld=in_weld, cathodic=cath_str)
# #             else:
# #                 return cls(C=3.16e-11, m=3.5, delta_K_th=0.0,
# #                           environment=env_str, in_weld=in_weld, cathodic=cath_str)
    
# #     def growth_rate(self, delta_K: float) -> float:
# #         """
# #         Calculate da/dN for given ΔK.
        
# #         Args:
# #             delta_K: Stress intensity factor range in MPa√mm
            
# #         Returns:
# #             Crack growth rate in mm/cycle
# #         """
# #         if delta_K <= self.delta_K_th:
# #             return 0.0
        
# #         # Two-stage law
# #         if self.delta_K_transition is not None and delta_K > self.delta_K_transition:
# #             return self.C2 * (delta_K ** self.m2)
        
# #         return self.C * (delta_K ** self.m)
    
# #     @property
# #     def is_two_stage(self) -> bool:
# #         """Check if this is a two-stage Paris law."""
# #         return self.C2 is not None and self.m2 is not None
    
# #     def to_dict(self) -> dict:
# #         return {
# #             'C': self.C, 'm': self.m,
# #             'C2': self.C2, 'm2': self.m2,
# #             'delta_K_th': self.delta_K_th,
# #             'delta_K_transition': self.delta_K_transition,
# #             'environment': self.environment,
# #             'in_weld': self.in_weld,
# #             'cathodic': self.cathodic
# #         }
    
# #     @classmethod
# #     def from_dict(cls, data: dict) -> 'ParisLawParams':
# #         return cls(
# #             C=data['C'], m=data['m'],
# #             C2=data.get('C2'), m2=data.get('m2'),
# #             delta_K_th=data.get('delta_K_th', 0.0),
# #             delta_K_transition=data.get('delta_K_transition'),
# #             environment=data.get('environment'),
# #             in_weld=data.get('in_weld'),
# #             cathodic=data.get('cathodic')
# #         )


# # @dataclass
# # class InitialCrack:
# #     """
# #     Initial crack dimensions.
# #     From MATLAB jointData: a (depth), 2c (length), p (embedment).
# #     """
# #     depth_mm: float           # a₀ - crack depth
# #     half_length_mm: float     # c₀ - half of surface length (2c₀/2)
# #     embedment_mm: float = 0.0  # p - for embedded flaws, distance from inside surface
    
# #     @property
# #     def length_mm(self) -> float:
# #         """Full surface length 2c."""
# #         return 2 * self.half_length_mm
    
# #     @property
# #     def aspect_ratio(self) -> float:
# #         """a/c ratio."""
# #         return self.depth_mm / self.half_length_mm if self.half_length_mm > 0 else 0
    
# #     @property
# #     def a_over_2c(self) -> float:
# #         """a/2c ratio."""
# #         return self.depth_mm / self.length_mm if self.length_mm > 0 else 0
    
# #     def validate(self) -> List[str]:
# #         """Return list of validation errors."""
# #         errors = []
# #         if self.depth_mm <= 0:
# #             errors.append("Crack depth must be positive")
# #         if self.half_length_mm <= 0:
# #             errors.append("Crack half-length must be positive")
# #         if self.embedment_mm < 0:
# #             errors.append("Embedment depth cannot be negative")
# #         return errors
    
# #     def to_dict(self) -> dict:
# #         return {
# #             'depth_mm': self.depth_mm,
# #             'half_length_mm': self.half_length_mm,
# #             'length_mm': self.length_mm,
# #             'embedment_mm': self.embedment_mm
# #         }
    
# #     @classmethod
# #     def from_dict(cls, data: dict) -> 'InitialCrack':
# #         # Handle both half_length and full length inputs
# #         if 'half_length_mm' in data:
# #             half_length = data['half_length_mm']
# #         elif 'length_mm' in data:
# #             half_length = data['length_mm'] / 2
# #         elif '2c_mm' in data:
# #             half_length = data['2c_mm'] / 2
# #         else:
# #             half_length = 0
        
# #         return cls(
# #             depth_mm=data['depth_mm'],
# #             half_length_mm=half_length,
# #             embedment_mm=data.get('embedment_mm', 0.0)
# #         )


# @dataclass
# class PipeGeometry:
#     """Pipe geometry parameters."""
#     outer_diameter_mm: float
#     wall_thickness_mm: float
    
#     @property
#     def outer_radius_mm(self) -> float:
#         return self.outer_diameter_mm / 2
    
#     @property
#     def inner_radius_mm(self) -> float:
#         return self.outer_radius_mm - self.wall_thickness_mm
    
#     @property
#     def inner_diameter_mm(self) -> float:
#         return self.inner_radius_mm * 2
    
#     @property
#     def width_mm(self) -> float:
#         """Mid-wall circumference W for BS7910 equations."""
#         mean_radius = (self.outer_radius_mm + self.inner_radius_mm) / 2
#         return 2 * np.pi * mean_radius
    
#     @property
#     def B(self) -> float:
#         """Wall thickness (MATLAB notation)."""
#         return self.wall_thickness_mm
    
#     def validate(self) -> List[str]:
#         errors = []
#         if self.outer_diameter_mm <= 0:
#             errors.append("Outer diameter must be positive")
#         if self.wall_thickness_mm <= 0:
#             errors.append("Wall thickness must be positive")
#         if self.wall_thickness_mm >= self.outer_diameter_mm / 2:
#             errors.append("Wall thickness must be less than radius")
#         return errors
    
#     def to_dict(self) -> dict:
#         return {
#             'outer_diameter_mm': self.outer_diameter_mm,
#             'wall_thickness_mm': self.wall_thickness_mm,
#         }
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'PipeGeometry':
#         return cls(
#             outer_diameter_mm=data['outer_diameter_mm'],
#             wall_thickness_mm=data['wall_thickness_mm']
#         )
    
#     @classmethod
#     def from_inches(cls, od_in: float, wt_in: float) -> 'PipeGeometry':
#         return cls(
#             outer_diameter_mm=od_in * 25.4,
#             wall_thickness_mm=wt_in * 25.4
#         )


# @dataclass
# class MaterialProperties:
#     """
#     Material properties for fracture analysis.
    
#     CRITICAL FIX: Kmat calculation now uses BS7910:2015 Eq.16
#     with constraint factor m = 1.517 × (σy/σu)^(-0.3188)
#     """
#     yield_strength_mpa: float
#     ultimate_strength_mpa: float
#     elastic_modulus_mpa: float = 207000.0
#     poisson_ratio: float = 0.3
#     ctod_mm: float = 0.254
    
#     @property
#     def constraint_factor_m(self) -> float:
#         """
#         BS7910:2015 constraint factor m from Eq.16.
#         Valid for 0.3 < σy/σu < 0.98
#         """
#         if self.ultimate_strength_mpa == 0:
#             return 1.5
        
#         ratio = self.yield_strength_mpa / self.ultimate_strength_mpa
        
#         # BS7910:2015 validity range
#         if 0.3 < ratio < 0.98:
#             return 1.517 * (ratio ** -0.3188)
#         else:
#             # Fallback for out-of-range
#             return 1.5
    
#     @property
#     def kmat_mpa_sqrt_mm(self) -> float:
#         """
#         Kmat in MPa√mm (for direct use in K calculations).
        
#         BS7910:2015 Section 7.1.4.6, Equation 16:
#         Kmat = √(m × σy × δmat × E / (1 - ν²))
        
#         Where δmat is in mm, result is MPa√mm.
#         """
#         m = self.constraint_factor_m
#         numerator = m * self.yield_strength_mpa * self.ctod_mm * self.elastic_modulus_mpa
#         denominator = 1 - self.poisson_ratio ** 2
        
#         if denominator <= 0:
#             return 0.0
        
#         return math.sqrt(numerator / denominator)
    
#     @property
#     def kmat_mpa_sqrt_m(self) -> float:
#         """Kmat in MPa√m (for display and comparison)."""
#         return self.kmat_mpa_sqrt_mm / math.sqrt(1000)
    
#     @property
#     def lr_max(self) -> float:
#         """Maximum Lr for plastic collapse cutoff."""
#         if self.yield_strength_mpa == 0:
#             return 1.0
#         return (self.yield_strength_mpa + self.ultimate_strength_mpa) / (2 * self.yield_strength_mpa)
    
#     @property
#     def mu(self) -> float:
#         """Material parameter for FAD curve."""
#         if self.yield_strength_mpa == 0:
#             return 0.6
#         return min(0.6, 0.001 * self.elastic_modulus_mpa / self.yield_strength_mpa)
    
#     @property
#     def N_hardening(self) -> float:
#         """Strain hardening exponent N for FAD."""
#         if self.ultimate_strength_mpa == 0:
#             return 0.0
#         return 0.3 * (1 - self.yield_strength_mpa / self.ultimate_strength_mpa)
    
#     def validate(self) -> List[str]:
#         errors = []
#         if self.yield_strength_mpa <= 0:
#             errors.append("Yield strength must be positive")
#         if self.ultimate_strength_mpa <= 0:
#             errors.append("Ultimate strength must be positive")
#         if self.ultimate_strength_mpa < self.yield_strength_mpa:
#             errors.append("Ultimate strength must be >= yield strength")
#         if self.elastic_modulus_mpa <= 0:
#             errors.append("Elastic modulus must be positive")
#         if not 0 < self.poisson_ratio < 0.5:
#             errors.append("Poisson ratio must be between 0 and 0.5")
#         if self.ctod_mm <= 0:
#             errors.append("CTOD must be positive")
#         return errors
    
#     def to_dict(self) -> dict:
#         return {
#             'yield_strength_mpa': self.yield_strength_mpa,
#             'ultimate_strength_mpa': self.ultimate_strength_mpa,
#             'elastic_modulus_mpa': self.elastic_modulus_mpa,
#             'poisson_ratio': self.poisson_ratio,
#             'ctod_mm': self.ctod_mm,
#         }
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'MaterialProperties':
#         return cls(
#             yield_strength_mpa=data['yield_strength_mpa'],
#             ultimate_strength_mpa=data['ultimate_strength_mpa'],
#             elastic_modulus_mpa=data.get('elastic_modulus_mpa', 207000.0),
#             poisson_ratio=data.get('poisson_ratio', 0.3),
#             ctod_mm=data.get('ctod_mm', 0.254)
#         )


# @dataclass
# class SCFValues:
#     """Stress Concentration Factors."""
#     ktm: float = 1.1          # Membrane stress intensity SCF
#     ktb: float = 1.0          # Bending stress intensity SCF
#     ksr: float = 1.1          # Reference stress SCF
    
#     def to_dict(self) -> dict:
#         return {'ktm': self.ktm, 'ktb': self.ktb, 'ksr': self.ksr}
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'SCFValues':
#         return cls(
#             ktm=data.get('ktm', 1.1),
#             ktb=data.get('ktb', 1.0),
#             ksr=data.get('ksr', 1.1)
#         )


# @dataclass 
# class WeldGeometry:
#     """Weld geometry parameters."""
#     attachment_length_mm: float = 10.0
#     hi_low_mm: float = 1.0
#     wt_tolerance_percent: float = 0.0
    
#     def to_dict(self) -> dict:
#         return {
#             'attachment_length_mm': self.attachment_length_mm,
#             'hi_low_mm': self.hi_low_mm,
#             'wt_tolerance_percent': self.wt_tolerance_percent
#         }
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'WeldGeometry':
#         return cls(
#             attachment_length_mm=data.get('attachment_length_mm', 10.0),
#             hi_low_mm=data.get('hi_low_mm', 1.0),
#             wt_tolerance_percent=data.get('wt_tolerance_percent', 0.0)
#         )


# @dataclass
# class ParisLawParams:
#     """
#     Two-stage Paris law parameters.
    
#     From MATLAB getCrackGrowthParam.m
    
#     Stage 1: da/dN = C1 × ΔK^m1  for ΔK_th ≤ ΔK ≤ ΔK_transition
#     Stage 2: da/dN = C2 × ΔK^m2  for ΔK > ΔK_transition
    
#     UNITS (matching MATLAB):
#     - ΔK in MPa√m
#     - da/dN in m/cycle
#     - C in m/(cycle × (MPa√m)^m)
#     """
#     # Stage 1
#     C1: float
#     m1: float
    
#     # Stage 2 (optional)
#     C2: Optional[float] = None
#     m2: Optional[float] = None
    
#     # Thresholds in MPa√m
#     delta_K_th: float = 0.0
#     delta_K_transition: Optional[float] = None
    
#     # Source info
#     environment: Optional[str] = None
#     in_weld: Optional[bool] = None
#     cathodic: Optional[str] = None
    
#     @property
#     def is_two_stage(self) -> bool:
#         return self.C2 is not None and self.m2 is not None and self.delta_K_transition is not None
    
#     # Backward compat
#     @property
#     def C(self) -> float:
#         return self.C1
    
#     @property
#     def m(self) -> float:
#         return self.m1
    
#     def growth_rate_m_per_cycle(self, delta_K_mpa_sqrt_m: float) -> float:
#         """
#         Calculate da/dN in m/cycle.
        
#         Args:
#             delta_K_mpa_sqrt_m: ΔK in MPa√m
#         """
#         if delta_K_mpa_sqrt_m <= self.delta_K_th:
#             return 0.0
        
#         if self.is_two_stage and delta_K_mpa_sqrt_m > self.delta_K_transition:
#             return self.C2 * (delta_K_mpa_sqrt_m ** self.m2)
        
#         return self.C1 * (delta_K_mpa_sqrt_m ** self.m1)
    
#     def growth_rate_mm_per_cycle(self, delta_K_mpa_sqrt_m: float) -> float:
#         """Calculate da/dN in mm/cycle."""
#         return self.growth_rate_m_per_cycle(delta_K_mpa_sqrt_m) * 1000
    
#     @classmethod
#     def from_environment(cls, 
#                          environment: Environment,
#                          in_weld: bool,
#                          cathodic: CathodicProtection) -> 'ParisLawParams':
#         """
#         Get Paris law parameters from MATLAB getCrackGrowthParam.m.
        
#         UNITS: ΔK in MPa√m, da/dN in m/cycle
#         """
#         env = environment.value
#         cath = cathodic.value
#         weld = 'YES' if in_weld else 'NO'
        
#         # Default: MARINE + YES + -850
#         params = cls(
#             C1=2.1e-17, m1=5.10,
#             C2=1.29e-11, m2=2.88,
#             delta_K_th=63.0,
#             delta_K_transition=405.0,
#             environment=env, in_weld=in_weld, cathodic=cath
#         )
        
#         if environment == Environment.AIR:
#             if in_weld:
#                 params = cls(
#                     C1=2.1e-17, m1=5.10,
#                     C2=1.29e-12, m2=2.88,
#                     delta_K_th=63.0,
#                     delta_K_transition=144.0,
#                     environment=env, in_weld=in_weld, cathodic=cath
#                 )
#             else:
#                 params = cls(
#                     C1=4.8e-18, m1=5.10,
#                     C2=5.86e-13, m2=2.88,
#                     delta_K_th=170.0,
#                     delta_K_transition=196.0,
#                     environment=env, in_weld=in_weld, cathodic=cath
#                 )
        
#         elif environment == Environment.MARINE:
#             if in_weld:
#                 if cathodic == CathodicProtection.FREE:
#                     params = cls(
#                         C1=1.72e-13, m1=3.42,
#                         C2=7.48e-7, m2=1.11,
#                         delta_K_th=0.0,
#                         delta_K_transition=748.0,
#                         environment=env, in_weld=in_weld, cathodic=cath
#                     )
#                 elif cathodic == CathodicProtection.MINUS_850:
#                     params = cls(
#                         C1=2.1e-17, m1=5.10,
#                         C2=1.29e-11, m2=2.88,
#                         delta_K_th=63.0,
#                         delta_K_transition=405.0,
#                         environment=env, in_weld=in_weld, cathodic=cath
#                     )
#                 elif cathodic == CathodicProtection.MINUS_1100:
#                     params = cls(
#                         C1=2.1e-17, m1=5.10,
#                         C2=1.02e-7, m2=1.40,
#                         delta_K_th=63.0,
#                         delta_K_transition=415.0,
#                         environment=env, in_weld=in_weld, cathodic=cath
#                     )
#             else:  # NOT in weld
#                 if cathodic == CathodicProtection.FREE:
#                     params = cls(
#                         C1=8.55e-14, m1=3.42,
#                         C2=1.93e-7, m2=1.30,
#                         delta_K_th=0.0,
#                         delta_K_transition=993.0,
#                         environment=env, in_weld=in_weld, cathodic=cath
#                     )
#                 elif cathodic == CathodicProtection.MINUS_850:
#                     params = cls(
#                         C1=4.37e-26, m1=8.16,
#                         C2=1.32e-11, m2=2.67,
#                         delta_K_th=170.0,
#                         delta_K_transition=434.0,
#                         environment=env, in_weld=in_weld, cathodic=cath
#                     )
#                 elif cathodic == CathodicProtection.MINUS_1100:
#                     params = cls(
#                         C1=4.37e-26, m1=8.16,
#                         C2=9.24e-8, m2=1.40,
#                         delta_K_th=170.0,
#                         delta_K_transition=514.0,
#                         environment=env, in_weld=in_weld, cathodic=cath
#                     )
        
#         return params
    
#     def to_dict(self) -> dict:
#         return {
#             'C1': self.C1, 'm1': self.m1,
#             'C2': self.C2, 'm2': self.m2,
#             'delta_K_th': self.delta_K_th,
#             'delta_K_transition': self.delta_K_transition,
#             'environment': self.environment,
#             'in_weld': self.in_weld,
#             'cathodic': self.cathodic
#         }
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'ParisLawParams':
#         # Handle old format with C/m
#         c1 = data.get('C1', data.get('C'))
#         m1 = data.get('m1', data.get('m'))
#         return cls(
#             C1=c1, m1=m1,
#             C2=data.get('C2'), m2=data.get('m2'),
#             delta_K_th=data.get('delta_K_th', 0.0),
#             delta_K_transition=data.get('delta_K_transition'),
#             environment=data.get('environment'),
#             in_weld=data.get('in_weld'),
#             cathodic=data.get('cathodic')
#         )


# @dataclass
# class InitialCrack:
#     """Initial crack dimensions."""
#     depth_mm: float
#     half_length_mm: float
#     embedment_mm: float = 0.0
    
#     @property
#     def length_mm(self) -> float:
#         """Full surface length 2c."""
#         return 2 * self.half_length_mm
    
#     @property
#     def aspect_ratio(self) -> float:
#         """a/c ratio."""
#         return self.depth_mm / self.half_length_mm if self.half_length_mm > 0 else 0
    
#     @property
#     def a_over_2c(self) -> float:
#         """a/2c ratio."""
#         return self.depth_mm / self.length_mm if self.length_mm > 0 else 0
    
#     def validate(self) -> List[str]:
#         errors = []
#         if self.depth_mm <= 0:
#             errors.append("Crack depth must be positive")
#         if self.half_length_mm <= 0:
#             errors.append("Crack half-length must be positive")
#         if self.embedment_mm < 0:
#             errors.append("Embedment depth cannot be negative")
#         return errors
    
#     def to_dict(self) -> dict:
#         return {
#             'depth_mm': self.depth_mm,
#             'half_length_mm': self.half_length_mm,
#             'embedment_mm': self.embedment_mm
#         }
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'InitialCrack':
#         if 'half_length_mm' in data:
#             half_length = data['half_length_mm']
#         elif 'length_mm' in data:
#             half_length = data['length_mm'] / 2
#         elif '2c_mm' in data:
#             half_length = data['2c_mm'] / 2
#         else:
#             half_length = 0
        
#         return cls(
#             depth_mm=data['depth_mm'],
#             half_length_mm=half_length,
#             embedment_mm=data.get('embedment_mm', 0.0)
#         )
    

# # @dataclass
# # class LoadingCondition:
# #     """
# #     Primary loading stresses.
# #     From MATLAB: Pm, Pb (from histogram), Pm0, Pb0 (reference).
# #     """
# #     membrane_stress_mpa: float = 0.0   # Pm - primary membrane (from histogram)
# #     bending_stress_mpa: float = 0.0    # Pb - primary bending (usually 0 from histogram)
    
# #     # Reference loads for limit state (as ratio of yield)
# #     ref_membrane_ratio: float = 0.8    # Pm0/σy ratio (from refPm in MATLAB)
# #     ref_bending_ratio: float = 0.0     # Pb0/σy ratio (from refPb in MATLAB)
    
# #     def get_ref_membrane(self, yield_strength: float) -> float:
# #         """Get Pm0 = ratio * σy."""
# #         return self.ref_membrane_ratio * yield_strength
    
# #     def get_ref_bending(self, yield_strength: float) -> float:
# #         """Get Pb0 = ratio * σy."""
# #         return self.ref_bending_ratio * yield_strength
    
# #     def to_dict(self) -> dict:
# #         return {
# #             'membrane_stress_mpa': self.membrane_stress_mpa,
# #             'bending_stress_mpa': self.bending_stress_mpa,
# #             'ref_membrane_ratio': self.ref_membrane_ratio,
# #             'ref_bending_ratio': self.ref_bending_ratio
# #         }
    
# #     @classmethod
# #     def from_dict(cls, data: dict) -> 'LoadingCondition':
# #         return cls(
# #             membrane_stress_mpa=data.get('membrane_stress_mpa', 0.0),
# #             bending_stress_mpa=data.get('bending_stress_mpa', 0.0),
# #             ref_membrane_ratio=data.get('ref_membrane_ratio', 0.8),
# #             ref_bending_ratio=data.get('ref_bending_ratio', 0.0)
# #         )


# @dataclass
# class LoadingCondition:
#     """
#     Primary loading stresses.
    
#     CRITICAL FIX: Separate refPm values for pipe-pipe vs pipe-flange
#     From MATLAB: refPm = [0.80, 0.67] indexed by weld type
#     """
#     membrane_stress_mpa: float = 0.0
#     bending_stress_mpa: float = 0.0
    
#     # SEPARATE reference ratios per weld type
#     ref_membrane_ratio_pp: float = 0.80   # Pipe-Pipe (weld B)
#     ref_membrane_ratio_pf: float = 0.67   # Pipe-Flange (weld A, C)
#     ref_bending_ratio: float = 0.0        # Same for both
    
#     def get_ref_membrane_ratio(self, weld_type: WeldType) -> float:
#         """Get refPm ratio for weld type."""
#         if weld_type.uses_pipe_pipe_properties:
#             return self.ref_membrane_ratio_pp
#         return self.ref_membrane_ratio_pf
    
#     def get_Pm0(self, weld_type: WeldType, yield_strength: float) -> float:
#         """Get Pm0 = ratio × σy for weld type."""
#         return self.get_ref_membrane_ratio(weld_type) * yield_strength
    
#     def get_Pb0(self, weld_type: WeldType, yield_strength: float) -> float:
#         """Get Pb0 = ratio × σy."""
#         return self.ref_bending_ratio * yield_strength
    
#     def to_dict(self) -> dict:
#         return {
#             'membrane_stress_mpa': self.membrane_stress_mpa,
#             'bending_stress_mpa': self.bending_stress_mpa,
#             'ref_membrane_ratio_pp': self.ref_membrane_ratio_pp,
#             'ref_membrane_ratio_pf': self.ref_membrane_ratio_pf,
#             'ref_bending_ratio': self.ref_bending_ratio
#         }
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'LoadingCondition':
#         # Handle old format with single ref_membrane_ratio
#         if 'ref_membrane_ratio' in data and 'ref_membrane_ratio_pp' not in data:
#             old_ratio = data.get('ref_membrane_ratio', 0.8)
#             return cls(
#                 membrane_stress_mpa=data.get('membrane_stress_mpa', 0.0),
#                 bending_stress_mpa=data.get('bending_stress_mpa', 0.0),
#                 ref_membrane_ratio_pp=old_ratio,
#                 ref_membrane_ratio_pf=0.67,  # Use correct default
#                 ref_bending_ratio=data.get('ref_bending_ratio', 0.0)
#             )
        
#         return cls(
#             membrane_stress_mpa=data.get('membrane_stress_mpa', 0.0),
#             bending_stress_mpa=data.get('bending_stress_mpa', 0.0),
#             ref_membrane_ratio_pp=data.get('ref_membrane_ratio_pp', 0.80),
#             ref_membrane_ratio_pf=data.get('ref_membrane_ratio_pf', 0.67),
#             ref_bending_ratio=data.get('ref_bending_ratio', 0.0)
#         )
    

# @dataclass
# class FatigueHistogram:
#     """
#     Combined VIV + Wave Motion fatigue histogram.
#     From MATLAB loadHistograms: combines VIV and WM CSVs.
#     """
#     stress_ranges_mpa: np.ndarray     # Stress amplitudes (will be multiplied by 2 for Pm)
#     cycle_counts: np.ndarray          # Number of cycles per bin
#     water_depth_ft: float
#     zone: Zone
    
#     @property
#     def total_cycles(self) -> float:
#         """Total cycles per year (Ntot in MATLAB)."""
#         return float(np.sum(self.cycle_counts))
    
#     @property
#     def num_bins(self) -> int:
#         """Number of histogram bins."""
#         return len(self.stress_ranges_mpa)
    
#     def to_load_array(self) -> np.ndarray:
#         """
#         Convert to [Pm, Pb, N] format for crack growth calculation.
#         From MATLAB loadHisto: Pm = 2 × stress amplitude (range), Pb = 0.
        
#         Returns:
#             Array of shape (num_bins, 3) with [Pm, Pb, N] per row
#         """
#         n = self.num_bins
#         load_array = np.zeros((n, 3))
#         load_array[:, 0] = 2 * self.stress_ranges_mpa  # Pm = 2× amplitude (full range)
#         load_array[:, 1] = 0.0                          # Pb = 0 (no bending from histogram)
#         load_array[:, 2] = self.cycle_counts            # N = cycles
#         return load_array
    
#     def to_dict(self) -> dict:
#         return {
#             'stress_ranges_mpa': self.stress_ranges_mpa.tolist(),
#             'cycle_counts': self.cycle_counts.tolist(),
#             'water_depth_ft': self.water_depth_ft,
#             'zone': self.zone.value,
#             'total_cycles': self.total_cycles,
#             'num_bins': self.num_bins
#         }
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'FatigueHistogram':
#         return cls(
#             stress_ranges_mpa=np.array(data['stress_ranges_mpa']),
#             cycle_counts=np.array(data['cycle_counts']),
#             water_depth_ft=data['water_depth_ft'],
#             zone=Zone(data['zone'])
#         )


# @dataclass
# class AnalysisControl:
#     """
#     Analysis control parameters.
#     From MATLAB: Nblock, Nincrement, max iterations.
#     """
#     n_blocks: int = 1             # Nblock in MATLAB
#     n_increments: int = 100       # Nincrement in MATLAB
#     max_years: int = 60           # Maximum years to simulate
#     bs7910_version: BS7910Version = BS7910Version.V2015
#     store_history: bool = True    # Store full crack growth history
#     history_interval: int = 1     # Store every Nth state
    
#     def validate(self) -> List[str]:
#         """Return list of validation errors."""
#         errors = []
#         if self.n_blocks < 1:
#             errors.append("n_blocks must be at least 1")
#         if self.n_increments < 1:
#             errors.append("n_increments must be at least 1")
#         if self.max_years < 1:
#             errors.append("max_years must be at least 1")
#         return errors
    
#     def to_dict(self) -> dict:
#         return {
#             'n_blocks': self.n_blocks,
#             'n_increments': self.n_increments,
#             'max_years': self.max_years,
#             'bs7910_version': self.bs7910_version.value,
#             'store_history': self.store_history,
#             'history_interval': self.history_interval
#         }
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'AnalysisControl':
#         return cls(
#             n_blocks=data.get('n_blocks', 1),
#             n_increments=data.get('n_increments', 100),
#             max_years=data.get('max_years', 60),
#             bs7910_version=BS7910Version(data.get('bs7910_version', 2015)),
#             store_history=data.get('store_history', True),
#             history_interval=data.get('history_interval', 1)
#         )


# # ===========================================================================
# # JOINT DEFINITION
# # ===========================================================================

# @dataclass
# class JointDefinition:
#     """
#     Complete joint definition for analysis.
#     From MATLAB jointData spreadsheet.
#     """
#     joint_id: str
#     weld_type: WeldType
#     crack_location: CrackLocation
#     zone: Zone
#     initial_crack: InitialCrack
    
#     # Optional overrides (if None, use session defaults)
#     material_override: Optional[MaterialProperties] = None
#     scf_override: Optional[SCFValues] = None
#     loading_override: Optional[LoadingCondition] = None
    
#     def validate(self) -> List[str]:
#         """Return list of validation errors."""
#         errors = []
#         if not self.joint_id:
#             errors.append("Joint ID is required")
#         errors.extend(self.initial_crack.validate())
#         return errors
    
#     def to_dict(self) -> dict:
#         return {
#             'joint_id': self.joint_id,
#             'weld_type': self.weld_type.value,
#             'crack_location': self.crack_location.value,
#             'zone': self.zone.value,
#             'initial_crack': self.initial_crack.to_dict(),
#             'material_override': self.material_override.to_dict() if self.material_override else None,
#             'scf_override': self.scf_override.to_dict() if self.scf_override else None,
#             'loading_override': self.loading_override.to_dict() if self.loading_override else None
#         }
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'JointDefinition':
#         return cls(
#             joint_id=data['joint_id'],
#             weld_type=WeldType.from_string(data['weld_type']),
#             crack_location=CrackLocation.from_string(data['crack_location']),
#             zone=Zone.from_string(data['zone']),
#             initial_crack=InitialCrack.from_dict(data['initial_crack']),
#             material_override=MaterialProperties.from_dict(data['material_override']) if data.get('material_override') else None,
#             scf_override=SCFValues.from_dict(data['scf_override']) if data.get('scf_override') else None,
#             loading_override=LoadingCondition.from_dict(data['loading_override']) if data.get('loading_override') else None
#         )
    
#     @classmethod
#     def from_excel_row(cls, row: list) -> 'JointDefinition':
#         """
#         Create from Excel row.
#         Expected columns: [Joint#, WeldID, a, 2c, p, Type, Zone]
#         From MATLAB loadJointList.
#         """
#         return cls(
#             joint_id=str(row[0]),
#             weld_type=WeldType.from_string(str(row[1])),
#             initial_crack=InitialCrack(
#                 depth_mm=float(row[2]),
#                 half_length_mm=float(row[3]) / 2,  # 2c -> c
#                 embedment_mm=float(row[4]) if row[4] and not np.isnan(float(row[4])) else 0.0
#             ),
#             crack_location=CrackLocation.from_string(str(row[5])),
#             zone=Zone.from_string(str(row[6]))
#         )


# # ===========================================================================
# # OUTPUT DATACLASSES
# # ===========================================================================

# @dataclass
# class CrackState:
#     """
#     Current crack state at a point in time.
#     From MATLAB Mstore array columns.
#     """
#     a_mm: float               # Current depth
#     c_mm: float               # Current half-length
#     cycles: float             # Accumulated cycles
#     years: float              # Equivalent years
    
#     # FAD coordinates
#     Kr: float = 0.0
#     Lr: float = 0.0
    
#     # Stress intensity factors
#     K0_mpa_sqrt_m: float = 0.0    # At 0° (surface/length direction)
#     K90_mpa_sqrt_m: float = 0.0   # At 90° (deepest point/depth direction)
#     delta_K_mpa_sqrt_mm: float = 0.0  # ΔK used for growth
    
#     # Growth rates
#     da_dN: float = 0.0        # Depth growth rate (mm/cycle)
#     dc_dN: float = 0.0        # Half-length growth rate (mm/cycle)
    
#     @property
#     def aspect_ratio(self) -> float:
#         """a/c ratio."""
#         return self.a_mm / self.c_mm if self.c_mm > 0 else 0
    
#     @property
#     def length_mm(self) -> float:
#         """Full surface length 2c."""
#         return 2 * self.c_mm
    
#     def to_dict(self) -> dict:
#         return {
#             'a_mm': self.a_mm,
#             'c_mm': self.c_mm,
#             '2c_mm': self.length_mm,
#             'cycles': self.cycles,
#             'years': self.years,
#             'Kr': self.Kr,
#             'Lr': self.Lr,
#             'K0': self.K0_mpa_sqrt_m,
#             'K90': self.K90_mpa_sqrt_m,
#             'delta_K': self.delta_K_mpa_sqrt_mm,
#             'da_dN': self.da_dN,
#             'dc_dN': self.dc_dN
#         }


# @dataclass
# class CrackGrowthHistory:
#     """
#     Complete crack growth history.
#     Corresponds to MATLAB Mstore matrix.
#     """
#     states: List[CrackState] = field(default_factory=list)
    
#     def add_state(self, state: CrackState):
#         """Add a state to the history."""
#         self.states.append(state)
    
#     def __len__(self) -> int:
#         return len(self.states)
    
#     @property
#     def depths(self) -> np.ndarray:
#         """Array of crack depths."""
#         return np.array([s.a_mm for s in self.states])
    
#     @property
#     def lengths(self) -> np.ndarray:
#         """Array of crack lengths (2c)."""
#         return np.array([s.length_mm for s in self.states])
    
#     @property
#     def half_lengths(self) -> np.ndarray:
#         """Array of crack half-lengths (c)."""
#         return np.array([s.c_mm for s in self.states])
    
#     @property
#     def cycles(self) -> np.ndarray:
#         """Array of cycle counts."""
#         return np.array([s.cycles for s in self.states])
    
#     @property
#     def years(self) -> np.ndarray:
#         """Array of years."""
#         return np.array([s.years for s in self.states])
    
#     @property
#     def Kr_values(self) -> np.ndarray:
#         """Array of Kr values."""
#         return np.array([s.Kr for s in self.states])
    
#     @property
#     def Lr_values(self) -> np.ndarray:
#         """Array of Lr values."""
#         return np.array([s.Lr for s in self.states])
    
#     @property
#     def delta_K_values(self) -> np.ndarray:
#         """Array of ΔK values."""
#         return np.array([s.delta_K_mpa_sqrt_mm for s in self.states])
    
#     def to_dataframe(self):
#         """Convert to pandas DataFrame for export."""
#         import pandas as pd
#         return pd.DataFrame([s.to_dict() for s in self.states])
    
#     def to_dict(self) -> dict:
#         """Convert to dictionary for JSON serialization."""
#         return {
#             'num_states': len(self.states),
#             'states': [s.to_dict() for s in self.states]
#         }


# @dataclass
# class FADCurve:
#     """
#     Failure Assessment Diagram curve.
#     From MATLAB kLimit function.
#     """
#     Lr_values: np.ndarray
#     Kr_values: np.ndarray
#     Lr_max: float
#     Y1: float                 # Kr at Lr=1
#     version: BS7910Version
    
#     def is_inside(self, Lr: float, Kr: float) -> bool:
#         """
#         Check if point (Lr, Kr) is inside the safe region.
#         Returns True if the crack is stable.
#         """
#         if Lr >= self.Lr_max or Lr < 0:
#             return False
#         if Kr < 0:
#             return False
        
#         # Interpolate Kr_limit at this Lr
#         Kr_limit = np.interp(Lr, self.Lr_values, self.Kr_values)
#         return Kr <= Kr_limit
    
#     def get_kr_limit(self, Lr: float) -> float:
#         """Get the Kr limit at a given Lr."""
#         if Lr >= self.Lr_max:
#             return 0.0
#         return float(np.interp(Lr, self.Lr_values, self.Kr_values))
    
#     def to_dict(self) -> dict:
#         return {
#             'Lr_values': self.Lr_values.tolist(),
#             'Kr_values': self.Kr_values.tolist(),
#             'Lr_max': self.Lr_max,
#             'Y1': self.Y1,
#             'version': self.version.value
#         }
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'FADCurve':
#         return cls(
#             Lr_values=np.array(data['Lr_values']),
#             Kr_values=np.array(data['Kr_values']),
#             Lr_max=data['Lr_max'],
#             Y1=data['Y1'],
#             version=BS7910Version(data['version'])
#         )


# @dataclass
# class CrackGrowthResult:
#     """
#     Complete result for one joint analysis.
#     Summary of fCrackGrow6 output.
#     """
#     joint_id: str
    
#     # Final crack state
#     final_a_mm: float
#     final_2c_mm: float
    
#     # Life metrics
#     cycles_to_failure: float
#     remaining_life_years: float
#     histogram_loops: int          # Number of histogram loops (years) simulated
    
#     # Failure info
#     failure_mode: FailureMode
#     final_Kr: float
#     final_Lr: float
    
#     # Geometry ratios at failure
#     a_over_B: float               # a/wall_thickness
#     a_over_2c: float              # a/2c
    
#     # Material parameters used
#     kmat_mpa_sqrt_m: float
#     paris_law: ParisLawParams
    
#     # Optional history
#     history: Optional[CrackGrowthHistory] = None
    
#     # Timing
#     started_at: Optional[str] = None
#     completed_at: Optional[str] = None
#     calculation_time_seconds: Optional[float] = None
#     error_message: Optional[str] = None
    
#     def to_dict(self) -> dict:
#         return {
#             'joint_id': self.joint_id,
#             'final_a_mm': self.final_a_mm,
#             'final_2c_mm': self.final_2c_mm,
#             'cycles_to_failure': self.cycles_to_failure,
#             'remaining_life_years': self.remaining_life_years,
#             'histogram_loops': self.histogram_loops,
#             'failure_mode': self.failure_mode.value,
#             'final_Kr': self.final_Kr,
#             'final_Lr': self.final_Lr,
#             'a_over_B': self.a_over_B,
#             'a_over_2c': self.a_over_2c,
#             'kmat_mpa_sqrt_m': self.kmat_mpa_sqrt_m,
#             'paris_law': self.paris_law.to_dict(),
#             'started_at': self.started_at,
#             'completed_at': self.completed_at,
#             'calculation_time_seconds': self.calculation_time_seconds,
#             'error_message': self.error_message
#         }
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'CrackGrowthResult':
#         return cls(
#             joint_id=data['joint_id'],
#             final_a_mm=data['final_a_mm'],
#             final_2c_mm=data['final_2c_mm'],
#             cycles_to_failure=data['cycles_to_failure'],
#             remaining_life_years=data['remaining_life_years'],
#             histogram_loops=data['histogram_loops'],
#             failure_mode=FailureMode(data['failure_mode']),
#             final_Kr=data['final_Kr'],
#             final_Lr=data['final_Lr'],
#             a_over_B=data['a_over_B'],
#             a_over_2c=data['a_over_2c'],
#             kmat_mpa_sqrt_m=data['kmat_mpa_sqrt_m'],
#             paris_law=ParisLawParams.from_dict(data['paris_law']),
#             started_at=data.get('started_at'),
#             completed_at=data.get('completed_at'),
#             calculation_time_seconds=data.get('calculation_time_seconds'),
#             error_message=data.get('error_message')
#         )


# # ===========================================================================
# # SESSION CONFIGURATION
# # ===========================================================================

# # @dataclass
# # class FatigueSessionConfig:
# #     """
# #     Complete session configuration - all global inputs.
# #     From MATLAB UnstableFractureInputData.m.
# #     """
# #     # Geometry
# #     geometry: PipeGeometry
    
# #     # Material (separate for pipe-pipe and pipe-flange)
# #     material_pipe_pipe: MaterialProperties
# #     material_pipe_flange: MaterialProperties
    
# #     # SCF values (separate for pipe-pipe and pipe-flange)
# #     scf_pipe_pipe: SCFValues
# #     scf_pipe_flange: SCFValues
    
# #     # Weld geometry
# #     weld_geometry: WeldGeometry
    
# #     # Environment settings
# #     environment: Environment = Environment.MARINE
# #     in_weld: bool = True
# #     cathodic_protection: CathodicProtection = CathodicProtection.MINUS_850
    
# #     # Loading defaults
# #     default_loading: LoadingCondition = field(default_factory=LoadingCondition)
    
# #     # Analysis control
# #     analysis_control: AnalysisControl = field(default_factory=AnalysisControl)
    
# #     # Histogram
# #     water_depth_ft: float = 5000.0
# #     histogram_dataset_id: Optional[str] = None
    
# #     def get_material(self, weld_type: WeldType) -> MaterialProperties:
# #         """Get material properties for weld type."""
# #         if weld_type == WeldType.PIPE_PIPE:
# #             return self.material_pipe_pipe
# #         return self.material_pipe_flange
    
# #     def get_scf(self, weld_type: WeldType) -> SCFValues:
# #         """Get SCF values for weld type."""
# #         if weld_type == WeldType.PIPE_PIPE:
# #             return self.scf_pipe_pipe
# #         return self.scf_pipe_flange
    
# #     def get_paris_law(self) -> ParisLawParams:
# #         """Get Paris law parameters from environment settings."""
# #         return ParisLawParams.from_environment(
# #             self.environment,
# #             self.in_weld,
# #             self.cathodic_protection
# #         )
    
# #     def validate(self) -> List[str]:
# #         """Return list of validation errors."""
# #         errors = []
# #         errors.extend(self.geometry.validate())
# #         errors.extend(self.material_pipe_pipe.validate())
# #         errors.extend(self.material_pipe_flange.validate())
# #         errors.extend(self.analysis_control.validate())
# #         return errors
    
# #     def to_dict(self) -> dict:
# #         return {
# #             'geometry': self.geometry.to_dict(),
# #             'material_pipe_pipe': self.material_pipe_pipe.to_dict(),
# #             'material_pipe_flange': self.material_pipe_flange.to_dict(),
# #             'scf_pipe_pipe': self.scf_pipe_pipe.to_dict(),
# #             'scf_pipe_flange': self.scf_pipe_flange.to_dict(),
# #             'weld_geometry': self.weld_geometry.to_dict(),
# #             'environment': self.environment.value,
# #             'in_weld': self.in_weld,
# #             'cathodic_protection': self.cathodic_protection.value,
# #             'default_loading': self.default_loading.to_dict(),
# #             'analysis_control': self.analysis_control.to_dict(),
# #             'water_depth_ft': self.water_depth_ft,
# #             'histogram_dataset_id': self.histogram_dataset_id
# #         }
    
# #     @classmethod
# #     def from_dict(cls, data: dict) -> 'FatigueSessionConfig':
# #         return cls(
# #             geometry=PipeGeometry.from_dict(data['geometry']),
# #             material_pipe_pipe=MaterialProperties.from_dict(data['material_pipe_pipe']),
# #             material_pipe_flange=MaterialProperties.from_dict(data['material_pipe_flange']),
# #             scf_pipe_pipe=SCFValues.from_dict(data['scf_pipe_pipe']),
# #             scf_pipe_flange=SCFValues.from_dict(data['scf_pipe_flange']),
# #             weld_geometry=WeldGeometry.from_dict(data['weld_geometry']),
# #             environment=Environment.from_string(data['environment']),
# #             in_weld=data['in_weld'],
# #             cathodic_protection=CathodicProtection.from_string(data['cathodic_protection']),
# #             default_loading=LoadingCondition.from_dict(data['default_loading']),
# #             analysis_control=AnalysisControl.from_dict(data['analysis_control']),
# #             water_depth_ft=data['water_depth_ft'],
# #             histogram_dataset_id=data.get('histogram_dataset_id')
# #         )
    
# #     @classmethod
# #     def create_default(cls) -> 'FatigueSessionConfig':
# #         """Create configuration with default values from MATLAB."""
# #         return cls(
# #             geometry=PipeGeometry(
# #                 outer_diameter_mm=21.5 * 25.4,  # 21.5 inches -> mm
# #                 wall_thickness_mm=1.0 * 25.4     # 1 inch -> mm
# #             ),
# #             material_pipe_pipe=MaterialProperties(
# #                 yield_strength_mpa=555,
# #                 ultimate_strength_mpa=625
# #             ),
# #             material_pipe_flange=MaterialProperties(
# #                 yield_strength_mpa=529,
# #                 ultimate_strength_mpa=691
# #             ),
# #             scf_pipe_pipe=SCFValues(ktm=1.1, ktb=1.0, ksr=1.1),
# #             scf_pipe_flange=SCFValues(ktm=1.1, ktb=1.0, ksr=1.1),
# #             weld_geometry=WeldGeometry(
# #                 attachment_length_mm=10.0,
# #                 hi_low_mm=1.0,
# #                 wt_tolerance_percent=0.0
# #             ),
# #             default_loading=LoadingCondition(
# #                 ref_membrane_ratio=0.8,
# #                 ref_bending_ratio=0.0
# #             )
# #         )




# @dataclass
# class FatigueSessionConfig:
#     """Complete session configuration."""
#     geometry: PipeGeometry
#     material_pipe_pipe: MaterialProperties
#     material_pipe_flange: MaterialProperties
#     scf_pipe_pipe: SCFValues
#     scf_pipe_flange: SCFValues
#     weld_geometry: WeldGeometry
#     environment: Environment = Environment.MARINE
#     in_weld: bool = True
#     cathodic_protection: CathodicProtection = CathodicProtection.MINUS_850
#     default_loading: LoadingCondition = field(default_factory=LoadingCondition)
#     analysis_control: AnalysisControl = field(default_factory=AnalysisControl)
#     water_depth_ft: float = 5000.0
#     histogram_dataset_id: Optional[str] = None
    
#     def get_material(self, weld_type: WeldType) -> MaterialProperties:
#         """Get material properties for weld type."""
#         if weld_type.uses_pipe_pipe_properties:
#             return self.material_pipe_pipe
#         return self.material_pipe_flange
    
#     def get_scf(self, weld_type: WeldType) -> SCFValues:
#         """Get SCF values for weld type."""
#         if weld_type.uses_pipe_pipe_properties:
#             return self.scf_pipe_pipe
#         return self.scf_pipe_flange
    
#     def get_paris_law(self) -> ParisLawParams:
#         """Get Paris law parameters from environment settings."""
#         return ParisLawParams.from_environment(
#             self.environment,
#             self.in_weld,
#             self.cathodic_protection
#         )
    
#     def get_Pm0(self, weld_type: WeldType) -> float:
#         """Get Pm0 for FAD assessment."""
#         material = self.get_material(weld_type)
#         return self.default_loading.get_Pm0(weld_type, material.yield_strength_mpa)
    
#     def get_Pb0(self, weld_type: WeldType) -> float:
#         """Get Pb0 for FAD assessment."""
#         material = self.get_material(weld_type)
#         return self.default_loading.get_Pb0(weld_type, material.yield_strength_mpa)
    
#     def validate(self) -> List[str]:
#         """Return list of validation errors."""
#         errors = []
#         errors.extend(self.geometry.validate())
#         errors.extend(self.material_pipe_pipe.validate())
#         errors.extend(self.material_pipe_flange.validate())
#         errors.extend(self.analysis_control.validate())
#         return errors
    
#     def to_dict(self) -> dict:
#         return {
#             'geometry': self.geometry.to_dict(),
#             'material_pipe_pipe': self.material_pipe_pipe.to_dict(),
#             'material_pipe_flange': self.material_pipe_flange.to_dict(),
#             'scf_pipe_pipe': self.scf_pipe_pipe.to_dict(),
#             'scf_pipe_flange': self.scf_pipe_flange.to_dict(),
#             'weld_geometry': self.weld_geometry.to_dict(),
#             'environment': self.environment.value,
#             'in_weld': self.in_weld,
#             'cathodic_protection': self.cathodic_protection.value,
#             'default_loading': self.default_loading.to_dict(),
#             'analysis_control': self.analysis_control.to_dict(),
#             'water_depth_ft': self.water_depth_ft,
#             'histogram_dataset_id': self.histogram_dataset_id
#         }
    
#     @classmethod
#     def from_dict(cls, data: dict) -> 'FatigueSessionConfig':
#         return cls(
#             geometry=PipeGeometry.from_dict(data['geometry']),
#             material_pipe_pipe=MaterialProperties.from_dict(data['material_pipe_pipe']),
#             material_pipe_flange=MaterialProperties.from_dict(data['material_pipe_flange']),
#             scf_pipe_pipe=SCFValues.from_dict(data['scf_pipe_pipe']),
#             scf_pipe_flange=SCFValues.from_dict(data['scf_pipe_flange']),
#             weld_geometry=WeldGeometry.from_dict(data['weld_geometry']),
#             environment=Environment.from_string(data['environment']),
#             in_weld=data['in_weld'],
#             cathodic_protection=CathodicProtection.from_string(data['cathodic_protection']),
#             default_loading=LoadingCondition.from_dict(data['default_loading']),
#             analysis_control=AnalysisControl.from_dict(data['analysis_control']),
#             water_depth_ft=data['water_depth_ft'],
#             histogram_dataset_id=data.get('histogram_dataset_id')
#         )
    
#     @classmethod
#     def create_default(cls) -> 'FatigueSessionConfig':
#         """Create configuration with default values from MATLAB."""
#         return cls(
#             geometry=PipeGeometry(
#                 outer_diameter_mm=21.5 * 25.4,  # 21.5 inches -> mm
#                 wall_thickness_mm=1.0 * 25.4     # 1 inch -> mm
#             ),
#             material_pipe_pipe=MaterialProperties(
#                 yield_strength_mpa=555,
#                 ultimate_strength_mpa=625
#             ),
#             material_pipe_flange=MaterialProperties(
#                 yield_strength_mpa=529,
#                 ultimate_strength_mpa=691
#             ),
#             scf_pipe_pipe=SCFValues(ktm=1.1, ktb=1.0, ksr=1.1),
#             scf_pipe_flange=SCFValues(ktm=1.1, ktb=1.0, ksr=1.1),
#             weld_geometry=WeldGeometry(
#                 attachment_length_mm=10.0,
#                 hi_low_mm=1.0,
#                 wt_tolerance_percent=0.0
#             ),
#             default_loading=LoadingCondition(
#                 ref_membrane_ratio_pp=0.80,   # Pipe-Pipe (weld B)
#                 ref_membrane_ratio_pf=0.67,   # Pipe-Flange (weld A, C)
#                 ref_bending_ratio=0.0
#             )
#         )
    

# # ===========================================================================
# # SESSION DATA TYPES (for state persistence)
# # ===========================================================================

# @dataclass
# class ResultHistory:
#     """History arrays for chart visualization."""
#     years: List[float] = field(default_factory=list)
#     a_mm: List[float] = field(default_factory=list)
#     two_c_mm: List[float] = field(default_factory=list)
#     Lr: List[float] = field(default_factory=list)
#     Kr: List[float] = field(default_factory=list)
#     delta_K: List[float] = field(default_factory=list)
    
#     def to_dict(self) -> Dict[str, Any]:
#         return {
#             'years': self.years,
#             'a_mm': self.a_mm,
#             'two_c_mm': self.two_c_mm,
#             'Lr': self.Lr,
#             'Kr': self.Kr,
#             'delta_K': self.delta_K,
#         }
    
#     @classmethod
#     def from_dict(cls, data: Dict[str, Any]) -> 'ResultHistory':
#         if not data:
#             return cls()
#         return cls(
#             years=data.get('years', []),
#             a_mm=data.get('a_mm', []),
#             two_c_mm=data.get('two_c_mm', []),
#             Lr=data.get('Lr', []),
#             Kr=data.get('Kr', []),
#             delta_K=data.get('delta_K', []),
#         )
    
#     @classmethod
#     def from_crack_growth_history(cls, history: 'CrackGrowthHistory') -> 'ResultHistory':
#         """Create from CrackGrowthHistory object."""
#         if history is None or len(history) == 0:
#             return cls()
#         return cls(
#             years=history.years.tolist(),
#             a_mm=history.depths.tolist(),
#             two_c_mm=history.lengths.tolist(),
#             Lr=history.Lr_values.tolist(),
#             Kr=history.Kr_values.tolist(),
#             delta_K=history.delta_K_values.tolist(),
#         )


# @dataclass
# class ResultWithHistory:
#     """Complete result including history for charts."""
#     # Summary values
#     remaining_life_years: float
#     failure_mode: str
#     final_a_mm: float
#     final_2c_mm: float
#     final_Lr: float
#     final_Kr: float
#     cycles_to_failure: int
#     histogram_loops: int
#     a_over_B: float
#     a_over_2c: float
#     kmat_mpa_sqrt_m: float
    
#     # History for charts
#     history: ResultHistory
    
#     # Metadata
#     calculated_at: Optional[str] = None
#     calculation_time_seconds: Optional[float] = None
#     inputs_snapshot: Optional[Dict[str, Any]] = None
    
#     def to_dict(self) -> Dict[str, Any]:
#         return {
#             'remaining_life_years': self.remaining_life_years,
#             'failure_mode': self.failure_mode,
#             'final_a_mm': self.final_a_mm,
#             'final_2c_mm': self.final_2c_mm,
#             'final_Lr': self.final_Lr,
#             'final_Kr': self.final_Kr,
#             'cycles_to_failure': self.cycles_to_failure,
#             'histogram_loops': self.histogram_loops,
#             'a_over_B': self.a_over_B,
#             'a_over_2c': self.a_over_2c,
#             'kmat_mpa_sqrt_m': self.kmat_mpa_sqrt_m,
#             'history': self.history.to_dict(),
#             'calculated_at': self.calculated_at,
#             'calculation_time_seconds': self.calculation_time_seconds,
#         }
    
#     @property
#     def failure_mode_display(self) -> str:
#         """Get display name for failure mode."""
#         display_map = {
#             'FAD': 'FAD Failure',
#             'WALL': 'Wall Penetration', 
#             'MAX_CYCLES': 'Max Cycles',
#             'MAX_YEARS': 'Max Years',
#         }
#         return display_map.get(self.failure_mode, self.failure_mode)


# @dataclass
# class JointWithResult:
#     """Joint definition combined with its result (if any)."""
#     db_id: str
#     joint_id: str
#     definition: JointDefinition
#     status: str
#     result: Optional[ResultWithHistory] = None
#     error_message: Optional[str] = None
#     inputs_hash: Optional[str] = None


# @dataclass
# class FullSessionData:
#     """Complete session data for hydrating UI state."""
#     session_id: str
#     name: str
#     created_at: str
#     updated_at: str
#     config: FatigueSessionConfig
#     joints: List[JointWithResult]
#     total_joints: int
#     completed_joints: int
    
#     @property
#     def has_results(self) -> bool:
#         return any(j.result is not None for j in self.joints)
    
#     @property
#     def first_joint(self) -> Optional[JointWithResult]:
#         """Get first joint if exists."""
#         return self.joints[0] if self.joints else None

# def compute_inputs_hash(config: 'FatigueSessionConfig', joint: 'JointDefinition') -> str:
#     """
#     Compute hash of inputs for change detection.
    
#     Args:
#         config: Session configuration
#         joint: Joint definition
        
#     Returns:
#         Hash string
#     """
#     import hashlib
#     import json
    
#     # Build dict of values that affect calculation
#     inputs = {
#         # Geometry
#         'od': config.geometry.outer_diameter_mm,
#         'wt': config.geometry.wall_thickness_mm,
        
#         # Material (pipe-pipe)
#         'pp_yield': config.material_pipe_pipe.yield_strength_mpa,
#         'pp_uts': config.material_pipe_pipe.ultimate_strength_mpa,
#         'pp_e': config.material_pipe_pipe.elastic_modulus_mpa,
#         'pp_ctod': config.material_pipe_pipe.ctod_mm,
        
#         # Material (pipe-flange)  
#         'pf_yield': config.material_pipe_flange.yield_strength_mpa,
#         'pf_uts': config.material_pipe_flange.ultimate_strength_mpa,
        
#         # SCF
#         'scf_pp': [config.scf_pipe_pipe.ktm, config.scf_pipe_pipe.ktb, config.scf_pipe_pipe.ksr],
#         'scf_pf': [config.scf_pipe_flange.ktm, config.scf_pipe_flange.ktb, config.scf_pipe_flange.ksr],
        
#         # Environment
#         'env': config.environment.value,
#         'cp': config.cathodic_protection.value,
#         'in_weld': config.in_weld,
        
#         # Analysis control
#         'max_years': config.analysis_control.max_years,
#         'bs7910': config.analysis_control.bs7910_version.value,
        
#         # Histogram
#         'water_depth': config.water_depth_ft,
#         'histogram_path': config.histogram_dataset_id,
        
#         # Joint specifics
#         'weld_type': joint.weld_type.value,
#         'crack_location': joint.crack_location.value,
#         'zone': joint.zone.value,
#         'initial_a': joint.initial_crack.depth_mm,
#         'initial_2c': joint.initial_crack.length_mm,
#         'embedment': joint.initial_crack.embedment_mm,
#     }
    
#     # Create stable JSON string and hash it
#     json_str = json.dumps(inputs, sort_keys=True)
#     return hashlib.sha256(json_str.encode()).hexdigest()[:16]


