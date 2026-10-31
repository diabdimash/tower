# app/api/schemas.py
from pydantic import BaseModel
from typing import Any, Optional, List, Dict

class DatasetOpenResp(BaseModel):
    dataset_id: str
    version: int
    columns: List[str]
    label_col: str

class RowPage(BaseModel):
    rows: List[Dict[str, Any]]
    lastRow: int
    version: int

class PatchReq(BaseModel):
    rid: str
    col: str
    value: Optional[float]
    version: int

class PatchResp(BaseModel):
    ok: bool
    version: int
    conflict: bool = False
    server_value: Optional[float] = None
