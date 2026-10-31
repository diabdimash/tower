# app/api/routes_calc.py
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict

class CalcStartReq(BaseModel):
    dataset_id: str
    params: Dict[str, object] = {}

def mount(app, ctx):
    router = APIRouter(prefix="/api/calc", tags=["calc"])

    @router.post("/start")
    async def start(req: CalcStartReq):
        job_id = ctx.calc.enqueue(req.dataset_id, req.params)
        return {"job_id": job_id}

    app.include_router(router)
