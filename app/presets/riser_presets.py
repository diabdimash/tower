# # app/config/riser_presets.py
# """
# Riser presets configuration for different manufacturers and pipe types.
# Each manufacturer has specific values for their pipe configurations.
# These values map directly to CalcInputs fields in the calc engine.
# """

# # Manufacturer-specific presets
# # Structure: Manufacturer -> Pipe Type -> Joint Type (if applicable) -> Values
# MANUFACTURER_PRESETS = {
#     'Cameron': {
#         'Main Tube': {
#             'Slick': {
#                 # Pipe dimensions (Cameron specific)
#                 'external_diameter_in': 21.25,
#                 'internal_diameter_in': 19.25,
#                 'nominal_wall_in': 1.0,
                
#                 # Corrosion parameters
#                 'years_service': 10,
#                 'corrosion_rate_lml_mm_per_yr': 0.201,
#                 's_mm': 9.5,
#                 'start_column': 10,
                
#                 # Collapse location loads (Cameron design)
#                 'axial_tension_kips': 1465.0,
#                 'bending_my_ft_kips': 570.0,
                
#                 # Top location loads
#                 'von_mises_top_tension_kips': 2362.0,
#                 'von_mises_top_bending_ft_kips': 0.0,
#                 'top_internal_pressure_psi': 500.0,
                
#                 # Bottom location loads
#                 'von_mises_bottom_tension_kips': 683.0,
#                 'von_mises_bottom_bending_ft_kips': 570.0,
#                 'von_mises_bottom_pressure_psi': 3800.0,
#             },
#             'Buoyant': {
#                 'external_diameter_in': 21.25,
#                 'internal_diameter_in': 19.25,
#                 'nominal_wall_in': 1.0,
#                 'years_service': 10,
#                 'corrosion_rate_lml_mm_per_yr': 0.201,
#                 's_mm': 9.5,
#                 'start_column': 10,
#                 'axial_tension_kips': 1200.0,
#                 'bending_my_ft_kips': 450.0,
#                 'von_mises_top_tension_kips': 2100.0,
#                 'von_mises_top_bending_ft_kips': 0.0,
#                 'top_internal_pressure_psi': 450.0,
#                 'von_mises_bottom_tension_kips': 600.0,
#                 'von_mises_bottom_bending_ft_kips': 450.0,
#                 'von_mises_bottom_pressure_psi': 3500.0,
#             }
#         },
#         'Choke/Kill Line': {
#             'Standard': {
#                 'external_diameter_in': 6.625,
#                 'internal_diameter_in': 4.0,
#                 'nominal_wall_in': 1.3125,
#                 'years_service': 8,
#                 'corrosion_rate_lml_mm_per_yr': 0.15,
#                 's_mm': 6.5,
#                 'start_column': 10,
#                 'axial_tension_kips': 450.0,
#                 'bending_my_ft_kips': 120.0,
#                 'von_mises_top_tension_kips': 680.0,
#                 'von_mises_top_bending_ft_kips': 0.0,
#                 'top_internal_pressure_psi': 5000.0,
#                 'von_mises_bottom_tension_kips': 320.0,
#                 'von_mises_bottom_bending_ft_kips': 120.0,
#                 'von_mises_bottom_pressure_psi': 5000.0,
#             }
#         },
#         'Booster Line': {
#             'Standard': {
#                 'external_diameter_in': 9.625,
#                 'internal_diameter_in': 7.625,
#                 'nominal_wall_in': 1.0,
#                 'years_service': 7,
#                 'corrosion_rate_lml_mm_per_yr': 0.18,
#                 's_mm': 8.0,
#                 'start_column': 10,
#                 'axial_tension_kips': 650.0,
#                 'bending_my_ft_kips': 200.0,
#                 'von_mises_top_tension_kips': 950.0,
#                 'von_mises_top_bending_ft_kips': 0.0,
#                 'top_internal_pressure_psi': 3000.0,
#                 'von_mises_bottom_tension_kips': 450.0,
#                 'von_mises_bottom_bending_ft_kips': 200.0,
#                 'von_mises_bottom_pressure_psi': 3000.0,
#             }
#         }
#     },
    
