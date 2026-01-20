from fastapi import APIRouter
from .service import DocumentTocService
from .schemas import DocumentTocOut
from src.core.responses import ApiResponse

router = APIRouter()

@router.get("/{id}/toc", response_model=ApiResponse[DocumentTocOut])
async def get_toc(id: int):
    return DocumentTocService.process(id)
