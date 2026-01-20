from fastapi import APIRouter
from src.core.responses import ApiResponse
from .schemas import QuizListOut
from .service import QuizListService

router = APIRouter()

@router.get("/{documento_id}/quizzes", response_model=ApiResponse[QuizListOut])
async def list_quizzes(documento_id: int):
    return QuizListService.process(documento_id)