#     'TechnipFMC': {
#         'Main Tube': {
#             'Slick': {
#                 # TechnipFMC has different specifications
#                 'external_diameter_in': 21.0,
#                 'internal_diameter_in': 19.0,
#                 'nominal_wall_in': 1.0,
#                 'years_service': 10,
#                 'corrosion_rate_lml_mm_per_yr': 0.195,
#                 's_mm': 10.0,
#                 'start_column': 10,
#                 'axial_tension_kips': 1480.0,
#                 'bending_my_ft_kips': 580.0,
#                 'von_mises_top_tension_kips': 2400.0,
#                 'von_mises_top_bending_ft_kips': 0.0,
#                 'top_internal_pressure_psi': 520.0,
#                 'von_mises_bottom_tension_kips': 700.0,
#                 'von_mises_bottom_bending_ft_kips': 580.0,
#                 'von_mises_bottom_pressure_psi': 3850.0,
#             },
#             'Buoyant': {
#                 'external_diameter_in': 21.0,
#                 'internal_diameter_in': 19.0,
#                 'nominal_wall_in': 1.0,
#                 'years_service': 10,
#                 'corrosion_rate_lml_mm_per_yr': 0.195,
#                 's_mm': 10.0,
#                 'start_column': 10,
#                 'axial_tension_kips': 1220.0,
#                 'bending_my_ft_kips': 460.0,
#                 'von_mises_top_tension_kips': 2150.0,
#                 'von_mises_top_bending_ft_kips': 0.0,
#                 'top_internal_pressure_psi': 470.0,
#                 'von_mises_bottom_tension_kips': 620.0,
#                 'von_mises_bottom_bending_ft_kips': 460.0,
#                 'von_mises_bottom_pressure_psi': 3550.0,
#             }
#         },
#         'Choke/Kill Line': {
#             'Standard': {
#                 'external_diameter_in': 6.5,
#                 'internal_diameter_in': 3.875,
#                 'nominal_wall_in': 1.3125,
#                 'years_service': 8,
#                 'corrosion_rate_lml_mm_per_yr': 0.14,
#                 's_mm': 7.0,
#                 'start_column': 10,
#                 'axial_tension_kips': 460.0,
#                 'bending_my_ft_kips': 125.0,
#                 'von_mises_top_tension_kips': 690.0,
#                 'von_mises_top_bending_ft_kips': 0.0,
#                 'top_internal_pressure_psi': 5100.0,
#                 'von_mises_bottom_tension_kips': 330.0,
#                 'von_mises_bottom_bending_ft_kips': 125.0,
#                 'von_mises_bottom_pressure_psi': 5100.0,
#             }
#         },
#         'Booster Line': {
#             'Standard': {
#                 'external_diameter_in': 9.5,
#                 'internal_diameter_in': 7.5,
#                 'nominal_wall_in': 1.0,
#                 'years_service': 7,
#                 'corrosion_rate_lml_mm_per_yr': 0.17,
#                 's_mm': 8.5,
#                 'start_column': 10,
#                 'axial_tension_kips': 660.0,
#                 'bending_my_ft_kips': 210.0,
#                 'von_mises_top_tension_kips': 960.0,
#                 'von_mises_top_bending_ft_kips': 0.0,
#                 'top_internal_pressure_psi': 3100.0,
#                 'von_mises_bottom_tension_kips': 460.0,
#                 'von_mises_bottom_bending_ft_kips': 210.0,
#                 'von_mises_bottom_pressure_psi': 3100.0,
#             }
#         }
#     },
    
