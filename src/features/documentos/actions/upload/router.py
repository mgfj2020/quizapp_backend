from fastapi import APIRouter, UploadFile, File
from src.core.responses import ApiResponse
from .schemas import DocumentUploadOut
from .service import DocumentUploadService

router = APIRouter()

@router.post("/upload", response_model=ApiResponse[DocumentUploadOut])
async def upload_document(file: UploadFile = File(...)):
    return await DocumentUploadService.process(file)
