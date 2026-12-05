# api/routes/system.py
"""What the frontend needs to know about the backend it is talking to."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict

from api.deps import get_backend
from backend.wiring import Backend

router = APIRouter(tags=['system'])


class Health(BaseModel):
    model_config = ConfigDict(frozen=True)

    status: str
    app_version: str      # Tower 2's own version (M11); the engine has its own
    engine_version: str
    schema_version: int
    data_root: str


@router.get('/health', response_model=Health)
def health(backend: Backend = Depends(get_backend)) -> Health:
    return Health(status='ok', app_version=backend.app_version, engine_version=backend.engine_version,
                  schema_version=backend.schema_version, data_root=str(backend.data_root))
