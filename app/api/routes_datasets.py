# app/api/routes_datasets.py
from fastapi import APIRouter, UploadFile, File, HTTPException
import pandas as pd
from ..services.dataset_store import DatasetStore
from ..utils.csv_read import read_csv_fast
from .schemas import DatasetOpenResp

def mount(app, ctx):
    router = APIRouter(prefix="/api/datasets", tags=["datasets"])

    @router.post("/upload", response_model=DatasetOpenResp)
    async def upload(file: UploadFile = File(...)):
        b = await file.read()
        name = (file.filename or "").lower()
        if name.endswith(".csv"):
            df = read_csv_fast(b, delim='auto', enc='utf-8', header=0)
        else:
            # assume excel
            df = pd.read_excel(b, header=None)
            # simple heuristic: use first row as header
            headers = df.iloc[0].astype(str).tolist()
            df = df.iloc[1:].copy()
            df.columns = headers
        ds = ctx.datasets.open_dataframe(df)
        return DatasetOpenResp(dataset_id=ds.id, version=ds.version, columns=ds.headers, label_col=ds.label_col)

    @router.get("/list")
    def list_ids():
        return {"datasets": ctx.datasets.list_ids()}

    app.add_api_route("/api/datasets/upload", upload, methods=["POST"])
    app.add_api_route("/api/datasets/list", list_ids, methods=["GET"])
    app.include_router(router)
