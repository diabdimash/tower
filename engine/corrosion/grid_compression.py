# engine/corrosion/grid_compression.py
"""
Compress: v1's resampling of the readings round the pipe to the standard
count for the pipe type, moved from v1's app/services/grid_compression.py
unchanged (M6 slice 8). Each new reading is the minimum of its group of
readings round the pipe; a group with no reading gives none.

    main tube   ~164 -> 64     choke/kill  ~60 -> 45     booster  ~53 -> 45

The only change from v1 is that the pipe type's detection by column count
is its own function (detect_pipe_type), so the app can say what compress
would do before doing it; its rules are v1's, untouched.
tests/test_grid_compression.py checks this against v1's own file on real scans.
"""

from typing import List, Tuple
import pandas as pd
import logging
import numpy as np

logger = logging.getLogger(__name__)


def compress_csv_grid(df_csv: pd.DataFrame, pipe_type: str = None) -> Tuple[pd.DataFrame, str]:
    """
    Compress CSV grid by reducing circumferential columns.
    CSV format: First column = labels, remaining columns = circumferential measurements
    
    Args:
        df_csv: Raw CSV dataframe (from skiprows=7, so row 0 = row 8 in Excel)
        pipe_type: 'MT', 'CK', or 'BR' (auto-detected if None)
        
    Returns:
        (compressed_dataframe, pipe_type_used)
    """
    # Count circumferential columns (exclude first label column)
    num_circum_cols = df_csv.shape[1] - 1
    
    # Auto-detect pipe type based on column count
    if pipe_type is None:
        pipe_type = detect_pipe_type(num_circum_cols)
    
    # Get compression mapping
    compression_map = column_map(pipe_type)
    
    # Extract components
    label_col = df_csv.iloc[:, 0]  # First column (labels/positions)
    data_cols = df_csv.iloc[:, 1:].values  # Data columns (circumferential)
    
    # Compress: for each output column, take MIN of input columns
    compressed_data = []
    
    for col_mapping in compression_map:
        compressed_col = []
        
        # For each row (axial position)
        for row_idx in range(len(data_cols)):
            values = []
            
            # Collect values from mapped columns
            for col_idx in col_mapping:
                if col_idx < len(data_cols[row_idx]):
                    val = data_cols[row_idx][col_idx]
                    
                    # Skip invalid values
                    if val in ['', '-', None] or pd.isna(val):
                        continue
                    
                    try:
                        values.append(float(val))
                    except (ValueError, TypeError):
                        continue
            
            # Take MIN or empty
            compressed_col.append(min(values) if values else '')
        
        compressed_data.append(compressed_col)
    
    # Build result: label column + compressed data columns
    result_df = pd.DataFrame({0: label_col})
    compressed_df = pd.DataFrame(compressed_data).T
    compressed_df.columns = range(1, len(compressed_data) + 1)
    
    for col in compressed_df.columns:
        compressed_df[col] = pd.to_numeric(compressed_df[col], errors='coerce')
        
    result = pd.concat([result_df, compressed_df], axis=1)
    result.columns = range(len(result.columns))
    
    logger.info(
        f"{pipe_type} compression: {num_circum_cols} -> {len(compression_map)} circumferential columns"
    )
    
    return result, pipe_type


def detect_pipe_type(num_circum_cols: int) -> str:
    """The pipe type v1 reads from the number of readings round the pipe; ValueError if none fits."""
    if num_circum_cols >= 160:
        return 'MT'  # Main Tube: ~164 columns -> 64
    elif num_circum_cols >= 58 and num_circum_cols < 70:
        return 'CK'  # Choke/Kill: ~60 columns -> 45
    elif num_circum_cols >= 50 and num_circum_cols < 58:
        return 'BR'  # Booster: ~53 columns -> 45
    raise ValueError(
        f"Cannot detect pipe type from {num_circum_cols} circumferential columns. "
        f"Expected: MT(~164), CK(~60), or BR(~53)"
    )


def column_map(pipe_type: str) -> List[List[int]]:
    """Each new column's group of input columns, for 'MT', 'CK' or 'BR'."""
    if pipe_type == 'MT':
        return _get_main_tube_column_map()
    elif pipe_type == 'CK':
        return _get_ck_column_map()
    elif pipe_type == 'BR':
        return _get_br_column_map()
    raise ValueError(f"Unknown pipe type: {pipe_type}")


