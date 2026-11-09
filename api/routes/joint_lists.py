# api/routes/joint_lists.py
"""Joint lists (M8 slice 8): a MATLAB-layout spreadsheet of flaws, previewed and then imported as a flaw batch."""

from typing import Optional

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from starlette.concurrency import run_in_threadpool

from api.deps import get_backend
from backend.domain.joint_list import JointListImported, JointListPreview
from backend.wiring import Backend

router = APIRouter(prefix='/joint-lists', tags=['joint lists'])


@router.post('/preview', response_model=JointListPreview)
async def preview_joint_list(file: UploadFile = File(description='A joint list: .xlsx or .xls, sheet "input"'),
                             source_id: str = Form(), water_depth_ft: float = Form(gt=0),
                             preset_id: Optional[str] = Form(None),
                             backend: Backend = Depends(get_backend)) -> JointListPreview:
    """
    The flaws importing the joint list would make, with the preset's inputs
    (v2's defaults without one) and the source's histograms at this depth,
    and every row refused with why. Nothing is made. 422 for a file that
    isn't a joint list, or a depth the source has no histograms at.
    """
    content = await file.read()
    return await run_in_threadpool(backend.joint_lists.preview, content, file.filename or 'joint list',
                                   preset_id or None, source_id, water_depth_ft)


@router.post('/import', response_model=JointListImported, status_code=status.HTTP_201_CREATED)
async def import_joint_list(file: UploadFile = File(description='A joint list: .xlsx or .xls, sheet "input"'),
                            source_id: str = Form(), water_depth_ft: float = Form(gt=0),
                            batch_name: str = Form(max_length=200), preset_id: Optional[str] = Form(None),
                            backend: Backend = Depends(get_backend)) -> JointListImported:
    """A new flaw batch of the joint list's readable rows, one flaw each, in its order; refused rows are left out."""
    content = await file.read()
    return await run_in_threadpool(backend.joint_lists.import_list, content, file.filename or 'joint list',
                                   preset_id or None, source_id, water_depth_ft, batch_name)