#     'GE Oil & Gas': {
#         'Main Tube': {
#             'Slick': {
#                 'external_diameter_in': 21.5,
#                 'internal_diameter_in': 19.5,
#                 'nominal_wall_in': 1.0,
#                 'years_service': 10,
#                 'corrosion_rate_lml_mm_per_yr': 0.205,
#                 's_mm': 9.0,
#                 'start_column': 10,
#                 'axial_tension_kips': 1450.0,
#                 'bending_my_ft_kips': 560.0,
#                 'von_mises_top_tension_kips': 2350.0,
#                 'von_mises_top_bending_ft_kips': 0.0,
#                 'top_internal_pressure_psi': 490.0,
#                 'von_mises_bottom_tension_kips': 670.0,
#                 'von_mises_bottom_bending_ft_kips': 560.0,
#                 'von_mises_bottom_pressure_psi': 3750.0,
#             },
#             'Buoyant': {
#                 'external_diameter_in': 21.5,
#                 'internal_diameter_in': 19.5,
#                 'nominal_wall_in': 1.0,
#                 'years_service': 10,
#                 'corrosion_rate_lml_mm_per_yr': 0.205,
#                 's_mm': 9.0,
#                 'start_column': 10,
#                 'axial_tension_kips': 1190.0,
#                 'bending_my_ft_kips': 440.0,
#                 'von_mises_top_tension_kips': 2080.0,
#                 'von_mises_top_bending_ft_kips': 0.0,
#                 'top_internal_pressure_psi': 440.0,
#                 'von_mises_bottom_tension_kips': 590.0,
#                 'von_mises_bottom_bending_ft_kips': 440.0,
#                 'von_mises_bottom_pressure_psi': 3450.0,
#             }
#         },
#         'Choke/Kill Line': {
#             'Standard': {
#                 'external_diameter_in': 6.75,
#                 'internal_diameter_in': 4.125,
#                 'nominal_wall_in': 1.3125,
#                 'years_service': 8,
#                 'corrosion_rate_lml_mm_per_yr': 0.16,
#                 's_mm': 6.0,
#                 'start_column': 10,
#                 'axial_tension_kips': 440.0,
#                 'bending_my_ft_kips': 115.0,
#                 'von_mises_top_tension_kips': 670.0,
#                 'von_mises_top_bending_ft_kips': 0.0,
#                 'top_internal_pressure_psi': 4900.0,
#                 'von_mises_bottom_tension_kips': 310.0,
#                 'von_mises_bottom_bending_ft_kips': 115.0,
#                 'von_mises_bottom_pressure_psi': 4900.0,
#             }
#         },
#         'Booster Line': {
#             'Standard': {
#                 'external_diameter_in': 9.75,
#                 'internal_diameter_in': 7.75,
#                 'nominal_wall_in': 1.0,
#                 'years_service': 7,
#                 'corrosion_rate_lml_mm_per_yr': 0.19,
#                 's_mm': 7.5,
#                 'start_column': 10,
#                 'axial_tension_kips': 640.0,
#                 'bending_my_ft_kips': 190.0,
#                 'von_mises_top_tension_kips': 940.0,
#                 'von_mises_top_bending_ft_kips': 0.0,
#                 'top_internal_pressure_psi': 2900.0,
#                 'von_mises_bottom_tension_kips': 440.0,
#                 'von_mises_bottom_bending_ft_kips': 190.0,
#                 'von_mises_bottom_pressure_psi': 2900.0,
#             }
#         }
#     },
    
#     # Add more manufacturers as needed
#     'NOV': {},
#     'Aker Solutions': {},
#     'Dril-Quip': {},
#     'Custom': {}
# }

# def get_manufacturers():
#     """Get list of available manufacturers."""
#     return list(MANUFACTURER_PRESETS.keys())

# def get_pipe_types(manufacturer: str = None):
#     """Get available pipe types for a manufacturer."""
#     if not manufacturer or manufacturer not in MANUFACTURER_PRESETS:
#         # Return all possible pipe types
#         return ['Main Tube', 'Choke/Kill Line', 'Booster Line']
#     return list(MANUFACTURER_PRESETS[manufacturer].keys())

# def requires_joint_selection(pipe_type: str) -> bool:
#     """Check if a pipe type requires joint type selection."""
#     return pipe_type == 'Main Tube'

# def get_joint_types():
#     """Get available joint types for Main Tube."""
#     return ['Slick', 'Buoyant']

# def get_preset(manufacturer: str, pipe_type: str, joint_type: str = None) -> dict:
#     """
#     Get preset values for a specific configuration.
    
