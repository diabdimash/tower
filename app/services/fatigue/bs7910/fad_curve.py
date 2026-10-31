# app/services/fatigue/bs7910/fad_curve.py
"""
Failure Assessment Diagram (FAD) curve calculation.

Implements BS7910 Option 1 FAD from MATLAB kLimit.m

Supports:
- Option 1: BS7910:2015
- Option 2: BS7910:2005 (Level 2A)
"""

import math
import numpy as np
from dataclasses import dataclass
from typing import Optional

from app.services.fatigue.types import (
    MaterialProperties, BS7910Version, FADCurve
)


@dataclass
class FADCalculator:
    """
    BS7910 FAD curve calculator.
    
    From MATLAB kLimit.m
    """
    material: MaterialProperties
    version: BS7910Version = BS7910Version.V2015
    
    def __post_init__(self):
        """Calculate FAD parameters."""
        self.Y = self.material.yield_strength_mpa
        self.U = self.material.ultimate_strength_mpa
        self.E = self.material.elastic_modulus_mpa
        
        # Lr_max: plastic collapse limit (same for both versions)
        # MATLAB: Lrmax = (Yield + Ultimate) / 2 / Yield
        self.Lr_max = (self.Y + self.U) / 2 / self.Y
        
        # Version-specific parameters
        if self.version == BS7910Version.V2015:
            # MATLAB lines 17-18
            self.mu = min(0.6, 0.001 * self.E / self.Y)
            self.N = 0.3 * (1 - self.Y / self.U)
            # Y1 at Lr=1 (MATLAB line 24)
            self._f1 = self._calculate_f_2015(1.0)
        else:
            # BS7910:2005 - mu is fixed at 0.65
            self.mu = 0.65
            self.N = 0.0  # Not used in 2005
            # Y1 at Lr=1 (MATLAB line 33)
            self._f1 = self._calculate_f_2005(1.0)
    
    def _calculate_f_2015(self, Lr: float) -> float:
        """
        BS7910:2015 Option 1 base formula (Lr ≤ 1).
        
        MATLAB: y1 = (1+1/2*lr1.^2).^(-0.5) .* (0.3+0.7*exp(-mu*lr1.^6))
        """
        if Lr <= 0:
            return 1.0
        
        term1 = (1 + 0.5 * Lr**2) ** (-0.5)
        term2 = 0.3 + 0.7 * math.exp(-self.mu * Lr**6)
        return term1 * term2
    
    def _calculate_f_2005(self, Lr: float) -> float:
        """
        BS7910:2005 Level 2A formula.
        
        MATLAB: Kr = (1-0.14*lr.^2) .* (0.3+0.7*exp(-0.65*lr.^6))
        """
        if Lr <= 0:
            return 1.0
        
        term1 = 1 - 0.14 * Lr**2
        term2 = 0.3 + 0.7 * math.exp(-0.65 * Lr**6)
        return term1 * term2
    
    def evaluate_kr_limit(self, Lr: float) -> float:
        """
        Evaluate Kr limit (f(Lr)) at a specific Lr value.
        
        Args:
            Lr: Load ratio (σref / σy)
            
        Returns:
            Kr limit (f(Lr)). Point is safe if Kr ≤ f(Lr).
        """
        if Lr < 0:
            return 1.0
        
        if Lr >= self.Lr_max:
            return 0.0
        
        if self.version == BS7910Version.V2015:
            if Lr <= 1.0:
                # Region 1: Standard formula
                return self._calculate_f_2015(Lr)
            else:
                # Region 2: Continuation formula
                # MATLAB: y2 = Y1 * lr2.^((N-1)/(2*N))
                if self.N <= 0:
                    return self._f1
                exponent = (self.N - 1) / (2 * self.N)
                return self._f1 * (Lr ** exponent)
        else:
            # BS7910:2005 - single formula for all Lr
            return self._calculate_f_2005(Lr)
    
    def calculate(self, n_points: int = 100) -> FADCurve:
        """
        Calculate complete FAD curve.
        
        Returns:
            FADCurve with Lr and Kr arrays defining the safe region boundary
        """
        if self.version == BS7910Version.V2015:
            return self._calculate_2015(n_points)
        else:
            return self._calculate_2005(n_points)
    
    # def _calculate_2015(self, n_points: int = 100) -> FADCurve:
    #     """
    #     Calculate BS7910:2015 Option 1 FAD curve.
        
    #     MATLAB structure:
    #         lr1 = linspace(0,1,10)       - Region 1
    #         lr2 = linspace(1,Lrmax,10)   - Region 2 (excluding endpoints)
    #         lr3 = linspace(Lrmax,1.05*Lrmax,2)  - Beyond cutoff
    #     """
    #     Lr_values = []
    #     Kr_values = []
        
    #     # Region 1: Lr from 0 to 1
    #     n_region1 = int(n_points * 0.5)
    #     for i in range(n_region1):
    #         Lr = i / (n_region1 - 1) if n_region1 > 1 else 0
    #         Lr_values.append(Lr)
    #         Kr_values.append(self._calculate_f_2015(Lr))
        
    #     # Region 2: Lr from 1 to Lr_max (excluding 1.0 already added)
    #     n_region2 = int(n_points * 0.4)
    #     for i in range(1, n_region2 + 1):
    #         Lr = 1.0 + i * (self.Lr_max - 1.0) / n_region2
    #         if Lr < self.Lr_max:
    #             Lr_values.append(Lr)
    #             exponent = (self.N - 1) / (2 * self.N) if self.N > 0 else 0
    #             Kr = self._f1 * (Lr ** exponent) if self.N > 0 else self._f1
    #             Kr_values.append(Kr)
        
    #     # Region 3: At and beyond Lr_max (zeros)
    #     Lr_values.append(self.Lr_max)
    #     Kr_values.append(0.0)
    #     Lr_values.append(1.05 * self.Lr_max)
    #     Kr_values.append(0.0)
        
    #     return FADCurve(
    #         Lr_values=np.array(Lr_values),
    #         Kr_values=np.array(Kr_values),
    #         Lr_max=self.Lr_max,
    #         Y1=self._f1,
    #         version=self.version
    #     )

    def _calculate_2015(self, n_points: int = 100) -> FADCurve:
        """
        Calculate BS7910:2015 Option 1 FAD curve.
        
        MUST match MATLAB's kLimit.m exactly:
            lr1 = linspace(0,1,10)       - 10 points
            lr2 = linspace(1,Lrmax,10); lr2=lr2(2:end-1)  - 8 points
            lr3 = linspace(Lrmax,1.05*Lrmax,2)  - 2 points
        """
        # Region 1: lr1 = linspace(0,1,10)
        lr1 = np.linspace(0, 1, 10)
        y1 = (1 + 0.5 * lr1**2)**(-0.5) * (0.3 + 0.7 * np.exp(-self.mu * lr1**6))
        
        # Region 2: lr2 = linspace(1,Lrmax,10); lr2 = lr2(2:end-1)
        lr2_full = np.linspace(1, self.Lr_max, 10)
        lr2 = lr2_full[1:-1]  # Remove first and last (MATLAB: lr2(2:end-1))
        y2 = self._f1 * lr2**((self.N - 1) / (2 * self.N))
        
        # Region 3: lr3 = linspace(Lrmax, 1.05*Lrmax, 2)
        lr3 = np.linspace(self.Lr_max, 1.05 * self.Lr_max, 2)
        y3 = np.zeros(2)
        
        # Combine: FAD = [lr1 lr2 lr3; y1 y2 y3]
        Lr_values = np.concatenate([lr1, lr2, lr3])
        Kr_values = np.concatenate([y1, y2, y3])
        
        return FADCurve(
            Lr_values=Lr_values,
            Kr_values=Kr_values,
            Lr_max=self.Lr_max,
            Y1=self._f1,
            version=self.version
        )
    
    def _calculate_2005(self, n_points: int = 100) -> FADCurve:
        """
        Calculate BS7910:2005 Level 2A FAD curve.
        
        MATLAB: lr = linspace(0, Lrmax, 100)
        """
        # MATLAB: lr = linspace(0, Lrmax, 100)
        Lr_values = np.linspace(0, self.Lr_max, n_points)
        Kr_values = np.array([self._calculate_f_2005(Lr) for Lr in Lr_values])
        
        # MATLAB: Kr(end) = 0
        Kr_values[-1] = 0.0
        
        return FADCurve(
            Lr_values=Lr_values,
            Kr_values=Kr_values,
            Lr_max=self.Lr_max,
            Y1=self._f1,
            version=self.version
        )
    
    # def is_point_safe(self, Lr: float, Kr: float) -> bool:
    #     """
    #     Check if a point (Lr, Kr) is inside the safe region.
    #     """
    #     if Lr < 0 or Kr < 0:
    #         return False
        
    #     if Lr >= self.Lr_max:
    #         return False
        
    #     Kr_limit = self.evaluate_kr_limit(Lr)
    #     return Kr <= Kr_limit

    def is_point_safe(self, Lr: float, Kr: float) -> bool:
        """
        Check if a point (Lr, Kr) is inside the safe region.
        
        Uses linear interpolation on discrete FAD curve to match MATLAB's inpolygon.
        """
        if Lr < 0 or Kr < 0:
            return False
        
        if Lr >= self.Lr_max:
            return False
        
        # Get the FAD curve (cache it)
        if not hasattr(self, '_fad_curve_cached'):
            self._fad_curve_cached = self.calculate()
        
        # Linear interpolation on discrete curve (matches MATLAB interp1/inpolygon)
        Kr_limit = np.interp(Lr, self._fad_curve_cached.Lr_values, self._fad_curve_cached.Kr_values)
        return Kr <= Kr_limit
    
    def get_reserve_factor(self, Lr: float, Kr: float) -> float:
        """
        Calculate reserve factor (safety margin).
        
        Reserve factor = Kr_limit / Kr
        """
        if Kr <= 0:
            return float('inf')
        
        Kr_limit = self.evaluate_kr_limit(Lr)
        return Kr_limit / Kr


def calculate_fad_curve(
    material: MaterialProperties,
    version: BS7910Version = BS7910Version.V2015,
    n_points: int = 100
) -> FADCurve:
    """
    Calculate FAD curve for given material.
    
    Convenience function - creates calculator and returns curve.
    """
    calculator = FADCalculator(material, version)
    return calculator.calculate(n_points)
