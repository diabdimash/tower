# app/services/fatigue/joint_loader.py
"""
Joint definition loader from Excel files.

Loads joint definitions from Excel spreadsheet format
matching MATLAB loadJointList.m function.

Excel format:
- Sheet: "input"
- Header rows: 6 (data starts row 7)
- Columns: Joint#, WeldID, a, 2c, p, Type, Zone
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass
import logging

from app.services.fatigue.types import (
    JointDefinition, WeldType, CrackLocation, Zone, InitialCrack, PipeGeometry
)
from app.services.fatigue.validators import validate_crack_dimensions

logger = logging.getLogger(__name__)


@dataclass
class JointLoadResult:
    """Result from loading joints."""
    valid_joints: List[JointDefinition]
    invalid_rows: List[Tuple[int, str, Dict[str, Any]]]  # (row_num, error, raw_data)
    warnings: List[str]
    total_rows: int


@dataclass
class JointValidationResult:
    """Result from validating joints against geometry."""
    valid_joints: List[JointDefinition]
    invalid_joints: List[Tuple[JointDefinition, str]]  # (joint, error_message)


class JointLoader:
    """
    Service for loading joint definitions from Excel files.
    
    Based on MATLAB loadJointList.m:
    - Excel sheet "input"
    - Header in first 6 rows
    - Data columns: Joint#, WeldID, a, 2c, p, Type, Zone
    """
    
    # Column mapping
    COLUMN_MAP = {
        0: 'joint_id',      # Column A: Joint#
        1: 'weld_type',     # Column B: WeldID (A, B, C)
        2: 'a_mm',          # Column C: a (crack depth)
        3: 'two_c_mm',      # Column D: 2c (crack length)
        4: 'p_mm',          # Column E: p (embedment)
        5: 'crack_type',    # Column F: Type (EXTERNAL, etc.)
        6: 'zone',          # Column G: Zone (A-E)
    }
    
    # Expected column names (if headers present)
    EXPECTED_HEADERS = ['Joint#', 'Weld ID', 'a', '2c', 'p', 'Type', 'Zone']
    
    def __init__(self, header_rows: int = 5, sheet_name: str = 'input'):
        """
        Initialize loader.
        
        Args:
            header_rows: Number of header rows to skip
            sheet_name: Name of Excel sheet to read
        """
        self.header_rows = header_rows
        self.sheet_name = sheet_name
    
    def load_from_file(self, filepath: Path) -> JointLoadResult:
        """
        Load joints from Excel file.
        
        Args:
            filepath: Path to Excel file
            
        Returns:
            JointLoadResult with valid joints and error details
        """
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        # Read Excel file
        # try:
        #     df = pd.read_excel(
        #         filepath,
        #         sheet_name=self.sheet_name,
        #         header=None,
        #         skiprows=self.header_rows
        #     )
        # except Exception as e:
        #     raise ValueError(f"Failed to read Excel file: {e}")
        # Read Excel file - try different sheet name cases
        try:
            # Try exact name first
            df = pd.read_excel(
                filepath,
                sheet_name=self.sheet_name,
                header=None,
                skiprows=self.header_rows
            )
        except ValueError:
            # Try case-insensitive match
            try:
                xl = pd.ExcelFile(filepath)
                sheet_names = xl.sheet_names
                sheet_name_lower = self.sheet_name.lower()
                matching = [s for s in sheet_names if s.lower() == sheet_name_lower]
                if matching:
                    df = pd.read_excel(
                        filepath,
                        sheet_name=matching[0],
                        header=None,
                        skiprows=self.header_rows
                    )
                else:
                    # Fall back to first sheet
                    df = pd.read_excel(
                        filepath,
                        sheet_name=0,
                        header=None,
                        skiprows=self.header_rows
                    )
            except Exception as e:
                raise ValueError(f"Failed to read Excel file: {e}")
        except Exception as e:
            raise ValueError(f"Failed to read Excel file: {e}")
        
        valid_joints = []
        invalid_rows = []
        warnings = []
        
        for idx, row in df.iterrows():
            row_num = idx + self.header_rows + 1  # 1-based row number
            
            try:
                joint = self._parse_row(row, row_num)
                if joint is not None:
                    valid_joints.append(joint)
            except Exception as e:
                raw_data = {
                    'joint_id': row.iloc[0] if len(row) > 0 else None,
                    'weld_type': row.iloc[1] if len(row) > 1 else None,
                    'a_mm': row.iloc[2] if len(row) > 2 else None,
                    'two_c_mm': row.iloc[3] if len(row) > 3 else None,
                }
                invalid_rows.append((row_num, str(e), raw_data))
        
        # Check for duplicate joint IDs
        joint_ids = [j.joint_id for j in valid_joints]
        duplicates = set([x for x in joint_ids if joint_ids.count(x) > 1])
        if duplicates:
            warnings.append(f"Duplicate joint IDs found: {duplicates}")
        
        return JointLoadResult(
            valid_joints=valid_joints,
            invalid_rows=invalid_rows,
            warnings=warnings,
            total_rows=len(df)
        )
    
    def _parse_row(self, row: pd.Series, row_num: int) -> Optional[JointDefinition]:
        """
        Parse a single row into JointDefinition.
        
        Args:
            row: DataFrame row
            row_num: Row number for error messages
            
        Returns:
            JointDefinition or None if row is empty
        """
        # Skip empty rows
        if row.isna().all() or len(row) < 7:
            return None
        
        # Get values
        joint_id = row.iloc[0]
        weld_type_str = row.iloc[1]
        a_mm = row.iloc[2]
        two_c_mm = row.iloc[3]
        p_mm = row.iloc[4]
        crack_type_str = row.iloc[5]
        zone_str = row.iloc[6]
        
        # Skip if joint_id is empty or NaN
        if pd.isna(joint_id) or str(joint_id).strip() == '':
            return None
        
        # Parse joint ID
        joint_id = str(joint_id).strip()
        
        # Parse weld type
        try:
            weld_type = WeldType.from_string(str(weld_type_str))
        except ValueError as e:
            raise ValueError(f"Row {row_num}: Invalid weld type '{weld_type_str}'")
        
        # Parse crack dimensions
        try:
            a_mm = float(a_mm)
            two_c_mm = float(two_c_mm)
        except (ValueError, TypeError):
            raise ValueError(f"Row {row_num}: Invalid crack dimensions a={a_mm}, 2c={two_c_mm}")
        
        if a_mm <= 0 or two_c_mm <= 0:
            raise ValueError(f"Row {row_num}: Crack dimensions must be positive")
        
        # Parse embedment (optional, default 0)
        try:
            if pd.isna(p_mm) or str(p_mm).strip() == '':
                p_mm = 0.0
            else:
                p_mm = float(p_mm)
        except (ValueError, TypeError):
            p_mm = 0.0
        
        # Parse crack location
        try:
            crack_location = CrackLocation.from_string(str(crack_type_str))
        except ValueError:
            raise ValueError(f"Row {row_num}: Invalid crack type '{crack_type_str}'")
        
        # Parse zone
        try:
            zone = Zone.from_string(str(zone_str))
        except ValueError:
            raise ValueError(f"Row {row_num}: Invalid zone '{zone_str}'")
        
        # Create initial crack
        initial_crack = InitialCrack(
            depth_mm=a_mm,
            half_length_mm=two_c_mm / 2,  # 2c -> c
            embedment_mm=p_mm
        )
        
        return JointDefinition(
            joint_id=joint_id,
            weld_type=weld_type,
            crack_location=crack_location,
            zone=zone,
            initial_crack=initial_crack
        )
    
    def validate_joints(
        self,
        joints: List[JointDefinition],
        geometry: PipeGeometry
    ) -> JointValidationResult:
        """
        Validate joints against pipe geometry and BS7910 limits.
        
        Based on MATLAB checkCrackDimLimits function.
        
        Args:
            joints: List of joints to validate
            geometry: Pipe geometry for limit checking
            
        Returns:
            JointValidationResult with valid/invalid joints
        """
        valid_joints = []
        invalid_joints = []
        
        for joint in joints:
            is_valid, error_msg = validate_crack_dimensions(
                joint.initial_crack,
                geometry,
                joint.crack_location
            )
            
            if is_valid:
                valid_joints.append(joint)
            else:
                invalid_joints.append((joint, error_msg))
        
        return JointValidationResult(
            valid_joints=valid_joints,
            invalid_joints=invalid_joints
        )
    
    @staticmethod
    def create_template_dataframe(n_rows: int = 10) -> pd.DataFrame:
        """
        Create template DataFrame for joint input.
        
        Returns:
            DataFrame with example data and proper column headers
        """
        data = {
            'Joint#': [f'J{i+1}' for i in range(n_rows)],
            'Weld ID': ['B'] * n_rows,
            'a (mm)': [0.5] * n_rows,
            '2c (mm)': [2.0] * n_rows,
            'p (mm)': [0.0] * n_rows,
            'Type': ['EXTERNAL'] * n_rows,
            'Zone': ['A'] * n_rows,
            'Result (years)': [''] * n_rows,  # Output column
        }
        return pd.DataFrame(data)
    
    @staticmethod
    def save_template(filepath: Path):
        """Save template Excel file."""
        df = JointLoader.create_template_dataframe()
        
        # Create Excel with header rows
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Write header information
            header_df = pd.DataFrame([
                ['Fatigue Joint Input Template'],
                [''],
                ['Instructions:'],
                ['- Fill in joint data starting from row 7'],
                ['- Weld ID: A (Box), B (Pipe-Pipe), C (Pin)'],
                ['- Type: EXTERNAL, INTERNAL, EMBEDDED, PLATE, EMBPLATE'],
            ])
            header_df.to_excel(writer, sheet_name='input', index=False, header=False)
            
            # Write data with headers at row 7
            df.to_excel(writer, sheet_name='input', index=False, startrow=6)
    
    def load_from_dataframe(self, df: pd.DataFrame) -> JointLoadResult:
        """
        Load joints from a DataFrame directly.
        
        Useful for in-memory processing or testing.
        
        Args:
            df: DataFrame with joint data
            
        Returns:
            JointLoadResult
        """
        valid_joints = []
        invalid_rows = []
        warnings = []
        
        for idx, row in df.iterrows():
            row_num = idx + 1
            
            try:
                joint = self._parse_row(row, row_num)
                if joint is not None:
                    valid_joints.append(joint)
            except Exception as e:
                raw_data = {'row': row.to_dict()}
                invalid_rows.append((row_num, str(e), raw_data))
        
        return JointLoadResult(
            valid_joints=valid_joints,
            invalid_rows=invalid_rows,
            warnings=warnings,
            total_rows=len(df)
        )