#     Args:
#         manufacturer: Manufacturer name (e.g., 'Cameron', 'TechnipFMC')
#         pipe_type: One of 'Main Tube', 'Choke/Kill Line', 'Booster Line'
#         joint_type: 'Slick' or 'Buoyant' for Main Tube, ignored for others
    
#     Returns:
#         Dictionary of preset values that map to CalcInputs fields
#     """
#     if manufacturer not in MANUFACTURER_PRESETS:
#         return {}
    
#     mfr_presets = MANUFACTURER_PRESETS[manufacturer]
    
#     if pipe_type not in mfr_presets:
#         return {}
    
#     pipe_config = mfr_presets[pipe_type]
    
#     # Main Tube has slick/buoyant options
#     if pipe_type == 'Main Tube':
#         joint_type = joint_type or 'Buoyant'  # Default to Buoyant
#         return pipe_config.get(joint_type, pipe_config.get('Buoyant', {}))
    
#     # Other pipe types only have standard configuration
#     return pipe_config.get('Standard', {})

# def has_presets(manufacturer: str) -> bool:
#     """Check if a manufacturer has any presets defined."""
#     if manufacturer not in MANUFACTURER_PRESETS:
#         return False
#     return len(MANUFACTURER_PRESETS[manufacturer]) > 0

# app/config/riser_presets.py
"""
Riser presets configuration for different manufacturers and pipe types.
Each manufacturer has specific values for their pipe configurations.
These values map directly to CalcInputs fields in the calc engine.
"""

