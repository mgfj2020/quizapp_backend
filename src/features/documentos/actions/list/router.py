from fastapi import APIRouter
from src.core.responses import ApiResponse
from .service import DocumentListService
from .schemas import DocumentListOut
from typing import List

router = APIRouter()

@router.get("/list", response_model=ApiResponse[List[DocumentListOut]])
async def list_documents():
    return DocumentListService.process()
