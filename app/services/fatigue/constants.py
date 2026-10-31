# app/screens/fatigue/shared/constants.py
"""
Constants and default values for fatigue module.
Values from MATLAB UnstableFractureInputData.m and BS7910.
"""

from typing import Dict, Any

# Unit conversions
UNIT_CONVERSIONS = {
    'ksi_to_mpa': 6.89475908677537,
    'psi_to_pa': 6894.76,
    'in_to_mm': 25.4,
    'ft_to_m': 0.3048,
}

# Default values from MATLAB configuration
DEFAULTS = {
    # Geometry (from 2H report)
    'outer_diameter_in': 21.5,
    'wall_thickness_in': 1.0,
    
    # Material - Pipe-Pipe (from 2H report)
    'pp_yield_mpa': 555,
    'pp_ultimate_mpa': 625,
    
    # Material - Pipe-Flange (from 2H report)
    'pf_yield_mpa': 529,
    'pf_ultimate_mpa': 691,
    
    # Common material
    'elastic_modulus_mpa': 207000,
    'poisson_ratio': 0.3,
    'ctod_mm': 0.254,
    
    # SCF (from 2H report)
    'scf_ktm': 1.1,
    'scf_ktb': 1.0,
    'scf_ksr': 1.1,
    
    # Weld geometry
    'weld_attachment_length_mm': 10.0,
    'weld_hi_low_mm': 1.0,
    'weld_wt_tolerance_percent': 0.0,
    
    # Environment
    'environment': 'MARINE',
    'in_weld': True,
    'cathodic_protection': '-850',
    
    # Reference loading (from 2H report)
    'ref_membrane_ratio': 0.8,  # refPm = 0.8 for pipe-pipe
    'ref_bending_ratio': 0.0,
    'primary_membrane_mpa': 444,  # 0.8 * 555
    'primary_bending_mpa': 0,
    
    # Analysis control
    'n_blocks': 1,
    'n_increments': 1,
    'max_years': 60,
    'bs7910_version': 2015,
    
    # Histogram
    'water_depth_ft': 5000,
    
    # Initial crack (typical starting point)
    'initial_a_mm': 0.5,
    'initial_2c_mm': 2.0,
}

# Limits from BS7910 and practical considerations
LIMITS = {
    # Geometry limits
    'min_wall_thickness_mm': 1.0,
    'max_wall_thickness_mm': 100.0,
    'min_diameter_mm': 10.0,
    'max_diameter_mm': 2000.0,
    
    # Material limits
    'min_yield_mpa': 100,
    'max_yield_mpa': 1000,
    'min_ultimate_mpa': 150,
    'max_ultimate_mpa': 1500,
    
    # Crack limits
    'min_crack_depth_mm': 0.1,
    'max_a_over_B': 0.8,  # BS7910 limit for surface flaws
    'min_a_over_2c': 0.1,  # BS7910 limit
    'max_a_over_2c': 1.0,  # BS7910 limit (semi-circular)
    
    # B/Ri limits for internal flaws
    'min_B_over_Ri': 0.1,
    'max_B_over_Ri': 0.2,
    
    # Embedded flaw limits
    'max_2c_over_W': 0.5,
    
    # Analysis limits
    'max_histogram_loops': 100,  # Max years to simulate
    'max_iterations_per_loop': 1000000,
}

# Paris law parameters from BS7910 Table 11
# Key: (environment, weld_condition, cathodic_protection)
# Values: (C, m, C2, m2, delta_K_th, delta_K_transition)
PARIS_LAW_TABLE: Dict[tuple, tuple] = {
    # AIR
    ('AIR', 'YES', 'FREE'): (5.21e-13, 2.88, None, None, 63.0, None),
    ('AIR', 'NO', 'FREE'): (5.21e-13, 2.88, None, None, 63.0, None),
    
    # MARINE - Free corrosion
    ('MARINE', 'YES', 'FREE'): (2.3e-12, 3.0, None, None, 0.0, None),
    ('MARINE', 'NO', 'FREE'): (7.27e-12, 3.0, None, None, 0.0, None),
    
    # MARINE - Cathodic protection -850mV (two-stage)
    ('MARINE', 'YES', '-850'): (4.37e-14, 3.27, 1.29e-17, 5.1, 0.0, 504.0),
    ('MARINE', 'NO', '-850'): (1.38e-13, 3.27, 4.08e-17, 5.1, 0.0, 504.0),
    
    # MARINE - Cathodic protection -1100mV
    ('MARINE', 'YES', '-1100'): (1.0e-11, 3.5, None, None, 0.0, None),
    ('MARINE', 'NO', '-1100'): (3.16e-11, 3.5, None, None, 0.0, None),
}

# Water depth to directory mapping
DEPTH_DIRECTORY_MAP = {
    1000: 'D1',
    3000: 'D3',
    5000: 'D5',
    7000: 'D7',
}

# Zone to directory/column mapping
ZONE_INDEX_MAP = {
    'A': 0,
    'B': 1,
    'C': 2,
    'D': 3,
    'E': 4,
}