# Manufacturer-specific presets
# Structure: Manufacturer -> Pipe Type -> Joint Type (if applicable) -> Values
MANUFACTURER_PRESETS = {
    'MR-6': {
        'Main Tube': {
            'Slick': {
                # Pipe dimensions 
                'external_diameter_in': 21.25,
                'internal_diameter_in': 19.25,
                'nominal_wall_in': 1.0,
                
                # Corrosion parameters
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 9.5,
                'start_column': 10,
                
                # Collapse location loads (Cameron design)
                'axial_tension_kips': 1465.0,
                'bending_my_ft_kips': 570.0,
                'collapse_pressure_psi': 1996.0,
                
                # Top location loads
                'von_mises_top_tension_kips': 2362.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'von_mises_top_pressure_psi': 500.0,
                
                # Bottom location loads
                'von_mises_bottom_tension_kips': 683.0,
                'von_mises_bottom_bending_ft_kips': 570.0,
                'von_mises_bottom_pressure_psi': 3800.0,
            },
            'Buoyant': {
                'external_diameter_in': 21.25,
                'internal_diameter_in': 19.25,
                'nominal_wall_in': 1.0,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 9.5,
                'start_column': 10,
                'axial_tension_kips': 1465.0,
                'bending_my_ft_kips': 570.0,
                'von_mises_top_tension_kips': 2362.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'von_mises_top_pressure_psi': 500.0,
                'von_mises_bottom_tension_kips': 683.0,
                'von_mises_bottom_bending_ft_kips': 570.0,
                'von_mises_bottom_pressure_psi': 3800.0,
            }
        },
        'Choke/Kill Line': {
            'Standard': {
                'external_diameter_in': 6.5,
                'internal_diameter_in': 4.5,
                'nominal_wall_in': 1,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 6,
                'start_column': 10,
                'axial_tension_kips': 270.0,
                'bending_my_ft_kips': 0.0,
                'von_mises_top_tension_kips': 492.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'von_mises_top_pressure_psi': 10670.0,
                'von_mises_bottom_tension_kips': 125.0,
                'von_mises_bottom_bending_ft_kips': 15.0,
                'von_mises_bottom_pressure_psi': 15000.0,
            }
        },
        'Booster Line': {
            'Standard': {
                'external_diameter_in': 5,
                'internal_diameter_in': 4,
                'nominal_wall_in': 0.5,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.285,
                's_mm': 6.0,
                'start_column': 10,
                'axial_tension_kips': 116.85,
                'bending_my_ft_kips': 0.0,
                'collapse_pressure_psi': 1996.0,
                'von_mises_top_tension_kips': 98.9,
                'von_mises_top_bending_ft_kips': 0.0,
                'von_mises_top_pressure_psi': 3170.0,
                'von_mises_bottom_tension_kips': 50.0,
                'von_mises_bottom_bending_ft_kips': 3.9,
                'von_mises_bottom_pressure_psi': 7500.0,
            }
        }
    },
    
    'HMF': {
        'Main Tube': {
            'Slick': {
                # Pipe dimensions 
                'external_diameter_in': 21.25,
                'internal_diameter_in': 19.25,
                'nominal_wall_in': 1.0,
                
                # Corrosion parameters
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 9.5,
                'start_column': 10,
                
                # Collapse location loads (Cameron design)
                'axial_tension_kips': 1465.0,
                'bending_my_ft_kips': 570.0,
                'collapse_pressure_psi': 1996.0,
                
                # Top location loads
                'von_mises_top_tension_kips': 2362.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'von_mises_top_pressure_psi': 500.0,
                
                # Bottom location loads
                'von_mises_bottom_tension_kips': 683.0,
                'von_mises_bottom_bending_ft_kips': 570.0,
                'von_mises_bottom_pressure_psi': 3800.0,
            },
            'Buoyant': {
                'external_diameter_in': 21.25,
                'internal_diameter_in': 19.5,
                'nominal_wall_in': 0.875,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 9.5,
                'start_column': 10,
                'axial_tension_kips': 1465.0,
                'bending_my_ft_kips': 570.0,
                'von_mises_top_tension_kips': 2362.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'von_mises_top_pressure_psi': 500.0,
                'von_mises_bottom_tension_kips': 683.0,
                'von_mises_bottom_bending_ft_kips': 570.0,
                'von_mises_bottom_pressure_psi': 3800.0,
            }
        },
        'Choke/Kill Line': {
            'Standard': {
                'external_diameter_in': 6.5,
                'internal_diameter_in': 4.5,
                'nominal_wall_in': 1,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 6,
                'start_column': 10,
                'axial_tension_kips': 270.0,
                'bending_my_ft_kips': 0.0,
                'von_mises_top_tension_kips': 492.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'von_mises_top_pressure_psi': 10670.0,
                'von_mises_bottom_tension_kips': 125.0,
                'von_mises_bottom_bending_ft_kips': 15.0,
                'von_mises_bottom_pressure_psi': 15000.0,
            }
        },
        'Booster Line': {
            'Standard': {
                'external_diameter_in': 5,
                'internal_diameter_in': 4,
                'nominal_wall_in': 0.5,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.285,
                's_mm': 6.0,
                'start_column': 10,
                'axial_tension_kips': 116.85,
                'bending_my_ft_kips': 0.0,
                'collapse_pressure_psi': 1996.0,
                'von_mises_top_tension_kips': 98.9,
                'von_mises_top_bending_ft_kips': 0.0,
                'von_mises_top_pressure_psi': 3170.0,
                'von_mises_bottom_tension_kips': 50.0,
                'von_mises_bottom_bending_ft_kips': 3.9,
                'von_mises_bottom_pressure_psi': 7500.0,
            }
        }
    },
    
    'FT-H': {
        'Main Tube': {
            'Slick': {
                # Pipe dimensions 
                'external_diameter_in': 21.25,
                'internal_diameter_in': 19.25,
                'nominal_wall_in': 1.0,
                
                # Corrosion parameters
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 9.5,
                'start_column': 10,
                
                # Collapse location loads (Cameron design)
                'axial_tension_kips': 1465.0,
                'bending_my_ft_kips': 570.0,
                'collapse_pressure_psi': 1996.0,
                
                # Top location loads
                'von_mises_top_tension_kips': 2362.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'von_mises_top_pressure_psi': 500.0,
                
                # Bottom location loads
                'von_mises_bottom_tension_kips': 683.0,
                'von_mises_bottom_bending_ft_kips': 570.0,
                'von_mises_bottom_pressure_psi': 3800.0,
            },
            'Buoyant': {
                'external_diameter_in': 21.25,
                'internal_diameter_in': 19.25,
                'nominal_wall_in': 1.0,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 9.5,
                'start_column': 10,
                'axial_tension_kips': 1465.0,
                'bending_my_ft_kips': 570.0,
                'von_mises_top_tension_kips': 2362.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'von_mises_top_pressure_psi': 500.0,
                'von_mises_bottom_tension_kips': 683.0,
                'von_mises_bottom_bending_ft_kips': 570.0,
                'von_mises_bottom_pressure_psi': 3800.0,
            }
        },
        'Choke/Kill Line': {
            'Standard': {
                'external_diameter_in': 6.5,
                'internal_diameter_in': 4.5,
                'nominal_wall_in': 1,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.231,
                's_mm': 6,
                'start_column': 10,
                'axial_tension_kips': 270.0,
                'bending_my_ft_kips': 0.0,
                'von_mises_top_tension_kips': 492.0,
                'von_mises_top_bending_ft_kips': 0.0,
                'von_mises_top_pressure_psi': 10670.0,
                'von_mises_bottom_tension_kips': 125.0,
                'von_mises_bottom_bending_ft_kips': 15.0,
                'von_mises_bottom_pressure_psi': 15000.0,
            }
        },
        'Booster Line': {
            'Standard': {
                'external_diameter_in': 5,
                'internal_diameter_in': 4,
                'nominal_wall_in': 0.5,
                'years_service': 9,
                'corrosion_rate_lml_mm_per_yr': 0.285,
                's_mm': 6.0,
                'start_column': 10,
                'axial_tension_kips': 116.85,
                'bending_my_ft_kips': 0.0,
                'collapse_pressure_psi': 1996.0,
                'von_mises_top_tension_kips': 98.9,
                'von_mises_top_bending_ft_kips': 0.0,
                'von_mises_top_pressure_psi': 3170.0,
                'von_mises_bottom_tension_kips': 50.0,
                'von_mises_bottom_bending_ft_kips': 3.9,
                'von_mises_bottom_pressure_psi': 7500.0,
            }
        }
    },
    
    'Custom': {}
}

