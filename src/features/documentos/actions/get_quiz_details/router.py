from fastapi import APIRouter
from src.core.responses import ApiResponse
from .schemas import QuizDetailOut
from .service import QuizDetailService

router = APIRouter()

@router.get("/quiz/{quiz_id}", response_model=ApiResponse[QuizDetailOut])
async def get_quiz_details(quiz_id: int):
    return QuizDetailService.process(quiz_id)
