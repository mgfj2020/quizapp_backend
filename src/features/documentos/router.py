from fastapi import APIRouter
from .actions.upload.router import router as upload_router
from .actions.list.router import router as list_router
from .actions.show.router import router as show_router

router = APIRouter()

router.include_router(upload_router)
router.include_router(list_router)
router.include_router(show_router)