def get_manufacturers():
    """Get list of available manufacturers."""
    return list(MANUFACTURER_PRESETS.keys())

def get_pipe_types(manufacturer: str = None):
    """Get available pipe types for a manufacturer."""
    if not manufacturer or manufacturer not in MANUFACTURER_PRESETS:
        # Return all possible pipe types
        return ['Main Tube', 'Choke/Kill Line', 'Booster Line']
    return list(MANUFACTURER_PRESETS[manufacturer].keys())

def requires_joint_selection(pipe_type: str) -> bool:
    """Check if a pipe type requires joint type selection."""
    return pipe_type == 'Main Tube'

def get_joint_types():
    """Get available joint types for Main Tube."""
    return ['Slick', 'Buoyant']

def get_preset(manufacturer: str, pipe_type: str, joint_type: str = None) -> dict:
    """
    Get preset values for a specific configuration.
    
    Args:
        manufacturer: Manufacturer name (e.g., 'Cameron', 'TechnipFMC')
        pipe_type: One of 'Main Tube', 'Choke/Kill Line', 'Booster Line'
        joint_type: 'Slick' or 'Buoyant' for Main Tube, ignored for others
    
    Returns:
        Dictionary of preset values that map to CalcInputs fields
    """
    if manufacturer not in MANUFACTURER_PRESETS:
        return {}
    
    mfr_presets = MANUFACTURER_PRESETS[manufacturer]
    
    if pipe_type not in mfr_presets:
        return {}
    
    pipe_config = mfr_presets[pipe_type]
    
    # Main Tube has slick/buoyant options
    if pipe_type == 'Main Tube':
        joint_type = joint_type or 'Slick'  # Default to Slick
        return pipe_config.get(joint_type, pipe_config.get('Slick', {}))
    
    # Other pipe types only have standard configuration
    return pipe_config.get('Standard', {})

def has_presets(manufacturer: str) -> bool:
    """Check if a manufacturer has any presets defined."""
    if manufacturer not in MANUFACTURER_PRESETS:
        return False
    return len(MANUFACTURER_PRESETS[manufacturer]) > 0