# app/api/routes_grid.py
from fastapi import APIRouter, HTTPException, Query
from .schemas import RowPage, PatchReq, PatchResp
from ..services.dataset_store import DatasetStore
from pydantic import BaseModel
from typing import Optional, List, Dict

class PatchItem(BaseModel):
    rid: str
    col: str
    value: Optional[float]

class PatchBatchReq(BaseModel):
    version: int
    patches: List[PatchItem]

class PatchBatchResp(BaseModel):
    ok: bool
    version: int
    conflicts: List[int] = []
    server_values: Dict[int, Optional[float]] = {}

def mount(app, ctx):
    from fastapi import APIRouter, Query
    router = APIRouter(prefix="/api/grid", tags=["grid"])

    @router.get("/{dataset_id}/rows", response_model=RowPage)
    async def get_rows(dataset_id: str, start: int = Query(0, ge=0), end: int = Query(200, ge=0)):
        rows, total = ctx.datasets.slice_rows(dataset_id, start, end)
        ds = ctx.datasets.get(dataset_id)
        return RowPage(rows=rows, lastRow=total, version=getattr(ds, 'version', 1))

    @router.post("/{dataset_id}/patch", response_model=PatchResp)
    async def patch(dataset_id: str, p: PatchReq):
        print("Received patch request:", p)
        ds = ctx.datasets.get(dataset_id)
        if p.version != ds.version:
            rid = str(p.rid)
            j = int(p.col[1:]) if p.col.startswith('c') else ds.df.columns.get_loc(p.col)
            colname = ds.data_headers[j] if p.col.startswith('c') else ds.df.columns[j]
            idx = ds.rid_to_df_idx.get(rid)
            server_val = None if idx is None else ds.df.iat[idx, j+1 if p.col.startswith('c') else j]
            try: server_val = float(server_val)
            except Exception: server_val = None
            return PatchResp(ok=False, version=ds.version, conflict=True, server_value=server_val)
        new_version = ctx.datasets.apply_patch(dataset_id, p.rid, p.col, p.value)
        return PatchResp(ok=True, version=new_version)

    # ✅ NEW: batch patches (single version bump)
    @router.post("/{dataset_id}/patch_batch", response_model=PatchBatchResp)
    async def patch_batch(dataset_id: str, req: PatchBatchReq):
        print("Received batch patch request:", req)
        ds = ctx.datasets.get(dataset_id)
        if req.version != ds.version:
            return PatchBatchResp(ok=False, version=ds.version)
        conflicts, server_values = ctx.datasets.apply_patches(dataset_id, req.patches)
        ok = (len(conflicts) == 0)
        return PatchBatchResp(ok=ok, version=ctx.datasets.get(dataset_id).version,
                              conflicts=conflicts, server_values=server_values)

    app.include_router(router)