def _get_main_tube_column_map() -> List[List[int]]:
    """
    Column compression mapping for Main Tube: 164 columns -> 64 columns.
    Each list contains input column indices to MIN into one output column.
    """
    return [
        [0],             # Output col 0 (first data col): direct copy
        [1, 2, 3],       # Output col 1: MIN(cols 1,2,3)
        [4, 5, 6],       # Output col 2: MIN(cols 4,5,6)
        [7, 8],          # Output col 3: MIN(cols 7,8)
        [9, 10, 11],     # Output col 4
        [12, 13],        # Output col 5
        [14, 15, 16],    # Output col 6
        [17, 18],        # Output col 7
        [19, 20, 21],    # Output col 8
        [22, 23, 24],    # Output col 9
        [25, 26],        # Output col 10
        [27, 28, 29],    # Output col 11
        [30, 31],        # Output col 12
        [32, 33, 34],    # Output col 13
        [35, 36],        # Output col 14
        [37, 38, 39],    # Output col 15
        [40, 41],        # Output col 16
        [42, 43, 44],    # Output col 17
        [45, 46, 47],    # Output col 18
        [48, 49],        # Output col 19
        [50, 51, 52],    # Output col 20
        [53, 54],        # Output col 21
        [55, 56, 57],    # Output col 22
        [58, 59],        # Output col 23
        [60, 61, 62],    # Output col 24
        [63, 64],        # Output col 25
        [65, 66, 67],    # Output col 26
        [68, 69],        # Output col 27
        [70, 71, 72],    # Output col 28
        [74, 75],        # Output col 29 (skips 73)
        [76, 77],        # Output col 30
        [78, 79, 80],    # Output col 31
        [81, 82],        # Output col 32
        [83, 84, 85],    # Output col 33
        [86, 87],        # Output col 34
        [88, 89, 90],    # Output col 35
        [91, 92, 93],    # Output col 36
        [94, 95],        # Output col 37
        [96, 97, 98],    # Output col 38
        [99, 100],       # Output col 39
        [101, 102, 103], # Output col 40
        [104, 105],      # Output col 41
        [106, 107, 108], # Output col 42
        [109, 110],      # Output col 43
        [111, 112, 113], # Output col 44
        [114, 115, 116], # Output col 45
        [117, 118],      # Output col 46
        [119, 120, 121], # Output col 47
        [122, 123],      # Output col 48
        [124, 125, 126], # Output col 49
        [127, 128],      # Output col 50
        [129, 130, 131], # Output col 51
        [132, 133],      # Output col 52
        [134, 135, 136], # Output col 53
        [137, 138, 139], # Output col 54
        [140, 141],      # Output col 55
        [142, 143, 144], # Output col 56
        [145, 146],      # Output col 57
        [147, 148, 149], # Output col 58
        [150, 151],      # Output col 59
        [152, 153, 154], # Output col 60
        [155, 156],      # Output col 61
        [157, 158, 159], # Output col 62
        [160, 161, 162, 163], # Output col 63: last 4 columns
    ]


def _get_ck_column_map() -> List[List[int]]:
    """
    Column compression mapping for Choke/Kill: 60 columns -> 45 columns.
    Pattern: MIN(pair), MIN(overlapping pair), direct copy, repeat
    """
    return [
        [0],        # Output col 0: direct
        [1, 2],     # Output col 1: MIN(1,2)
        [2, 3],     # Output col 2: MIN(2,3) overlapping
        [4],        # Output col 3: direct
        [5, 6],     # Output col 4
        [6, 7],     # Output col 5: overlapping
        [8],        # Output col 6: direct
        [9, 10],    # Output col 7
        [10, 11],   # Output col 8: overlapping
        [12],       # Output col 9: direct
        [13, 14],   # Output col 10
        [14, 15],   # Output col 11: overlapping
        [16],       # Output col 12: direct
        [17, 18],   # Output col 13
        [18, 19],   # Output col 14: overlapping
        [20],       # Output col 15: direct
        [21, 22],   # Output col 16
        [22, 23],   # Output col 17: overlapping
        [24],       # Output col 18: direct
        [25, 26],   # Output col 19
        [26, 27],   # Output col 20: overlapping
        [28],       # Output col 21: direct
        [29, 30],   # Output col 22
        [30, 31],   # Output col 23: overlapping
        [32],       # Output col 24: direct
        [33, 34],   # Output col 25
        [34, 35],   # Output col 26: overlapping
        [36],       # Output col 27: direct
        [37, 38],   # Output col 28
        [38, 39],   # Output col 29: overlapping
        [40],       # Output col 30: direct
        [41, 42],   # Output col 31
        [42, 43],   # Output col 32: overlapping
        [44],       # Output col 33: direct
        [45, 46],   # Output col 34
        [46, 47],   # Output col 35: overlapping
        [48],       # Output col 36: direct
        [49, 50],   # Output col 37
        [50, 51],   # Output col 38: overlapping
        [52],       # Output col 39: direct
        [53, 54],   # Output col 40
        [54, 55],   # Output col 41: overlapping
        [56],       # Output col 42: direct
        [57, 58],   # Output col 43
        [58, 59],   # Output col 44: overlapping
    ]


def _get_br_column_map() -> List[List[int]]:
    """
    Column compression mapping for Booster: 53 columns -> 45 columns.
    Pattern: All consecutive overlapping MIN pairs
    """
    return [
        [0],        # Output col 0: direct
        [1, 2],     # Output col 1
        [2, 3],     # Output col 2
        [3, 4],     # Output col 3
        [4, 5],     # Output col 4
        [5, 6],     # Output col 5
        [7, 8],     # Output col 6
        [8, 9],     # Output col 7
        [9, 10],    # Output col 8
        [10, 11],   # Output col 9
        [11, 12],   # Output col 10
        [12, 13],   # Output col 11
        [14, 15],   # Output col 12
        [15, 16],   # Output col 13
        [16, 17],   # Output col 14
        [17, 18],   # Output col 15
        [18, 19],   # Output col 16
        [19, 20],   # Output col 17
        [21, 22],   # Output col 18
        [22, 23],   # Output col 19
        [23, 24],   # Output col 20
        [24, 25],   # Output col 21
        [25, 26],   # Output col 22
        [26, 27],   # Output col 23
        [28, 29],   # Output col 24
        [29, 30],   # Output col 25
        [30, 31],   # Output col 26
        [31, 32],   # Output col 27
        [32, 33],   # Output col 28
        [33, 34],   # Output col 29
        [35, 36],   # Output col 30
        [36, 37],   # Output col 31
        [37, 38],   # Output col 32
        [38, 39],   # Output col 33
        [39, 40],   # Output col 34
        [40, 41],   # Output col 35
        [42, 43],   # Output col 36
        [43, 44],   # Output col 37
        [44, 45],   # Output col 38
        [45, 46],   # Output col 39
        [46, 47],   # Output col 40
        [47, 48],   # Output col 41
        [49, 50],   # Output col 42
        [50, 51],   # Output col 43
        [51, 52],   # Output col 44
    ]