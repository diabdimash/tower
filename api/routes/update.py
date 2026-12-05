# api/routes/update.py
"""Updates (M11 slice 3): whether the shared update file names a newer version, and showing its installer."""

from fastapi import APIRouter

from backend.services import updates
from backend.services.updates import Update, UpdateNews

router = APIRouter(prefix='/update', tags=['update'])


@router.get('', response_model=UpdateNews)
def check() -> UpdateNews:
    """The version running and, when the update file names a newer one, that one. An unreachable file is no news."""
    return updates.check()


@router.post('/installer', response_model=Update)
def show_installer() -> Update:
    """Show the newer version's installer in Explorer (or a web address in the browser); 409 when there is none."""
    return updates.show_installer()
