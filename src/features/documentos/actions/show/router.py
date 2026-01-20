from fastapi import APIRouter
from src.core.responses import ApiResponse
from .service import DocumentShowService
from .schemas import DocumentShowOut

router = APIRouter()

@router.get("/show/{doc_id}", response_model=ApiResponse[DocumentShowOut])
async def show_document(doc_id: int):
    return DocumentShowService.process(doc_id)
